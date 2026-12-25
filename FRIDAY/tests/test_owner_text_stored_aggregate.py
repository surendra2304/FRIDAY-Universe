"""Actual mounted owner text receipt scope: no live accounts, credentials or provider."""
from __future__ import annotations

from contextlib import ExitStack
from datetime import datetime, timezone, timedelta
import json
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from friday.api import server, owner_read_session, stratex_aggregate_receipt as receipt
from friday.agent import specialist_read_contracts as contracts, specialist_result_reads as readers
from friday.agent import stratex_aggregate_sealed as codec
from friday.persona import public_text
from friday.routing.specialist_semantic_planner import SpecialistSemanticPlanner, parse_model_plan
from friday.voice import owner_session

OWNER="synthetic-owner-key-123456789"
VOICE="synthetic-voice-key-0123456789-abcd"
AGG="stratex.stored_aggregate"
DEMO="stratex.demo_snapshot"


def payload(balance, equity, now):
    at=now.isoformat()
    return {"schema":"stratex.stored_aggregate.v1","source":"daemon_heartbeat",
            "evidence_scope":"legacy_daemon_stored_aggregate","total_balance":balance,
            "total_equity":equity,"published_at":at,"heartbeat_age_seconds":0.0,
            "file_age_seconds":0.0,"read_at":at,"observed_at":None,
            "observation_status":"UNVERIFIED","daemon_pid":42,"daemon_pid_match":True,
            "currency_basis":None,"account_scope":"UNVERIFIED","demo_attestation":"UNVERIFIED",
            "account_identity_verified":False,"wallet_ledger_reconciled":False,
            "reconciliation_status":"UNVERIFIED"}


class Model:
    def __init__(self):
        self.ops=[{"capability_id":AGG,"arguments":{}}]
        self.calls=[]
        self.fail=False
    def generate(self,messages,tools):
        assert tools==[]
        self.calls.append([m.content for m in messages])
        if self.fail:raise RuntimeError("synthetic model outage")
        return SimpleNamespace(content=json.dumps({"disposition":"read","operations":self.ops}),tool_calls=[])


@pytest.fixture
def harness():
    model=Model()
    signer=Ed25519PrivateKey.generate(); recipient=X25519PrivateKey.generate()
    clock=[datetime.now(timezone.utc)];mono=[10.0]
    slot=receipt.ReceiptSlot(clock=lambda:clock[0],monotonic=lambda:mono[0])
    calls={"slot":0,"peer":[]}
    original=slot.read_with_witness
    def read():
        calls["slot"]+=1
        return original()
    # Truly independent cryptographic fixture; values change with each
    # producer observation, not the utterance or model response.
    def publish(balance,equity):
        clock[0]=datetime.now(timezone.utc)
        raw=codec.seal(payload(balance,equity,clock[0]),signer,recipient.public_key(),clock[0])
        slot.accept(raw,signer.public_key(),recipient)
        return raw
    def advance(seconds):
        clock[0]+=timedelta(seconds=seconds);mono[0]+=seconds
    real=httpx.AsyncClient
    def peer(req):
        calls["peer"].append((req.method,req.url.path))
        return httpx.Response(404,json={})
    fleet=SimpleNamespace(stratex_url="https://stratex.invalid",stratex_key="fixture")
    history_begin=AsyncMock(return_value=SimpleNamespace(id="fixture"))
    history_finalize=AsyncMock()
    with ExitStack() as stack:
        for obj,name,value in [
            (server,"_control_secret",lambda:OWNER),(server,"_control_secret_is_usable",lambda _:True),
            (server,"_origin_allowed",lambda *_:True),
            (server,"_live_settings",lambda:SimpleNamespace(require_api_key_on_loopback=False)),
            (server,"_begin_conversation_entry",history_begin),
            (server,"_finalize_conversation_entry",history_finalize),
            (server,"agent",SimpleNamespace(llm=model)),
            (server,"fleet_client",fleet),(receipt,"_SLOT",slot),(receipt,"_PINS",(signer.public_key(),recipient)),
            (slot,"read_with_witness",read),(public_text,"_public_primary_provider",lambda p:p),
            (public_text,"_PUBLIC_BUDGET",public_text.PublicBudget()),
        ]:stack.enter_context(patch.object(obj,name,value))
        stack.enter_context(patch.object(readers.httpx,"AsyncClient",side_effect=lambda **kw:real(transport=httpx.MockTransport(peer),**kw)))
        try:
            client=TestClient(server.app,client=("127.0.0.1",50000))
            minted=client.get("/api/control/session",headers={"x-friday-api-key":OWNER})
            assert minted.status_code==200 and minted.json().get("owner_read_token")
            body=minted.json()
            headers={"x-friday-control-token":body["token"],"x-friday-owner-read-token":body["owner_read_token"]}
            assert owner_read_session.owner_read_token_valid(body["owner_read_token"],OWNER,body["token"])
            yield SimpleNamespace(client=client,model=model,headers=headers,slot=slot,calls=calls,
                                  signer=signer,recipient=recipient,publish=publish,advance=advance,clock=clock,
                                  history_begin=history_begin,history_finalize=history_finalize)
        finally:
            pass


