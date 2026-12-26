"""Exact live-base FRIDAY typed read boundary plus isolated producer envelope.

No real venue/credentials, production route, provider, DB or trade. A fake
connection provides a synthetic response, generated fixture keys only.
"""
import json
import sys
from datetime import datetime,timezone,timedelta
from pathlib import Path
from types import SimpleNamespace
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from friday.agent import specialist_result_reads as readers
from friday.agent.specialist_read_contracts import discover_read_capabilities,execute_discovered_read_plan
from friday.api.stratex_demo_capability_sealed import DemoReceiptSlot,seal,ReceiptInvalid

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"Stratex"))
from demo_account_read_only import read_demo_account_capabilities,HOST,PATH

def plan(ident,arguments=None):
    return {"operations":[{"capability_id":ident,"arguments":{} if arguments is None else arguments}]}

@pytest.mark.asyncio
async def test_exact_mounted_read_boundary_with_fixture_and_no_dispatch(monkeypatch):
    async def forbidden(*args,**kwargs):
        raise AssertionError("ordinary reader or network fallback used")
    monkeypatch.setattr(readers,"reply_single_read",forbidden)
    calls=[]
    payload={"multiAssetsMargin":False,"totalWalletBalance":"100.25","totalUnrealizedProfit":"4.00",
        "totalMarginBalance":"104.25","assets":[{"asset":"USDT","walletBalance":"100.25",
        "marginBalance":"104.25","unrealizedProfit":"4.00"}],"positions":[]}
    class Response:
        status=200
        def getheader(self,name):return None
        def read(self,n):return json.dumps(payload).encode()
        def close(self):pass
    class Connection:
        def request(self,method,path,headers):
            assert method=="GET" and path.startswith(PATH+"?timestamp=")
            calls.append(method)
        def getresponse(self):return Response()
        def close(self):pass
    def factory(host,port,timeout,context):
        assert host==HOST and port==443 and timeout==5 and context.check_hostname
        return Connection()
    signer=Ed25519PrivateKey.generate();recipient=X25519PrivateKey.generate()
    now=[datetime.now(timezone.utc)];mono=[0.]
    slot=DemoReceiptSlot(enabled=True,signer=signer.public_key(),recipient=recipient,
                         clock=lambda:now[0],monotonic=lambda:mono[0])
    data=read_demo_account_capabilities(api_key="fixture",secret_key="fixture-only",
        config=SimpleNamespace(TRADING_MODE="TESTNET",LIVE_TRADING_ENABLED=False),
        environment="demo",credential_scope_verified=True,connection_factory=factory)
    assert calls==["GET"]
    now[0]=datetime.fromisoformat(data["observed_at"])
    raw=seal(data,signer,recipient.public_key(),now[0])
    slot.accept(raw)
    async def execute(p,authorized=True,review=slot,**kwargs):
        return await execute_discovered_read_plan(object(),p,owner_read_authorized=authorized,
                                                  review_demo_receipt_slot=review,**kwargs)
    wallet=await execute(plan("stratex.demo_wallet"))
    assert wallet["metadata"]["success"] and "100.25 USDT" in wallet["reply"]
    assert "104.25" not in wallet["reply"] and "reconciliation are unverified" in wallet["reply"]
    evidence=wallet["metadata"]["agent_results"]["stratex.demo_wallet"]
    assert evidence=={"confirmed":True,"partial_evidence":False,"http_receipts":[],
        "read_endpoints":["stratex.review_demo_capability_slot"],"request_attempted":False,
        "method":"LOCAL_READ","source_receipt_verified":True,"automatic_retry":False}
    equity=await execute(plan("stratex.demo_equity"))
    assert equity["metadata"]["success"] and "104.25 USDT" in equity["reply"] and "100.25" not in equity["reply"]
    positions=await execute(plan("stratex.demo_positions"))
    assert not positions["metadata"]["success"] and "unavailable" in positions["reply"]
    assert "0 active" not in positions["reply"]
    for rejected in (
         await execute(plan("stratex.demo_wallet"),authorized=False),
         await execute(plan("stratex.demo_wallet"),review=None),
         await execute(plan("stratex.demo_wallet"),review=object()),
         await execute(plan("stratex.demo_wallet",{"owner_read_authorized":True})),
         await execute({"operations":[*plan("stratex.demo_wallet")["operations"],*plan("stratex.stored_aggregate")["operations"]]}),
         await execute(plan("stratex.demo_wallet"),allow_voice_aggregate=True),
         await execute(plan("stratex.stored_aggregate")),
         await execute(plan("stratex.demo_wallet"),allow_text_aggregate=True)):
        assert not rejected["metadata"]["plan_validated"] and "100.25" not in rejected["reply"]
    disabled=DemoReceiptSlot()
    assert not (await execute(plan("stratex.demo_wallet"),review=disabled))["metadata"]["success"]
    assert not any(x["capability_id"] in {"stratex.demo_wallet","stratex.demo_equity","stratex.demo_positions"}
                   for x in discover_read_capabilities())
    with pytest.raises(ReceiptInvalid,match="REPLAYED_DEMO_RECEIPT"):slot.accept(raw)
    mono[0]+=61;now[0]+=timedelta(seconds=61)
    assert not (await execute(plan("stratex.demo_wallet")))["metadata"]["success"]
    assert calls==["GET"]
