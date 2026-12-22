"""Owner-scoped persisted demo snapshot regressions; no venue, orders or credentials."""
import ast
import copy
import datetime as dt
import math
from pathlib import Path
from types import SimpleNamespace
import pytest
from flask import Blueprint, Flask
import owner_demo_snapshot as owner
from security_hardening import require_api_scope,SCOPE_FRIDAY

NOW=dt.datetime(2026,12,22,18,0,tzinfo=dt.timezone.utc)
PATH="/v1/friday/supervision/demo-snapshot"
KEY="synthetic-owner-demo-fixture"
ROOT=Path(__file__).resolve().parents[1]

def fixture_book():
    adapter=SimpleNamespace(environment="demo",testnet=True,base_url="https://demo-fapi.binance.com")
    obs=owner.make_observation({"binance_futures":adapter},{"binance_futures":10090.25},{"binance_futures":22},(NOW-dt.timedelta(seconds=15)).timestamp())
    return {"heartbeat":{"pid":123,"status":"RUNNING","timestamp":(NOW-dt.timedelta(seconds=2)).isoformat(),"venues":["binance_futures"],"binance_connected":True,"owner_demo_snapshot":obs,"open_positions":22},"scorecard":{"generated_at":(NOW-dt.timedelta(seconds=90)).isoformat(),"fresh":True},"rows":[{} for _ in range(21)],"rows_withheld":False}

@pytest.fixture
def harness(tmp_path,monkeypatch):
    # No service secrets; use a dedicated synthetic FRIDAY key and read-only key.
    for name in ("BOT_API_KEY","API_KEY_CONTROL","API_KEY_READONLY","API_KEY_FRIDAY","STRATEX_API_KEY"):
        monkeypatch.delenv(name,raising=False)
    monkeypatch.setenv("STRATEX_API_KEY",KEY)
    monkeypatch.setenv("API_KEY_READONLY","synthetic-readonly-fixture")
    ledger=tmp_path/"fill_ledger.jsonl"
    ledger.write_text('{"record_type":"FILL"}\n{"record_type":"RESET_BOUNDARY"}\n{"record_type":"FILL"}\n')
    state={"book":fixture_book(),"blocked":True,"reads":0}
    def read():
        state["reads"]+=1
        return state["book"]
    app=Flask(__name__);bp=Blueprint("owner",__name__)
    owner.register_owner_demo_snapshot(bp,require_api_scope(scope=SCOPE_FRIDAY,is_control=False),lambda:state["blocked"],book_reader=read,ledger_path=ledger,clock=lambda:NOW)
    app.register_blueprint(bp)
    return app.test_client(),state,ledger

def get(client,key=KEY):
    return client.get(PATH,headers={"X-API-KEY":key})

def test_actual_flask_scope_and_mismatched_scorecard(harness):
    client,state,ledger=harness
    before=ledger.read_bytes()
    assert get(client,"synthetic-readonly-fixture").status_code==401
    assert state["reads"]==0
    assert client.post(PATH,headers={"X-API-KEY":KEY}).status_code==405
    r=get(client);assert r.status_code==200;r=r.get_json()["data"]
    assert r["demo_attested"] is True and r["live_trading_enabled"] is False
    assert r["balance"]==10090.25 and r["open_positions_count"]==22 and r["currency_basis"]=="USDT"
    assert r["scorecard"]["status"]=="COUNT_MISMATCH" and r["scorecard"]["position_rows_count"]==21
    assert r["ledger"]["fill_count"]==2 and ledger.read_bytes()==before
    assert "positions" not in r and "current_positions" not in r

def test_stale_pulse_wrong_demo_and_recovery(harness):
    client,state,_=harness
    hb=state["book"]["heartbeat"];obs=hb["owner_demo_snapshot"]
    obs["observed_at"]=(NOW-dt.timedelta(seconds=61)).isoformat()
    assert get(client).get_json()["reason"]=="risk_observation_stale_or_invalid"
    state["book"]=fixture_book()
    state["book"]["heartbeat"]["owner_demo_snapshot"]["demo_attested"]=False
    assert get(client).get_json()["reason"]=="demo_runtime_attestation_invalid"
    state["book"]=fixture_book();state["book"]["heartbeat"].pop("owner_demo_snapshot")
    assert get(client).get_json()["reason"]=="demo_runtime_attestation_missing"
    state["book"]=fixture_book();state["book"]["heartbeat"]["owner_demo_snapshot"]["position_read_verified"]=False
    assert get(client).get_json()["reason"]=="portfolio_read_not_verified"
    state["book"]=fixture_book();state["book"]["rows"]=[{} for _ in range(22)]
    recovered=get(client)
    assert recovered.status_code==200 and recovered.headers["Cache-Control"]=="no-store"
    assert recovered.get_json()["data"]["scorecard"]["status"]=="MATCHED"