def catalogue(model):
    prompt=model.calls[-1][0]
    return json.loads(prompt.split("\n\nCatalogue:\n",1)[1])


@pytest.mark.parametrize("question,balance,equity",[
    ("How much is my Stratex stored trading balance at the moment?",125.5,130.75),
    ("Tell me the latest Stratex stored aggregate equity.",987.75,1000.125),
    ("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",432.1,435.2),
])
def test_explicit_owner_scoped_natural_aggregate_read_real_receipt(harness,question,balance,equity,caplog):
    h=harness;caplog.set_level("INFO")
    h.publish(balance,equity)
    r=h.client.post("/api/chat",headers=h.headers,json={"message":question})
    assert r.status_code==200,r.text
    body=r.json();meta=body["metadata"]
    assert meta["semantic_disposition"]=="read" and meta["action_authorized"] is False
    assert meta["confirmed_read_count"]==1 and meta["success"] is True
    item=meta["agent_results"][AGG]
    assert item["method"]=="LOCAL_READ" and item["source_receipt_verified"] is True
    assert item["http_receipts"]==[] and item["request_attempted"] is False
    assert item["read_endpoints"]==["stratex.sealed_receipt_slot"]
    assert f"{balance:,}" in body["reply"] and f"{equity:,}" in body["reply"]
    assert "unverified" in body["reply"] and "not an attested" in body["reply"]
    assert "currency" in body["reply"].lower() and "no new task or trade" in body["reply"].lower()
    assert h.calls=={"slot":1,"peer":[]}
    h.history_begin.assert_not_awaited();h.history_finalize.assert_not_awaited()
    ids={entry["capability_id"] for entry in catalogue(h.model)}
    assert {AGG,DEMO}<=ids and len(h.model.calls)==1
    assert not any(f"{balance:,}" in message for message in h.model.calls[0])
    assert "no-store" in r.headers["cache-control"]
    assert owner_read_session.owner_text_read_authorized.get() is False
    markers=[x.getMessage() for x in caplog.records if x.getMessage().startswith("OWNER_TEXT_ACCEPTANCE_API")]
    assert markers==["OWNER_TEXT_ACCEPTANCE_API stored_result=stratex_stored_aggregate_confirmed"]
    assert all(str(balance) not in m and question not in m for m in markers)


def test_model_cannot_select_aggregate_without_text_proof_even_with_internal_flag(harness):
    h=harness;h.publish(125.5,130)
    plan={"operations":[{"capability_id":AGG,"arguments":{}}]}
    assert AGG not in [x["capability_id"] for x in contracts.discover_read_capabilities(allow_text_aggregate=True)]
    with pytest.raises(contracts.InvalidReadPlan):contracts.validate_read_plan(plan,allow_text_aggregate=True)
    model=SimpleNamespace(content=json.dumps({"disposition":"read",**plan}),tool_calls=[])
    assert not parse_model_plan(model,allow_text_aggregate=True).has_valid_read


@pytest.mark.parametrize("scope",["guest","control","raw-key","raw-plus-for1"])
def test_non_read_token_text_scope_never_reads_sealed_slot(harness,scope):
    h=harness;h.publish(125.5,130)
    headers={"guest":{},"control":{"x-friday-control-token":h.headers["x-friday-control-token"]},
             "raw-key":{"x-friday-api-key":OWNER},"raw-plus-for1":{**h.headers,"x-friday-api-key":OWNER}}[scope]
    r=h.client.post("/api/chat",headers=headers,json={"message":"What is my current balance?"})
    assert r.status_code==200,r.text
    assert "125.5" not in r.text and h.calls=={"slot":0,"peer":[]}
    assert owner_read_session.owner_text_read_authorized.get() is False


