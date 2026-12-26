"""Regression tests for evidence-aware supervision status (no venue/network)."""
from datetime import datetime, timedelta, timezone
import pytest
from flask import Flask
from api import friday_supervision as supervision


@pytest.fixture
def observation(monkeypatch):
    monkeypatch.setattr(supervision.config, "LIVE_TRADING_ENABLED", False)
    monkeypatch.setattr(supervision.config, "TRADING_MODE", "FUTURES")
    now = datetime.now(timezone.utc)
    before = lambda seconds: (now - timedelta(seconds=seconds)).isoformat()
    heartbeat = dict(status="RUNNING", timestamp=before(5), total_balance=10095.57710734,
                     total_equity=4742.23091288, unrealized_pnl=33.38423254,
                     realized_pnl=-185.08069611, open_positions=17, venues=["binance_futures"],
                     measurement_alerts=[])
    risk = dict(demo_attested=True, live_trading_enabled=False,
                live_money_permanently_blocked=True, trading_mode="DEMO", currency_basis="USDT",
                venues=["binance_futures"], demo_venues=["binance_futures"], observed_at=before(10),
                balance=heartbeat["total_balance"], open_positions_count=17,
                evidence_source="binance_demo_authenticated_account")
    return now, before, heartbeat, risk


def test_raw_aggregate_is_not_attested_money(observation):
    now, _, heartbeat, _ = observation
    result = supervision._portfolio_status_evidence(heartbeat, now)
    assert result["status"] == "FRESH_PUBLICATION_SCOPE_UNVERIFIED"
    assert result["observed_at"] is None
    assert result["published_at"] == heartbeat["timestamp"]
    assert result["observation_status"] == "UNVERIFIED"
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
    assert result["observed_at"] is None
    assert result["published_at"] == before(age)
    assert result["raw_observation"] is None


@pytest.mark.parametrize("patch", [
    {"currency_basis": "USD"}, {"trading_mode": "LIVE"}, {"demo_attested": False},
    {"venues": ["other"]}, {"evidence_source": None}, {"open_positions_count": True},
    {"balance": float("inf")}, {"observed_at": "2026-12-23T00:00:00"},
    {"observed_at": "2000-01-01T00:00:00+00:00"}, {"observed_at": "2999-01-01T00:00:00+00:00"},
])
def test_demo_attestation_invalid(observation, patch):
    now, _, heartbeat, risk = observation
    result = supervision._portfolio_status_evidence(
        dict(heartbeat, demo_risk_observation=dict(risk, **patch)), now)
    assert result["metrics"] is None
    assert result["wallet_scope_evidence"] is None


def test_producer_scope_cannot_attest_aggregate_even_with_matching_extra_fields(observation):
    now, _, heartbeat, risk = observation
    # The producer cannot attest these fields; malicious or legacy additions
    # must not be upgraded to verified equity/P&L merely by matching.
    heartbeat["demo_risk_observation"] = dict(
        risk, equity=heartbeat["total_equity"],
        unrealized_pnl=heartbeat["unrealized_pnl"], realized_pnl=heartbeat["realized_pnl"],
    )
    result = supervision._portfolio_status_evidence(heartbeat, now)
    assert result["status"] == "ATTESTED_METRICS_UNVERIFIED"
    assert result["observed_at"] == risk["observed_at"]
    assert result["published_at"] == heartbeat["timestamp"]
    assert result["observation_status"] == "ATTESTED_WALLET_SCOPE_ONLY"
    assert result["metrics"] is None
    assert result["demo_attested"] is False
    assert result["currency_basis"] is None
    wallet = result["wallet_scope_evidence"]
    assert wallet["demo_attested"] is True
    assert wallet["currency_basis"] == "USDT"
    assert wallet["scope"] == "single_venue_usdt_wallet_and_open_position_count"
    assert not any(key in wallet for key in ("balance", "equity", "unrealized_pnl", "open_positions_count"))
    assert wallet["account_identity_verified"] is False
    assert wallet["wallet_ledger_reconciled"] is False