def test_stale_scorecard_malformed_ledger_and_live_guard(harness):
    client,state,ledger=harness
    state["book"]["scorecard"]["fresh"]=False
    ledger.write_text('{"record_type":"FILL"}\ninvalid\n')
    result=get(client).get_json()["data"]
    assert result["scorecard"]["status"]=="STALE" and result["scorecard"]["position_rows_count"] is None
    assert result["ledger"]["status"]=="INVALID" and result["ledger"]["fill_count"] is None
    state["blocked"]=False
    assert get(client).get_json()["reason"]=="live_money_guard_unverified"

def test_exact_demo_host_and_count_producer():
    t=NOW.timestamp()
    for url in ("https://demo-fapi.binance.com.evil.invalid","https://fapi.binance.com","http://demo-fapi.binance.com","https://demo-fapi.binance.com@evil.invalid"):
        a=SimpleNamespace(environment="demo",testnet=True,base_url=url)
        assert owner.make_observation({"binance_futures":a},{"binance_futures":1.0},{"binance_futures":0},t) is None
    a=SimpleNamespace(environment="demo",testnet=True,base_url="https://demo-fapi.binance.com")
    assert owner.make_observation({"binance_futures":a},{"binance_futures":1.0},{},t) is None
    assert owner.make_observation({"binance_futures":a},{"binance_futures":1.0},{"binance_futures":0},t)["open_positions_count"]==0

def method(path,cls,name,namespace):
    tree=ast.parse((ROOT/path).read_text())
    target=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==cls)
    fn=next(x for x in target.body if isinstance(x,ast.FunctionDef) and x.name==name)
    module=ast.Module(body=[fn],type_ignores=[]);ast.fix_missing_locations(module)
    exec(compile(module,str(ROOT/path),"exec"),namespace)
    return namespace[name]

def test_real_strict_owner_position_method_malformed_vs_flat():
    ns={"Optional":__import__("typing").Optional,"List":list,"UnifiedPosition":object,"math":math,"logger":SimpleNamespace(warning=lambda *a:None)}
    fn=method("exchanges/binance_futures_adapter.py","BinanceFuturesAdapter","get_owner_positions_or_none",ns)
    class Fake:
        _has_credentials=lambda self:True
        _get=lambda self,*a,**k:self.data
        _parse_positions=lambda self,data:[x for x in data if float(x["positionAmt"])!=0]
    f=Fake()
    for payload in (None,{},[{}],[{"positionAmt":"NaN"}]):
        f.data=payload;assert fn(f) is None
    f.data=[];assert fn(f)==[]
    f.data=[{"positionAmt":"1"},{"positionAmt":"0"}];assert len(fn(f))==1


def test_actual_risk_producer_preserves_legacy_and_pulse_preserves_observation():
    import copy, threading, time, typing
    ns={"Dict":dict,"Any":typing.Any,"List":list,"math":math,"time":time,
        "logger":SimpleNamespace(debug=lambda *a:None)}
    producer=method("autonomy/multi_venue_engine.py","MultiVenueEngine","get_risk_summary",ns)
    class FakeVenue:
        environment="demo"
        testnet=True
        base_url="https://demo-fapi.binance.com"
        calls=0
        def get_owner_positions_or_none(self):
            self.calls+=1
            return [object()]*22
    class FakeEngine:
        venues={"binance_futures":FakeVenue()}
        venue_health={"binance_futures":{"ok":True}}
        realized_pnl=0.0;daily_realized_pnl=0.0;daily_start_equity=10000.0
        daily_loss_limit_hit=False;max_total_positions=99
        _check_daily_reset=lambda self:None
        get_position_count=lambda self,*a:23
        _venue_account=lambda self,*a:({"balance":10090.25,"owner_wallet_balance":10090.25,"wallet_balance_verified":True,"unrealized_pnl":0},10090.25,True)
    engine=FakeEngine()
    risk=producer(engine);obs=risk["owner_demo_snapshot"]
    assert risk["positions"]==23 and obs["open_positions_count"]==22
    assert obs["balance"]==10090.25 and engine.venues["binance_futures"].calls==1
    assert obs["demo_attested"] is True
    ns={"time":time,"copy":copy,"datetime":dt}
    pulse=method("autonomy/run_daemon.py","StratexTradingEngine","_flush_heartbeat_snapshot",ns)
    class FakePulse:
        _heartbeat_snapshot={"owner_demo_snapshot":obs,"timestamp":"old","updated_at":0}
        _heartbeat_state=lambda self:threading.Lock()
        def _write_heartbeat_payload(self,payload):
            self.published=payload
            return True
    holder=FakePulse()
    assert pulse(holder) is True
    assert holder.published["owner_demo_snapshot"]==obs
    assert holder.published["timestamp"]!="old"