def test_guest_model_cannot_smuggle_sealed_capability_through_public_route(harness):
    h=harness;h.publish(125.5,130)
    r=h.client.post("/api/chat",json={"message":"What is the stored balance?"})
    assert r.status_code==200 and r.json()["metadata"]["success"] is False
    assert h.calls=={"slot":0,"peer":[]} and "125.5" not in r.text


@pytest.mark.parametrize("kind",["forged","expired","wrong-session","voice-as-text","mixed-voice"])
def test_invalid_or_other_audience_proofs_reject_before_model_or_slot(harness,kind):
    h=harness;h.publish(125.5,130)
    hdr=dict(h.headers)
    if kind=="forged":hdr["x-friday-owner-read-token"]="invalid"
    elif kind=="expired":
        with patch.object(owner_read_session.time,"time",return_value=time.time()-310):
            expired,_=owner_read_session.mint_owner_read_token(OWNER,hdr["x-friday-control-token"],int(time.time())+1200)
        hdr["x-friday-owner-read-token"]=expired
    elif kind=="wrong-session":
        with patch.object(server.time,"time",return_value=time.time()+1):
            alternate,_=server._mint_control_token(OWNER)
        assert alternate!=hdr["x-friday-control-token"]
        hdr["x-friday-control-token"]=alternate
    else:
        registry=owner_session.VoiceOwnerSessionRegistry()
        issued=registry.issue(VOICE,owner_key_verified=True)
        proof=owner_session.make_voice_bridge_assertion(VOICE,issued["metadata"],room=issued["room"],
            identity=issued["identity"],participant_sid="PA_fixture",message="What is the balance?")
        if kind=="voice-as-text":hdr["x-friday-owner-read-token"]=proof
        else:hdr["x-friday-voice-proof"]=proof
    r=h.client.post("/api/chat",headers=hdr,json={"message":"What is the balance?"})
    assert r.status_code in (401,403),r.text
    assert not h.model.calls and h.calls=={"slot":0,"peer":[]}
    assert owner_read_session.owner_text_read_authorized.get() is False


def test_text_proof_not_accepted_by_dedicated_voice_route(harness):
    h=harness;h.publish(125.5,130)
    r=h.client.post("/api/voice/chat",headers={**h.headers,"origin":"http://127.0.0.1:10000"},
                    json={"message":"What is the balance?"})
    assert r.status_code==403
    assert not h.model.calls and h.calls=={"slot":0,"peer":[]}


@pytest.mark.parametrize("question",[
    "Tell me my demo balance.","Give me my available wallet balance.","How many positions are open?",
    "What is the balance in USD?","How much profit have I made?","What's my P&L?",
    "Give me the live venue balance.","What's my previous balance?",
    "నా డెమో బ్యాలెన్స్ ఎంత?","నా లాభం ఎంత?",
    "How much is the balance and buy more?","Tell me the balance and restart it.",
    "Remember my synthetic preference.",
])
def test_incompatible_model_aggregate_never_substitutes_or_dispatches(harness,question):
    h=harness;h.publish(125.5,130)
    # Intentionally wrong model selection. Validation, not a canned answer,
    # must reject it before reading the actual authenticated slot.
    r=h.client.post("/api/chat",headers=h.headers,json={"message":question})
    assert r.status_code==200,r.text
    assert r.json()["metadata"]["success"] is False and h.calls=={"slot":0,"peer":[]}
    assert "125.5" not in r.text


def test_strict_demo_contract_still_reads_exact_peer_not_sealed_slot(harness):
    h=harness;h.publish(125.5,130)
    h.model.ops=[{"capability_id":DEMO,"arguments":{}}]
    r=h.client.post("/api/chat",headers=h.headers,json={"message":"Tell me my explicit Stratex demo wallet balance."})
    assert r.status_code==200,r.text
    assert "HTTP 404" in r.json()["reply"] and "125.5" not in r.text
    assert h.calls=={"slot":0,"peer":[("GET","/v1/friday/supervision/demo-snapshot")]}


