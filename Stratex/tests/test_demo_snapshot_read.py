"""Offline contract tests for the owner-authorized Stratex demo result reader."""
from datetime import datetime, timedelta, timezone

import pytest
from flask import Flask

from api import demo_snapshot, friday_supervision
import security_hardening


PATH = "/v1/friday/supervision/demo-snapshot"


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
            "currency_basis": "USDT", "venues": ["fixture"], "demo_venues": ["fixture"],
            "observed_at": before(10), "balance": 100.0, "open_positions_count": 1}
    hb = {"status": "RUNNING", "timestamp": before(5), "total_balance": 200.0,
          "open_positions": 2, "venues": ["fixture"], "demo_risk_observation": risk}
    state = {"hb": hb, "age": 5, "card": {"fresh": True, "generated_at": before(15),
        "card": {"entrants": [{"open_positions": [{"venue": "fixture", "symbol": "DEMO"}]}]}}}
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


@pytest.mark.parametrize("case,reason", [
    ("legacy", "DEMO_RISK_OBSERVATION_UNAVAILABLE"),
    ("currency", "CURRENCY_BASIS_UNVERIFIED"),
    ("venue", "DEMO_VENUE_SCOPE_UNVERIFIED"),
    ("mode", "DEMO_MODE_UNVERIFIED"),
    ("stale", "RISK_OBSERVATION_STALE"),
    ("future", "RISK_OBSERVATION_STALE"),
    ("naive", "RISK_TIMESTAMPS_UNVERIFIED"),
    ("balance", "RISK_VALUES_UNVERIFIED"),
    ("count", "RISK_VALUES_UNVERIFIED"),
    ("heartbeat", "DAEMON_HEARTBEAT_UNAVAILABLE"),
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
    assert data["scorecard"]["position_rows_count"] == 0
    assert data["open_positions_count"] == 1
    state["card"]["generated_at"] = before(-20)
    data = client.get(PATH, headers={"X-API-Key": "fixture"}).get_json()["data"]
    assert data["scorecard"]["status"] == "STALE"



def test_demo_snapshot_ledger_count_requires_strict_recorded_timestamp(tmp_path, monkeypatch):
    import json
    from measurement import fill_ledger

    path = tmp_path / "fixture_fills.jsonl"
    monkeypatch.setattr(fill_ledger, "fill_ledger_path", lambda: path)
    now = datetime.now(timezone.utc)
    recorded = (now - timedelta(seconds=30)).isoformat()
    path.write_text(json.dumps({"record_type": "FILL", "recorded_at": recorded}) + "\n", encoding="utf-8")
    assert demo_snapshot._ledger(now) == {"status": "AVAILABLE", "fill_count": 1, "as_of": recorded}
    for row in ({"record_type": "FILL", "recorded_at": "malformed"},
                {"record_type": "FILL", "recorded_at": (now + timedelta(seconds=1)).isoformat()},
                {"record_type": "OTHER", "recorded_at": recorded}):
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        assert demo_snapshot._ledger(now) == {"status": "UNAVAILABLE"}
    path.write_text("{broken\n", encoding="utf-8")
    assert demo_snapshot._ledger(now) == {"status": "UNAVAILABLE"}


@pytest.mark.parametrize("rows, expected", [
    ([{"venue": "fixture", "symbol": "DEMO"}], "MATCHED"),
    ([{"venue": "other", "symbol": "DEMO"}], "UNAVAILABLE"),
    ([{"venue": "fixture", "symbol": "DEMO"}, {"venue": "other", "symbol": "OTHER"}], "UNAVAILABLE"),
    ([{"venue": "fixture ", "symbol": "DEMO"}], "UNAVAILABLE"),
    ([{"venue": "fixture", "symbol": "DEMO"}, {"venue": "fixture", "symbol": "OTHER"}], "COUNT_MISMATCH"),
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
    assert raw["raw_observation"]["total_balance"] == 200.0
    result = client.get(PATH, headers={"X-API-Key": "fixture"})
    assert result.status_code == 200
    assert result.get_json()["data"]["balance"] == 100.0
    assert result.get_json()["data"]["open_positions_count"] == 1

    # An unattested currency cannot be repaired by valid numeric values.
    risk["currency_basis"] = "USD"
    raw = friday_supervision._portfolio_status_evidence(hb, datetime.now(timezone.utc))
    assert raw["metrics"] is None
    assert client.get(PATH, headers={"X-API-Key": "fixture"}).status_code == 503
