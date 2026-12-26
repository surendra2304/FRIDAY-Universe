"""Offline contract tests for the owner-authorized Stratex demo result reader."""
from datetime import datetime, timedelta, timezone

import pytest
from flask import Flask

from api import demo_snapshot, friday_supervision
import security_hardening


PATH = "/v1/friday/supervision/demo-snapshot"
_strict_ledger_reader = demo_snapshot._ledger


@pytest.fixture
def snapshot_client(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(friday_supervision.friday_supervision_bp)
    monkeypatch.setattr(security_hardening, "get_configured_api_keys",
                        lambda: {"fixture": {"role": "FRIDAY", "scopes": [security_hardening.SCOPE_FRIDAY]}})
    monkeypatch.setattr(security_hardening._security_monitor, "is_ip_blocked", lambda _: False)
    monkeypatch.setattr(security_hardening._security_monitor, "record_auth_failure", lambda *args: None)
    for limiter in (security_hardening._ip_rate_limiter, security_hardening._read_rate_limiter):
        monkeypatch.setattr(limiter, "is_allowed", lambda *args, **kwargs: (True, 10, 0))
    monkeypatch.setattr(demo_snapshot.config, "LIVE_TRADING_ENABLED", False)
    monkeypatch.setattr(demo_snapshot.config, "TRADING_MODE", "FUTURES")
    now = datetime.now(timezone.utc)
    before = lambda seconds: (now - timedelta(seconds=seconds)).isoformat()
    risk = {"demo_attested": True, "live_trading_enabled": False,
            "live_money_permanently_blocked": True, "trading_mode": "DEMO",
            "currency_basis": "USDT", "venues": ["binance_futures"], "demo_venues": ["binance_futures"],
            "observed_at": before(10), "balance": 100.0, "open_positions_count": 1,
            "evidence_source": "binance_demo_authenticated_account"}
    hb = {"status": "RUNNING", "timestamp": before(5), "total_balance": 200.0,
          "open_positions": 2, "venues": ["binance_futures"], "demo_risk_observation": risk}
    state = {"hb": hb, "age": 5, "card": {"fresh": True, "generated_at": before(15),
        "card": {"entrants": [{"open_positions": [{"venue": "binance_futures", "symbol": "DEMO"}]}]}}}
    calls = []
    def read_heartbeat(max_age_seconds):
        calls.append(max_age_seconds)
        return state["hb"], state["age"]
    monkeypatch.setattr(demo_snapshot.daemon_book, "read_daemon_heartbeat", read_heartbeat)
    monkeypatch.setattr(demo_snapshot.daemon_book, "read_forward_scorecard", lambda: state["card"])
    monkeypatch.setattr(demo_snapshot, "_ledger", lambda _: {"status": "UNAVAILABLE"})
    return app.test_client(), state, before, calls


def test_demo_snapshot_requires_friday_scope_and_fixed_get(snapshot_client):
    client, _, _, calls = snapshot_client
    assert client.get(PATH).status_code == 401
    assert not calls
    assert client.post(PATH, headers={"X-API-Key": "fixture"}).status_code == 405
    assert not calls
    response = client.get(PATH, headers={"X-API-Key": "fixture"})
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert calls == [60]
    data = response.get_json()["data"]
    assert data["schema"] == "stratex.demo_snapshot.v1"
    assert data["balance"] == 100.0  # Never the legacy mixed aggregate.
    assert data["currency_basis"] == "USDT"
    assert data["demo_attested"] is True
    assert data["open_positions_count"] == 1
    assert data["legacy_headline_count"] == 2
    assert data["scorecard"]["status"] == "MATCHED"
    assert data["ledger"]["status"] == "UNAVAILABLE"
    assert data["source"] == "daemon_heartbeat"
    assert data["evidence_source"] == "binance_demo_authenticated_account"
    assert data["evidence_scope"] == "single_venue_usdt_wallet_and_open_position_count"
    assert data["venues"] == data["demo_venues"] == ["binance_futures"]
    assert data["account_identity_verified"] is False
    assert data["reconciliation"] == {
        "status": "UNVERIFIED", "scorecard_count_status": "MATCHED",
        "scorecard_comparison_scope": "POSITION_COUNT_ONLY",
        "legacy_headline_count_status": "COUNT_MISMATCH",
        "legacy_same_observation_verified": False, "ledger_status": "UNAVAILABLE",
        "position_identity_verified": False, "wallet_ledger_reconciled": False,
    }


@pytest.mark.parametrize("case,reason", [
    ("legacy", "DEMO_RISK_OBSERVATION_UNAVAILABLE"),
    ("currency", "CURRENCY_BASIS_UNVERIFIED"),
    ("venue", "DEMO_VENUE_SCOPE_UNVERIFIED"),
    ("unsupported_exact_scope", "DEMO_VENUE_SCOPE_UNVERIFIED"),
    ("source_missing", "ACCOUNT_EVIDENCE_SOURCE_UNVERIFIED"),
    ("source_unknown", "ACCOUNT_EVIDENCE_SOURCE_UNVERIFIED"),
    ("source_bool", "ACCOUNT_EVIDENCE_SOURCE_UNVERIFIED"),
    ("mode", "DEMO_MODE_UNVERIFIED"),
    ("stale", "RISK_OBSERVATION_STALE"),
    ("future", "RISK_OBSERVATION_STALE"),
    ("naive", "RISK_TIMESTAMPS_UNVERIFIED"),
    ("balance", "RISK_VALUES_UNVERIFIED"),
    ("count", "RISK_VALUES_UNVERIFIED"),
    ("heartbeat", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("heartbeat_status", "DAEMON_HEARTBEAT_UNAVAILABLE"),
])
def test_demo_snapshot_fails_closed(snapshot_client, case, reason):
    client, state, before, _ = snapshot_client
    hb = state["hb"]
    risk = hb["demo_risk_observation"]
    if case == "legacy":
        del hb["demo_risk_observation"]
    elif case == "currency":
        risk["currency_basis"] = "USD"
    elif case == "venue":
        hb["venues"].append("unattested")
    elif case == "unsupported_exact_scope":
        risk["venues"] = risk["demo_venues"] = hb["venues"] = ["other"]
    elif case == "source_missing":
        del risk["evidence_source"]
    elif case == "source_unknown":
        risk["evidence_source"] = "legacy_aggregate"
    elif case == "source_bool":
        risk["evidence_source"] = True
    elif case == "mode":
        risk["demo_attested"] = False
    elif case == "stale":
        risk["observed_at"] = before(90)
    elif case == "future":
        hb["timestamp"] = before(-10)
    elif case == "naive":
        risk["observed_at"] = "2026-12-23T00:00:00"
    elif case == "balance":
        risk["balance"] = True
    elif case == "count":
        risk["open_positions_count"] = -1
    elif case == "heartbeat":
        state["age"] = -1
    elif case == "heartbeat_status":
        hb["status"] = "ERROR"
    response = client.get(PATH, headers={"X-API-Key": "fixture"})
    assert response.status_code == 503
    assert response.get_json() == {"status": "UNAVAILABLE", "reason": reason, "data": None}
    assert response.headers["Cache-Control"] == "no-store"


def test_demo_snapshot_scorecard_and_ledger_stay_separate(snapshot_client):
    client, state, before, _ = snapshot_client
    state["card"]["card"]["entrants"][0]["open_positions"] = []
    response = client.get(PATH, headers={"X-API-Key": "fixture"})
    data = response.get_json()["data"]
    assert data["scorecard"]["status"] == "COUNT_MISMATCH"
    assert data["reconciliation"]["scorecard_count_status"] == "COUNT_MISMATCH"
    assert data["reconciliation"]["status"] == "UNVERIFIED"
    assert data["scorecard"]["position_rows_count"] == 0
    assert data["open_positions_count"] == 1
    state["card"]["generated_at"] = before(-20)
    data = client.get(PATH, headers={"X-API-Key": "fixture"}).get_json()["data"]
    assert data["scorecard"]["status"] == "STALE"
    assert data["reconciliation"]["scorecard_count_status"] == "STALE"



def _actual_fill_fields(**overrides):
    row = {"strategy":"fixture-strategy", "engine":"fixture", "venue":"binance_futures",
           "symbol":"DEMOUSDT", "side":"SHORT", "qty":0.5, "entry_price":100.0,
           "exit_price":90.0, "gross_pnl":5.0, "fees":0.5, "net_pnl":4.5,
           "exit_reason":"FIXTURE_CLOSE", "entry_time":1000.0, "exit_time":2000.0,
           "order_id":"fixture-order", "entry_order_id":"fixture-entry"}
    row.update(overrides)
    return row


def test_demo_snapshot_ledger_count_requires_strict_recorded_timestamp(tmp_path, monkeypatch):
    import json
    from measurement import fill_ledger
    path = tmp_path / "fixture_fills.jsonl"
    monkeypatch.setattr(fill_ledger, "fill_ledger_path", lambda: path)
    row = fill_ledger.append_fill(_actual_fill_fields())
    assert row is not None
    now = datetime.now(timezone.utc)
    recorded = row["recorded_at"]
    assert demo_snapshot._ledger(now) == {"status": "AVAILABLE", "fill_count": 1, "as_of": recorded}
    for bad in ({**row, "recorded_at": "malformed"},
                {**row, "recorded_at": (now + timedelta(seconds=1)).isoformat()},
                {**row, "record_type": "OTHER"},
                {"record_type":"FILL","recorded_at":recorded},
                {**row, "exit_time":now.timestamp()+1}):
        path.write_text(json.dumps(bad) + "\n", encoding="utf-8")
        original=path.read_bytes()
        assert demo_snapshot._ledger(now) == {"status": "UNAVAILABLE"}
        assert path.read_bytes()==original
    path.write_text("{broken\n", encoding="utf-8")
    assert demo_snapshot._ledger(now) == {"status": "UNAVAILABLE"}


@pytest.mark.parametrize("case", ["identical_replayed", "same_order_different_time", "missing_ids_replayed",
                                  "distinct_symbol", "distinct_venue", "distinct_exit_order", "distinct_no_id",
                                  "zero_qty", "bool_price", "negative_fee", "null_side", "time_order"])
def test_demo_snapshot_does_not_count_malformed_or_replayed_closed_records(tmp_path, monkeypatch, case):
    import json
    from measurement import fill_ledger
    path=tmp_path/"fixture_fills.jsonl"
    monkeypatch.setattr(fill_ledger,"fill_ledger_path",lambda:path)
    first=fill_ledger.append_fill(_actual_fill_fields(order_id="" if case in {"missing_ids_replayed","distinct_no_id"} else "fixture-order"))
    assert first is not None
    second=dict(first)
    second["recorded_at"]=(datetime.now(timezone.utc)-timedelta(microseconds=1)).isoformat()
    if case=="same_order_different_time": second["exit_time"]+=1
    if case=="distinct_symbol": second["symbol"]="OTHERUSDT"
    if case=="distinct_venue": second["venue"]="fixture-paper"
    if case=="distinct_exit_order": second["order_id"]="new-exit"
    if case=="distinct_no_id": second["exit_time"]+=1
    if case=="zero_qty": second["qty"]=0
    if case=="bool_price": second["exit_price"]=True
    if case=="negative_fee": second["fees"]=-1
    if case=="null_side": second["side"]=None
    if case=="time_order": second["exit_time"]=500
    with path.open("a",encoding="utf-8") as h:
        h.write(json.dumps(second)+"\n")
    original=path.read_bytes()
    now=datetime.now(timezone.utc)
    result=demo_snapshot._ledger(now)
    if case in {"distinct_symbol","distinct_venue","distinct_exit_order","distinct_no_id"}:
        assert result["status"]=="AVAILABLE" and result["fill_count"]==2
    else:
        assert result=={"status":"UNAVAILABLE"}
    assert path.read_bytes()==original


def test_actual_replayed_ledger_remains_independent_of_valid_demo_wallet(snapshot_client,tmp_path,monkeypatch):
    import json
    from measurement import fill_ledger
    client,state,_,_=snapshot_client
    path=tmp_path/"fixture_fills.jsonl"
    monkeypatch.setattr(fill_ledger,"fill_ledger_path",lambda:path)
    row=fill_ledger.append_fill(_actual_fill_fields())
    assert row is not None
    with path.open("a",encoding="utf-8") as h: h.write(json.dumps(row)+"\n")
    monkeypatch.setattr(demo_snapshot,"_ledger",_strict_ledger_reader)
    response=client.get(PATH,headers={"X-API-Key":"fixture"})
    assert response.status_code==200
    data=response.get_json()["data"]
    assert data["balance"]==100.0 and data["open_positions_count"]==1
    assert data["ledger"]=={"status":"UNAVAILABLE"}
    assert data["reconciliation"]["ledger_status"]=="UNAVAILABLE"
    assert data["reconciliation"]["wallet_ledger_reconciled"] is False


@pytest.mark.parametrize("rows, expected", [
    ([{"venue": "binance_futures", "symbol": "DEMO"}], "MATCHED"),
    ([{"venue": "other", "symbol": "DEMO"}], "UNAVAILABLE"),
    ([{"venue": "binance_futures", "symbol": "DEMO"}, {"venue": "other", "symbol": "OTHER"}], "UNAVAILABLE"),
    ([{ "venue": "binance_futures ", "symbol": "DEMO"}], "UNAVAILABLE"),
    ([{"venue": "binance_futures", "symbol": "DEMO"}, {"venue": "binance_futures", "symbol": "OTHER"}], "COUNT_MISMATCH"),
])
def test_demo_snapshot_scorecard_must_share_attested_venue_scope(snapshot_client, rows, expected):
    client, state, _, _ = snapshot_client
    state["card"]["card"]["entrants"][0]["open_positions"] = rows
    response = client.get(PATH, headers={"X-API-Key": "fixture"})
    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["scorecard"]["status"] == expected
    assert data["open_positions_count"] == 1


def test_integrated_supervision_keeps_raw_headline_separate(snapshot_client):
    """The two read surfaces cannot turn mixed raw totals into demo money."""
    client, state, _, _ = snapshot_client
    hb = state["hb"]
    hb["measurement_alerts"] = []
    hb["total_equity"] = 205.0
    hb["unrealized_pnl"] = 5.0
    hb["realized_pnl"] = -3.0
    risk = hb["demo_risk_observation"]
    risk.update(equity=102.0, unrealized_pnl=2.0, realized_pnl=-1.0)
    raw = friday_supervision._portfolio_status_evidence(hb, datetime.now(timezone.utc))
    assert raw["status"] == "ATTESTED_METRICS_UNVERIFIED"
    assert raw["metrics"] is None
    assert raw["demo_attested"] is False and raw["currency_basis"] is None
    assert raw["wallet_scope_evidence"]["demo_attested"] is True
    assert "balance" not in raw["wallet_scope_evidence"]
    assert raw["raw_observation"]["total_balance"] == 200.0
    result = client.get(PATH, headers={"X-API-Key": "fixture"})
    assert result.status_code == 200
    assert result.get_json()["data"]["balance"] == 100.0
    assert result.get_json()["data"]["open_positions_count"] == 1

    # An unattested currency cannot be repaired by valid numeric values.
    risk["currency_basis"] = "USD"
    raw = friday_supervision._portfolio_status_evidence(hb, datetime.now(timezone.utc))
    assert raw["metrics"] is None
    assert raw["wallet_scope_evidence"] is None
    assert client.get(PATH, headers={"X-API-Key": "fixture"}).status_code == 503

def test_matching_counts_and_available_ledger_do_not_attest_identity_or_reconciliation(snapshot_client, monkeypatch):
    client, state, before, _ = snapshot_client
    state["hb"]["open_positions"] = 1
    monkeypatch.setattr(demo_snapshot, "_ledger", lambda _: {
        "status": "AVAILABLE", "fill_count": 1, "as_of": before(20),
    })
    data = client.get(PATH, headers={"X-API-Key": "fixture"}).get_json()["data"]
    assert data["scorecard"]["status"] == "MATCHED"
    assert data["ledger"]["status"] == "AVAILABLE"
    comparison = data["reconciliation"]
    assert comparison["legacy_headline_count_status"] == "MATCHED"
    assert comparison["scorecard_count_status"] == "MATCHED"
    assert comparison["ledger_status"] == "AVAILABLE"
    assert comparison["status"] == "UNVERIFIED"
    assert comparison["legacy_same_observation_verified"] is False
    assert comparison["position_identity_verified"] is False
    assert comparison["wallet_ledger_reconciled"] is False
    assert data["account_identity_verified"] is False
    state["hb"]["open_positions"] = None
    data = client.get(PATH, headers={"X-API-Key": "fixture"}).get_json()["data"]
    assert data["legacy_headline_count"] is None
    assert data["reconciliation"]["legacy_headline_count_status"] == "UNAVAILABLE"


def test_snapshot_expires_while_local_diagnostics_are_read(snapshot_client, monkeypatch):
    client,state,_,calls=snapshot_client
    initial=datetime.fromisoformat(state["hb"]["demo_risk_observation"]["observed_at"])+timedelta(seconds=10)
    clock=[initial]
    class FixtureClock(datetime):
        @classmethod
        def now(cls,tz=None):
            return clock[0] if tz is not None else clock[0].replace(tzinfo=None)
    monkeypatch.setattr(demo_snapshot,"datetime",FixtureClock)
    def slow_local_ledger(_):
        clock[0]+=timedelta(seconds=55)  # observation now 65s old; publication now 60s old
        return {"status":"UNAVAILABLE"}
    monkeypatch.setattr(demo_snapshot,"_ledger",slow_local_ledger)
    response=client.get(PATH,headers={"X-API-Key":"fixture"})
    assert response.status_code==503
    assert response.get_json()=={"status":"UNAVAILABLE","reason":"RISK_OBSERVATION_STALE","data":None}
    assert response.headers["Cache-Control"]=="no-store"
    assert calls==[60]  # no retry/new heartbeat/venue read