@pytest.mark.parametrize("kind",["stale","replay","tamper","malformed","witness"])
def test_unverified_or_replaced_receipt_never_discloses_amount(harness,kind,caplog):
    h=harness;caplog.set_level("INFO")
    if kind in ("stale","replay","witness"):
        raw=h.publish(125.5,130)
        if kind in ("stale","replay"):
            if kind=="replay":
                with pytest.raises(codec.ReceiptInvalid,match="REPLAYED_RECEIPT"):
                    h.slot.accept(raw,h.signer.public_key(),h.recipient)
            h.advance(61)
        else:
            # Fail the actual current-slot witness check, even if a read
            # was previously successful.
            h.slot.verify_witness=lambda witness: False
    elif kind=="tamper":
        raw=codec.seal(payload(125.5,130,h.clock[0]),h.signer,h.recipient.public_key(),h.clock[0])
        data=json.loads(raw);sig=data["signature"];data["signature"]=("A" if sig[0]!="A" else "B")+sig[1:]
        with pytest.raises(codec.ReceiptInvalid):h.slot.accept(json.dumps(data).encode(),h.signer.public_key(),h.recipient)
    else:
        malformed=payload(125.5,130,h.clock[0]);malformed["currency_basis"]="USD"
        with pytest.raises(codec.ReceiptInvalid):codec.seal(malformed,h.signer,h.recipient.public_key(),h.clock[0])
    r=h.client.post("/api/chat",headers=h.headers,json={"message":"How much is my Stratex balance?"})
    assert r.status_code==200 and r.json()["metadata"]["success"] is False
    assert "125.5" not in r.text and h.calls["peer"]==[]
    markers=[x.getMessage() for x in caplog.records if x.getMessage().startswith("OWNER_TEXT_ACCEPTANCE_API")]
    assert markers==["OWNER_TEXT_ACCEPTANCE_API stored_result=read_not_confirmed"]


@pytest.mark.parametrize("operations",[
    [{"capability_id":AGG,"arguments":{"currency":"USD"}}],
    [{"capability_id":AGG,"arguments":{}},{"capability_id":DEMO,"arguments":{}}],
    [{"capability_id":AGG,"arguments":{}},{"capability_id":"inference.catalogue","arguments":{}}],
])
def test_invalid_or_mixed_plan_rejected_before_read(harness,operations):
    h=harness;h.publish(125.5,130);h.model.ops=operations
    r=h.client.post("/api/chat",headers=h.headers,json={"message":"How much is my Stratex balance?"})
    assert r.status_code==200 and r.json()["metadata"]["success"] is False
    assert h.calls=={"slot":0,"peer":[]} and "125.5" not in r.text


def test_model_outage_never_substitutes_strict_demo_for_unqualified_aggregate(harness):
    h=harness;h.publish(125.5,130);h.model.fail=True
    r=h.client.post("/api/chat",headers=h.headers,json={"message":"Read-only: show Stratex balance."})
    assert r.status_code==200 and r.json()["metadata"]["success"] is False
    assert h.calls=={"slot":0,"peer":[]} and "125.5" not in r.text


@pytest.mark.asyncio
async def test_text_aggregate_flag_without_trusted_context_is_denied():
    model=Model()
    r=await SpecialistSemanticPlanner(model).plan_and_read(object(),"How much is my balance?",
            owner_read_authorized=True,trusted_text_aggregate=True)
    assert r["metadata"]["semantic_disposition"]=="denied" and not model.calls


@pytest.mark.asyncio
async def test_executor_flag_without_text_context_cannot_read_sealed_slot(monkeypatch):
    called=[]
    async def forbidden(*args,**kwargs):
        called.append(True);raise AssertionError("unauthorized read")
    monkeypatch.setattr(readers,"reply_single_read",forbidden)
    result=await contracts.execute_discovered_read_plan(object(),
        {"operations":[{"capability_id":AGG,"arguments":{}}]},
        owner_read_authorized=True,allow_text_aggregate=True)
    assert result["metadata"]["success"] is False and called==[]


@pytest.mark.asyncio
async def test_concurrent_guest_cannot_inherit_owner_aggregate_catalogue_or_slot(harness):
    import asyncio
    h=harness;h.publish(125.5,130)
    def request(headers,question):
        return TestClient(server.app,client=("127.0.0.1",50000)).post("/api/chat",headers=headers,json={"message":question})
    own,guest=await asyncio.gather(
        asyncio.to_thread(request,h.headers,"What is the latest Stratex stored aggregate balance?"),
        asyncio.to_thread(request,{},"What is the latest Stratex stored aggregate balance?"),
    )
    assert own.status_code==200 and own.json()["metadata"]["success"] is True
    assert "125.5" in own.text and "125.5" not in guest.text
    assert guest.json()["metadata"]["success"] is False and h.calls=={"slot":1,"peer":[]}
    assert sum("Catalogue:" in call[0] and AGG in call[0] for call in h.model.calls)==1
    assert owner_read_session.owner_text_read_authorized.get() is False
    h.history_begin.assert_not_awaited()


