"""Regression tests for evidence-aware supervision status (no venue/network)."""
from datetime import datetime, timedelta, timezone
import pytest
from flask import Flask
from api import friday_supervision as supervision


@pytest.fixture
def observation():
    now = datetime.now(timezone.utc)
    before = lambda seconds: (now - timedelta(seconds=seconds)).isoformat()
    heartbeat = dict(status="RUNNING", timestamp=before(5), total_balance=10095.57710734,
                     total_equity=4742.23091288, unrealized_pnl=33.38423254,
                     realized_pnl=-185.08069611, open_positions=17, venues=["fixture"],
                     measurement_alerts=[])
    risk = dict(demo_attested=True, live_trading_enabled=False,
                live_money_permanently_blocked=True, trading_mode="DEMO", currency_basis="USDT",
                venues=["fixture"], demo_venues=["fixture"], observed_at=before(10),
                balance=heartbeat["total_balance"], equity=heartbeat["total_equity"],
                unrealized_pnl=heartbeat["unrealized_pnl"], realized_pnl=heartbeat["realized_pnl"],
                open_positions_count=17)
    return now, before, heartbeat, risk


def test_raw_aggregate_is_not_attested_money(observation):
    now, _, heartbeat, _ = observation
    result = supervision._portfolio_status_evidence(heartbeat, now)
    assert result["status"] == "FRESH_PUBLICATION_SCOPE_UNVERIFIED"
    assert result["raw_observation"]["total_equity"] == 4742.23091288
    assert result["metrics"] is None
    assert result["currency_basis"] is None
    assert result["demo_attested"] is False
    assert result["reconciliation_status"] == "UNKNOWN"


@pytest.mark.parametrize("age,status", [(70, "STALE"), (-10, "INVALID_TIMESTAMP")])
def test_invalid_publication(observation, age, status):
    now, before, heartbeat, _ = observation
    result = supervision._portfolio_status_evidence(dict(heartbeat, timestamp=before(age)), now)
    assert result["status"] == status
    assert result["raw_observation"] is None


@pytest.mark.parametrize("patch", [
    {"currency_basis": "USD"}, {"trading_mode": "LIVE"}, {"demo_attested": False},
    {"venues": ["other"]}, {"equity": 9999}, {"open_positions_count": True},
    {"unrealized_pnl": float("inf")}, {"observed_at": "2026-12-23T00:00:00"},
    {"observed_at": "2000-01-01T00:00:00+00:00"}, {"observed_at": "2999-01-01T00:00:00+00:00"},
])
def test_demo_attestation_invalid(observation, patch):
    now, _, heartbeat, risk = observation
    result = supervision._portfolio_status_evidence(
        dict(heartbeat, demo_risk_observation=dict(risk, **patch)), now)
    assert result["metrics"] is None


@pytest.mark.parametrize("scenario", ["legacy", "attested", "discrepancy"])
def test_real_status_route_and_cache(monkeypatch, observation, scenario):
    now, before, heartbeat, risk = observation
    if scenario != "legacy":
        heartbeat["demo_risk_observation"] = risk
    if scenario == "discrepancy":
        heartbeat["measurement_alerts"] = ["fill_ledger_reconciliation_discrepancy",
                                            "fill_ledger_reconciliation_reset"]
    evidence = supervision._portfolio_status_evidence(heartbeat, now)
    monkeypatch.setattr(supervision, "_safe_engine", lambda: None)
    monkeypatch.setattr(supervision, "_ensure_market_analysis", lambda _: None)
    monkeypatch.setattr(supervision, "_is_panic_active", lambda: False)
    monkeypatch.setattr(supervision, "_ledger_scorecard_block", lambda: {"totals": {"net_pnl": -185.0}})
    monkeypatch.setattr(supervision, "_is_kill_switch_locked", lambda: False)
    monkeypatch.setattr(supervision, "_real_trading_data", lambda _: {
        "portfolio_evidence": evidence, "market_conditions": {"venue": "fictional",
        "trading_mode": "multi_venue_demo"}, "balance": 10095.57710734,
        "unrealized_pnl": 33.38423254, "position_count": 17})
    monkeypatch.setattr(supervision, "_STATUS_SUMMARY_CACHE", None)
    monkeypatch.setattr(supervision, "_STATUS_SUMMARY_TS", 0)
    app = Flask(__name__)
    app.register_blueprint(supervision.friday_supervision_bp)
    client = app.test_client()
    response = client.get("/v1/friday/supervision/status")
    assert response.status_code == 200
    data = response.get_json()["data"]
    expected = heartbeat["total_equity"] if scenario == "attested" else None
    assert data["portfolio"]["equity"] == expected
    assert data["portfolio"]["drawdown_pct"] is None
    assert data["portfolio"]["reconciliation_status"] == ("DISCREPANCY" if scenario == "discrepancy" else "UNKNOWN")
    assert data["portfolio_evidence"]["raw_observation"]["total_equity"] == heartbeat["total_equity"]
    assert data["portfolio_evidence"]["raw_observation"]["total_equity"] != heartbeat["total_balance"] + heartbeat["unrealized_pnl"]
    assert "venue" not in data["market_conditions"]
    assert data["ledger_scorecard"] is None
    assert data["historical_ledger_diagnostic"]["totals"]["net_pnl"] == -185.0
    assert data["ledger_evidence_status"] == "UNVERIFIED_SCOPE_OR_RECONCILIATION"
    if scenario == "attested":
        assert data["unrealized_pnl"] == heartbeat["unrealized_pnl"]
        assert data["portfolio_evidence"]["currency_basis"] == "USDT"
    else:
        assert data["balance"] is None
        assert data["unrealized_pnl"] is None
    # Cached summary is recently computed but the underlying observation expires.
    supervision._STATUS_SUMMARY_CACHE["portfolio_evidence"]["observed_at"] = before(70)
    aged = client.get("/v1/friday/supervision/status").get_json()["data"]
    assert aged["portfolio"]["equity"] is None
    assert aged["portfolio_evidence"]["raw_observation"] is None
    assert aged["balance"] is None