def test_generic_status_rejects_fabricated_matching_venue_scope(observation):
    now, _, heartbeat, risk = observation
    heartbeat["venues"] = ["fixture"]
    heartbeat["demo_risk_observation"] = dict(risk, venues=["fixture"], demo_venues=["fixture"])
    result = supervision._portfolio_status_evidence(heartbeat, now)
    assert result["status"] == "FRESH_PUBLICATION_SCOPE_UNVERIFIED"
    assert result["wallet_scope_evidence"] is None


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
    assert data["portfolio"]["equity"] is None
    assert data["portfolio"]["drawdown_pct"] is None
    assert data["portfolio"]["reconciliation_status"] == ("DISCREPANCY" if scenario == "discrepancy" else "UNKNOWN")
    assert data["portfolio_evidence"]["raw_observation"]["total_equity"] == heartbeat["total_equity"]
    assert data["portfolio_evidence"]["raw_observation"]["total_equity"] != heartbeat["total_balance"] + heartbeat["unrealized_pnl"]
    assert "venue" not in data["market_conditions"]
    assert data["ledger_scorecard"] is None
    assert data["historical_ledger_diagnostic"]["totals"]["net_pnl"] == -185.0
    assert data["ledger_evidence_status"] == "UNVERIFIED_SCOPE_OR_RECONCILIATION"
    assert data["balance"] is None and data["unrealized_pnl"] is None
    assert data["portfolio_evidence"]["currency_basis"] is None
    assert data["positions"] == []
    assert data["telemetry_freshness"]["published_at"] == heartbeat["timestamp"]
    if scenario == "legacy":
        assert data["portfolio_evidence"]["wallet_scope_evidence"] is None
        assert data["telemetry_freshness"]["observed_at"] is None
        assert data["telemetry_freshness"]["observation_status"] == "UNVERIFIED"
        supervision._STATUS_SUMMARY_CACHE["portfolio_evidence"]["published_at"] = before(70)
    else:
        assert data["portfolio_evidence"]["wallet_scope_evidence"]["currency_basis"] == "USDT"
        assert data["telemetry_freshness"]["observed_at"] == risk["observed_at"]
        assert data["telemetry_freshness"]["observation_status"] == "ATTESTED_WALLET_SCOPE_ONLY"
        # New heartbeat/cache publication cannot prolong an old actual observation.
        supervision._STATUS_SUMMARY_CACHE["portfolio_evidence"]["observed_at"] = before(70)
        supervision._STATUS_SUMMARY_CACHE["portfolio_evidence"]["wallet_scope_evidence"]["observed_at"] = before(70)
    aged = client.get("/v1/friday/supervision/status").get_json()["data"]
    assert aged["portfolio"]["equity"] is None
    assert aged["portfolio_evidence"]["raw_observation"] is None
    assert aged["portfolio_evidence"]["wallet_scope_evidence"] is None
    assert aged["balance"] is None


def test_stale_publication_cannot_be_refreshed_by_unverified_observation_alias(observation):
    now,before,heartbeat,_=observation
    evidence=supervision._portfolio_status_evidence(heartbeat,now)
    evidence["published_at"]=before(70)
    evidence["observed_at"]=before(1)  # forged/relabelled cache time is not venue evidence
    summary={"portfolio_evidence":evidence,"portfolio":{"equity":100.0},"market_conditions":{}}
    refreshed=supervision._refresh_portfolio_freshness(summary)
    assert refreshed["portfolio_evidence"]["status"]=="STALE"
    assert refreshed["portfolio_evidence"]["observed_at"] is None
    assert refreshed["portfolio_evidence"]["raw_observation"] is None
    assert refreshed["portfolio"]["equity"] is None
    assert summary["portfolio"]["equity"]==100.0  # no mutation of cached object


def test_unversioned_cache_with_only_old_alias_fails_closed(observation):
    now,before,heartbeat,_=observation
    evidence=supervision._portfolio_status_evidence(heartbeat,now)
    evidence.pop("published_at")
    evidence["observed_at"]=before(1)
    refreshed=supervision._refresh_portfolio_freshness({"portfolio_evidence":evidence,"portfolio":{}})
    assert refreshed["portfolio_evidence"]["status"]=="UNAVAILABLE"
    assert refreshed["portfolio_evidence"]["observed_at"] is None
    assert refreshed["portfolio_evidence"]["raw_observation"] is None


def test_attested_scope_mismatch_cannot_prolong_cached_read(observation):
    now,before,heartbeat,risk=observation
    evidence=supervision._portfolio_status_evidence(dict(heartbeat,demo_risk_observation=risk),now)
    evidence["wallet_scope_evidence"]["published_at"]=before(2)
    refreshed=supervision._refresh_portfolio_freshness({"portfolio_evidence":evidence,"portfolio":{}})
    assert refreshed["portfolio_evidence"]["status"]=="UNAVAILABLE"
    assert refreshed["portfolio_evidence"]["wallet_scope_evidence"] is None
    assert refreshed["portfolio_evidence"]["raw_observation"] is None
