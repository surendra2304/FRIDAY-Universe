"""Native synthetic S4→S3 sealed transport and mounted receiver, no network."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import base64
import importlib.util
import json
from pathlib import Path
import sys

import httpx
import pytest
from fastapi import FastAPI
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from friday.agent import stratex_aggregate_sealed as codec
from friday.api.stratex_aggregate_receipt import ReceiptSlot, PATH, create_sealed_stratex_router


def keys():
    return Ed25519PrivateKey.generate(),X25519PrivateKey.generate()


def payload(now, **changes):
    pub=now-timedelta(seconds=1)
    row={"schema":"stratex.stored_aggregate.v1","source":"daemon_heartbeat",
         "evidence_scope":"legacy_daemon_stored_aggregate","total_balance":12345.125,
         "total_equity":9876.5,"published_at":pub.isoformat(),
         "heartbeat_age_seconds":1.0,"file_age_seconds":0.9,"read_at":now.isoformat(),
         "observed_at":None,"observation_status":"UNVERIFIED","daemon_pid":123,
         "daemon_pid_match":True,"currency_basis":None,"account_scope":"UNVERIFIED",
         "demo_attestation":"UNVERIFIED","account_identity_verified":False,
         "wallet_ledger_reconciled":False,"reconciliation_status":"UNVERIFIED"}
    row.update(changes)
    return row


def encode(x):
    return json.dumps(x,separators=(",",":")).encode()


@pytest.fixture
def fixture():
    now=datetime.now(timezone.utc)
    signer,recipient=keys()
    state={"now":now-timedelta(seconds=1),"mono":100.0}
    slot=ReceiptSlot(clock=lambda:state["now"],monotonic=lambda:state["mono"])
    state["now"]=now
    app=FastAPI()
    app.include_router(create_sealed_stratex_router(slot=slot,pins=lambda:(signer.public_key(),recipient)))
    raw=codec.seal(payload(now),signer,recipient.public_key(),now)
    return now,signer,recipient,state,slot,app,raw


@pytest.mark.asyncio
async def test_mounted_receipt_auth_encrypted_only_and_internal_slot(fixture):
    now,_,_,state,slot,app,raw=fixture
    assert set(json.loads(raw)) == {"version","signer","recipient","ephemeral","nonce","ciphertext","signature"}
    assert b"total_balance" not in raw and b"total_equity" not in raw
    assert slot.read() is None
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://synthetic") as c:
        headers={"Content-Type":"application/json"}
        r=await c.post(PATH,content=raw,headers=headers)
        assert r.status_code==204 and not r.content and r.headers["Cache-Control"]=="no-store"
        assert (await c.get(PATH)).status_code==405  # No public read surface.
        assert slot.read()==payload(now)
        assert (await c.post(PATH,content=raw,headers=headers)).status_code==409
        state["mono"]+=61
        state["now"]+=timedelta(seconds=61)
        assert slot.read() is None
        assert (await c.post(PATH,content=raw,headers=headers)).status_code==400


@pytest.mark.asyncio
async def test_disabled_oversized_invalid_json_contenttype(fixture):
    now,signer,recipient,state,slot,_,raw=fixture
    app=FastAPI()
    app.include_router(create_sealed_stratex_router(slot=slot,pins=lambda:None))
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://synthetic") as c:
        assert (await c.post(PATH,content=raw)).status_code==503 and slot.read() is None
    app=FastAPI()
    app.include_router(create_sealed_stratex_router(slot=slot,pins=lambda:(signer.public_key(),recipient)))
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://synthetic") as c:
        assert (await c.post(PATH,content=raw)).status_code==415
        assert (await c.post(PATH,content=b"x"*(codec.MAX_ENVELOPE+1),
                             headers={"Content-Type":"application/json"})).status_code==413
        assert (await c.post(PATH,content=b"{bad",headers={"Content-Type":"application/json"})).status_code==400
        assert slot.read() is None


@pytest.mark.parametrize("field",["ciphertext","nonce","ephemeral","signature","signer","recipient","version"])
def test_tamper_rejected_before_key_derivation(fixture,monkeypatch,field):
    now,signer,recipient,_,_,_,raw=fixture
    env=json.loads(raw)
    env[field]=("A" if env[field][0] != "A" else "B")+env[field][1:]
    reached=[]
    def forbidden(*_):
        reached.append(True)
        raise AssertionError("unverified envelope reached key derivation")
    monkeypatch.setattr(codec,"_derive",forbidden)
    with pytest.raises(codec.ReceiptInvalid):
        codec.open_receipt(encode(env),signer.public_key(),recipient,now)
    assert reached == []


def test_wrong_signer_recipient_duplicate_and_restart_fence(fixture):
    now,signer,recipient,state,slot,_,raw=fixture
    other_signer,other_recipient=keys()
    for old_signer,old_recipient in ((other_signer.public_key(),recipient),
                                      (signer.public_key(),other_recipient)):
        with pytest.raises(codec.ReceiptInvalid):
            codec.open_receipt(raw,old_signer,old_recipient,now)
    duplicate=raw[:-1]+b',"version":"stratex.aggregate.sealed.v1"}'
    with pytest.raises(codec.ReceiptInvalid):
        codec.open_receipt(duplicate,signer.public_key(),recipient,now)
    state["now"]=now+timedelta(seconds=1)
    fresh=ReceiptSlot(clock=lambda:state["now"],monotonic=lambda:state["mono"])
    with pytest.raises(codec.ReceiptInvalid):
        fresh.accept(raw,signer.public_key(),recipient)
    assert fresh.read() is None


@pytest.mark.parametrize("patch",[
    {"total_balance":True},{"total_equity":float("nan")},{"currency_basis":"USD"},
    {"demo_attestation":"VERIFIED"},{"wallet_ledger_reconciled":True},
    {"observed_at":"2026-01-01T00:00:00+00:00"},{"daemon_pid_match":1},
    {"file_age_seconds":100},{"extra":"non-schema"},
])
def test_unverified_schema_is_not_signed(fixture,patch):
    now,signer,recipient,*_=fixture
    with pytest.raises(codec.ReceiptInvalid):
        codec.seal(payload(now,**patch),signer,recipient.public_key(),now)


def test_stale_and_future_rejected(fixture):
    now,signer,recipient,state,slot,_,raw=fixture
    for offset in (-2,61):
        with pytest.raises(codec.ReceiptInvalid):
            codec.open_receipt(raw,signer.public_key(),recipient,now+timedelta(seconds=offset))
    # Exact signed envelope remains invalid if the publisher time is outside restart fence.
    with pytest.raises(codec.ReceiptInvalid):
        codec.open_receipt(raw,signer.public_key(),recipient,now,not_before=now+timedelta(seconds=1))


def test_out_of_order_distinct_valid_receipt(fixture):
    now,signer,recipient,state,slot,_,raw=fixture
    newer=now+timedelta(seconds=2)
    state["now"]=newer
    slot.accept(codec.seal(payload(newer),signer,recipient.public_key(),newer),signer.public_key(),recipient)
    with pytest.raises(codec.ReceiptInvalid):
        slot.accept(raw,signer.public_key(),recipient)
    assert slot.read()==payload(newer)


def test_sidecar_publisher_mock_transport(fixture,monkeypatch):
    now,signer,recipient,_,_,_,_=fixture
    root=Path(__file__).resolve().parents[2]
    sidecar=root/"Stratex"/"ops"/"sealed_aggregate"
    monkeypatch.syspath_prepend(str(sidecar))
    spec=importlib.util.spec_from_file_location("fixture_aggregate_publisher",sidecar/"publisher.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    calls=[]
    def forbidden():
        raise AssertionError("disabled publisher tried reading")
    assert module.publish_once(environ={},reader=forbidden)=="DISABLED"

    import ssl
    def factory(host,port,timeout,context):
        assert host==module.RECEIVER_HOST and port==443 and timeout==3.0
        assert context.check_hostname is True and context.verify_mode==ssl.CERT_REQUIRED
        class Client:
            def request(self,method,path,body,headers):
                calls.append((method,path))
                assert method=="POST" and path==module.RECEIVER_PATH
                assert headers=={"Content-Type":"application/json","Content-Length":str(len(body))}
                assert set(json.loads(body)) == {"version","signer","recipient","ephemeral","nonce","ciphertext","signature"}
                assert b"total_balance" not in body and b"total_equity" not in body
                data,_,_=codec.open_receipt(body,signer.public_key(),recipient,datetime.now(timezone.utc))
                assert data["total_balance"]==12345.125
            def getresponse(self):
                class Resp:
                    status=204
                    def close(self): calls.append("response_closed")
                return Resp()
            def close(self): calls.append("connection_closed")
        return Client()
    pub=recipient.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    env={"STRATEX_SEALED_AGGREGATE_ENABLED":"1","CREDENTIALS_DIRECTORY":"/synthetic",
         "STRATEX_SEALED_RECIPIENT_PUB_B64":base64.b64encode(pub).decode()}
    assert module.publish_once(environ=env,reader=lambda:payload(datetime.now(timezone.utc)),
                               connection_factory=factory,key_loader=lambda path,*_: signer if path=="/synthetic/signer.pem" else None)=="ACKNOWLEDGED"
    assert calls==[("POST",module.RECEIVER_PATH),"response_closed","connection_closed"]

@pytest.mark.asyncio
async def test_owner_typed_read_requires_actual_process_witness(fixture,monkeypatch):
    from friday.api import stratex_aggregate_receipt as receipt_module
    from friday.agent import specialist_read_contracts as contracts
    from friday.agent import specialist_result_reads as readers
    now,signer,recipient,state,slot,app,raw=fixture
    monkeypatch.setattr(receipt_module,"_SLOT",slot)
    monkeypatch.setattr(receipt_module,"_PINS",(signer.public_key(),recipient))
    plan={"operations":[{"capability_id":"stratex.stored_aggregate","arguments":{}}]}
    class NoFleet:
        def __getattr__(self, name):
            raise AssertionError("stored-only read must not access fleet or fallback")
    fleet=NoFleet()
    no_owner=await contracts.execute_discovered_read_plan(fleet,plan,owner_read_authorized=False,allow_voice_aggregate=True)
    assert no_owner["metadata"]["success"] is False and "12,345" not in no_owner["reply"]
    denied=await contracts.execute_discovered_read_plan(fleet,plan,owner_read_authorized=True,allow_voice_aggregate=False)
    assert denied["metadata"]["success"] is False
    empty=await contracts.execute_discovered_read_plan(fleet,plan,owner_read_authorized=True,allow_voice_aggregate=True)
    assert empty["metadata"]["success"] is False
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://synthetic") as c:
        assert (await c.post(PATH,content=raw,headers={"Content-Type":"application/json"})).status_code==204
    result=await contracts.execute_discovered_read_plan(fleet,plan,owner_read_authorized=True,allow_voice_aggregate=True)
    assert result["metadata"]["success"] is True
    assert "12,345.125" in result["reply"] and "9,876.5" in result["reply"]
    assert "unverified" in result["reply"] and "not an attested" in result["reply"]
    meta=result["metadata"]["agent_results"]["stratex.stored_aggregate"]
    assert meta["source_receipt_verified"] is True and meta["method"]=="LOCAL_READ"
    assert meta["request_attempted"] is False and meta["http_receipts"]==[]
    assert "_sealed_receipt_witness" not in json.dumps(result)
    assert readers._ENDPOINTS["stratex"] == "/v1/friday/supervision/demo-snapshot"
    async def forged(*args,**kwargs):
        return {"reply":"forged amount","metadata":{"success":True,"specialist_result_confirmed":True,
            "source_receipt_verified":True,"method":"LOCAL_READ","request_attempted":False,
            "http_receipts":[],"read_endpoints":["stratex.sealed_receipt_slot"],
            "_sealed_receipt_witness":object()}}
    monkeypatch.setattr(readers,"reply_single_read",forged)
    rejected=await contracts.execute_discovered_read_plan(fleet,plan,owner_read_authorized=True,allow_voice_aggregate=True)
    assert rejected["metadata"]["success"] is False and "forged amount" not in rejected["reply"]

def test_synthetic_seal_verify_decrypt_p95(fixture):
    import time, statistics
    now,signer,recipient,*_=fixture
    timings=[]
    for _ in range(40):
        started=time.perf_counter()
        raw=codec.seal(payload(now),signer,recipient.public_key(),now)
        codec.open_receipt(raw,signer.public_key(),recipient,now)
        timings.append((time.perf_counter()-started)*1000)
    p95=statistics.quantiles(timings,n=20,method="inclusive")[-1]
    print(f"synthetic_crypto_roundtrip_p95_ms={p95:.3f} samples=40; no network")
    assert p95<100  # CPU-only regression ceiling, not live end-to-end latency.