def test_remote_control_only_cannot_read_but_explicit_for1_can(harness):
    h=harness;h.publish(125.5,130)
    remote=TestClient(server.app,client=("203.0.113.5",50000))
    denied=remote.post("/api/chat",headers={"x-friday-control-token":h.headers["x-friday-control-token"]},
                       json={"message":"What is the latest Stratex stored balance?"})
    assert denied.status_code==200 and "125.5" not in denied.text
    assert h.calls=={"slot":0,"peer":[]}
    accepted=remote.post("/api/chat",headers=h.headers,json={"message":"What is the latest Stratex stored balance?"})
    assert accepted.status_code==200 and accepted.json()["metadata"]["success"] is True
    assert "125.5" in accepted.text and h.calls=={"slot":1,"peer":[]}


@pytest.mark.parametrize("question", [
    "What is the weather in Bhimavaram?",
    "How much is my bank balance?",
    "How much is my balance?",
    "నా బ్యాలెన్స్ ఎంత?",
    "Show the latest IntelX research report.",
    "Tell me Stratex news headlines.",
    "What is my Stratex OANDA balance?",
    "Can I know Stratex balance on another exchange?",
])
def test_scoped_owner_text_aggregate_wrong_peer_or_missing_evidence_refused(harness,question):
    h=harness;h.publish(125.5,130)
    r=h.client.post("/api/chat",headers=h.headers,json={"message":question})
    assert r.status_code==200,r.text
    assert r.json()["metadata"]["success"] is False
    assert h.calls=={"slot":0,"peer":[]} and "125.5" not in r.text


@pytest.mark.parametrize("question", [
    "Stratex balance ఎంత? కాల్ చెయ్యకు.",
    "Stratex balance with ghp_\u200b"+"x"*32,
    "Stratex balance and ＵＰＬＯＡＤ something.",
    "Stratex balance and కొత్త పని చేయి.",
])
def test_scoped_owner_text_normalized_sensitive_or_action_veto_before_model(harness,question):
    h=harness;h.publish(125.5,130)
    r=h.client.post("/api/chat",headers=h.headers,json={"message":question})
    assert r.status_code==200,r.text
    assert r.json()["metadata"]["success"] is False
    assert not h.model.calls and h.calls=={"slot":0,"peer":[]}


@pytest.mark.parametrize("question", [
    "Read-only: Show Stratex Binance Futures USDT demo wallet balance.",
    "Can I know the Stratex Binance Futures USDT demo wallet balance?",
    "స్ట్రాటెక్స్ డెమో బ్యాలెన్స్ ఎంత?",
])
def test_scoped_owner_text_demo_explicit_supported_source(harness,question):
    h=harness;h.publish(125.5,130)
    h.model.ops=[{"capability_id":DEMO,"arguments":{}}]
    r=h.client.post("/api/chat",headers=h.headers,json={"message":question})
    assert r.status_code==200,r.text
    assert r.json()["metadata"]["semantic_disposition"]=="read"
    assert h.calls=={"slot":0,"peer":[("GET","/v1/friday/supervision/demo-snapshot")]}
    assert "125.5" not in r.text


@pytest.mark.parametrize("question", [
    "Read-only: Show Stratex Bybit demo balance.",
    "Can I know Stratex Bybit demo wallet balance?",
    "What is my Stratex OANDA demo balance?",
    "Show Stratex software demo.",
    "How much is the Stratex balance?",
    "How much is my paper wallet?",
    "Read-only: show Stratex demo balance without using any tools.",
    "స్ట్రాటెక్స్ డెమో బ్యాలెన్స్ ఎంత? టూల్స్ ఉపయోగించవద్దు.",
])
def test_scoped_owner_text_wrong_demo_scope_never_reads(harness,question):
    h=harness;h.publish(125.5,130)
    h.model.ops=[{"capability_id":DEMO,"arguments":{}}]
    r=h.client.post("/api/chat",headers=h.headers,json={"message":question})
    assert r.status_code==200,r.text
    assert not r.json()["metadata"]["success"] and h.calls=={"slot":0,"peer":[]}
    assert "125.5" not in r.text


def test_scoped_owner_text_explicit_demo_model_outage_not_substituted(harness):
    h=harness;h.publish(125.5,130);h.model.fail=True
    r=h.client.post("/api/chat",headers=h.headers,
                   json={"message":"Can I know Stratex Bybit demo wallet balance?"})
    assert r.status_code==200,r.text
    assert not r.json()["metadata"]["success"] and h.calls=={"slot":0,"peer":[]}
