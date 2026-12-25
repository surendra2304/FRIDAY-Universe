"""
TASK-IG2-COR-01 — Per-agent budgets with enforcement (Paperclip pattern).

Each of the 10 agents gets a daily LLM-token + task-count budget tracked
in one Cortex ledger; breaching auto-pauses the agent's non-critical
work for the rest of the UTC day while critical work stays visible via
critical_override.
"""

from datetime import datetime, timedelta, timezone

import pytest

from cortex_api.agent_budgets import (
    FLEET_AGENTS,
    AgentBudget,
    BudgetLedger,
    InMemoryBudgetStore,
    default_budgets,
)


class FakeClock:
    def __init__(self) -> None:
        self.now = datetime(2026, 11, 16, 10, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        return self.now

    def advance_days(self, days: int) -> None:
        self.now += timedelta(days=days)


def small_ledger(clock=None):
    budgets = {
        agent: AgentBudget(agent, daily_token_budget=1_000, daily_task_budget=3)
        for agent in FLEET_AGENTS
    }
    return BudgetLedger(
        budgets=budgets, store=InMemoryBudgetStore(),
        now_fn=clock or FakeClock(),
    )


def test_default_budgets_cover_all_ten_agents():
    budgets = default_budgets()
    assert set(budgets) == set(FLEET_AGENTS)
    assert all(
        b.daily_token_budget > 0 and b.daily_task_budget > 0
        for b in budgets.values()
    )


def test_usage_within_budget_is_allowed_and_tracked():
    ledger = small_ledger()
    decision = ledger.record_usage("Stratex", tokens=400, tasks=1)
    assert decision.allowed and decision.reason == "ok"
    assert decision.tokens_used == 400 and decision.tokens_remaining == 600
    assert decision.tasks_used == 1 and decision.tasks_remaining == 2


def test_token_breach_pauses_and_denies_noncritical():
    ledger = small_ledger()
    ledger.record_usage("VyralX", tokens=900, tasks=1)
    decision = ledger.record_usage("VyralX", tokens=200, tasks=1)
    assert not decision.allowed
    assert decision.reason == "token_budget_exceeded"
    assert decision.paused is True
    # Denied usage is not recorded.
    assert decision.tokens_used == 900
    # And the agent stays paused for further non-critical work.
    follow_up = ledger.record_usage("VyralX", tokens=1, tasks=1)
    assert not follow_up.allowed and follow_up.reason == "paused"
    check = ledger.check("VyralX")
    assert not check.allowed and check.reason == "paused"


def test_task_breach_also_pauses():
    ledger = small_ledger()
    for _ in range(3):
        assert ledger.record_usage("Memora", tokens=10, tasks=1).allowed
    decision = ledger.record_usage("Memora", tokens=10, tasks=1)
    assert not decision.allowed
    assert decision.reason == "task_budget_exceeded"


def test_breach_alert_fires_once_per_agent_per_day():
    ledger = small_ledger()
    ledger.record_usage("Forge", tokens=2_000, tasks=1)
    ledger.record_usage("Forge", tokens=2_000, tasks=1)
    alerts = [a for a in ledger.alerts() if a["agent"] == "Forge"]
    assert len(alerts) == 1
    assert "auto-paused" in alerts[0]["message"]


def test_critical_work_overrides_pause_but_stays_visible():
    ledger = small_ledger()
    ledger.record_usage("FRIDAY", tokens=2_000, tasks=1)  # breach + pause
    decision = ledger.record_usage(
        "FRIDAY", tokens=100, tasks=1, critical=True
    )
    assert decision.allowed and decision.critical_override is True
    assert decision.paused is True
    assert decision.tokens_used == 100  # breach request itself not recorded,
    # only the critical override is


def test_budgets_are_per_agent():
    ledger = small_ledger()
    ledger.record_usage("IntelX", tokens=2_000, tasks=1)  # IntelX paused
    decision = ledger.record_usage("Futuris", tokens=500, tasks=1)
    assert decision.allowed and not decision.paused


def test_day_rollover_resets_usage_and_pause():
    clock = FakeClock()
    ledger = small_ledger(clock)
    ledger.record_usage("Cortex", tokens=2_000, tasks=1)
    assert ledger.check("Cortex").allowed is False
    clock.advance_days(1)
    decision = ledger.record_usage("Cortex", tokens=10, tasks=1)
    assert decision.allowed and decision.tokens_used == 10
    assert decision.paused is False


def test_unknown_agent_is_rejected():
    ledger = small_ledger()
    with pytest.raises(ValueError):
        ledger.record_usage("NotAnAgent", tokens=1, tasks=1)
    with pytest.raises(ValueError):
        ledger.usage_snapshot("NotAnAgent")


def test_negative_usage_is_rejected():
    ledger = small_ledger()
    with pytest.raises(ValueError):
        ledger.record_usage("Sentinel", tokens=-5, tasks=1)


def test_operator_reset_unpauses():
    ledger = small_ledger()
    ledger.record_usage("Inference", tokens=2_000, tasks=1)
    assert ledger.check("Inference").allowed is False
    ledger.reset_agent("Inference")
    assert ledger.check("Inference").allowed is True


def test_state_survives_ledger_recreation_via_store():
    store = InMemoryBudgetStore()
    budgets = {
        agent: AgentBudget(agent, 1_000, 3) for agent in FLEET_AGENTS
    }
    clock = FakeClock()
    BudgetLedger(budgets, store, clock).record_usage(
        "Stratex", tokens=700, tasks=2
    )
    snapshot = BudgetLedger(budgets, store, clock).usage_snapshot("Stratex")
    assert snapshot["tokens_used"] == 700 and snapshot["tasks_used"] == 2


def test_router_serves_budget_endpoints():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from cortex_api import agent_budgets

    if agent_budgets.router is None:
        pytest.skip("FastAPI unavailable")
    app = FastAPI()
    app.include_router(agent_budgets.router)
    client = TestClient(app)
    listing = client.get("/api/v1/cortex/budgets")
    assert listing.status_code == 200
    assert set(listing.json()["budgets"]) == set(FLEET_AGENTS)
    one = client.get("/api/v1/cortex/budgets/Stratex")
    assert one.status_code == 200 and one.json()["agent"] == "Stratex"
    missing = client.get("/api/v1/cortex/budgets/Nope")
    assert missing.status_code == 404


def test_router_post_usage_reports_tokens_and_enforces_token_budget(monkeypatch):
    """TASK-CTX-008: the token-reporting seam, proven through the HTTP surface.

    ``POST /api/v1/cortex/budgets/usage`` is the ledger's only token-reporting
    surface: no in-repo LLM caller produces tokens (Cortex's cognitive
    modules are deterministic heuristics), so the endpoint itself must be
    shown to charge tokens, enforce the token budget with 429, and fire
    the breach alert exactly once.
    """
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from cortex_api import agent_budgets

    if agent_budgets.router is None:
        pytest.skip("FastAPI unavailable")
    monkeypatch.setattr(agent_budgets, "ledger", small_ledger())
    app = FastAPI()
    app.include_router(agent_budgets.router)
    client = TestClient(app)

    ok = client.post(
        "/api/v1/cortex/budgets/usage",
        json={"agent": "Cortex", "tokens": 600, "tasks": 0},
    )
    assert ok.status_code == 200
    assert ok.json()["tokens_used"] == 600
    assert ok.json()["tokens_remaining"] == 400

    breach = client.post(
        "/api/v1/cortex/budgets/usage",
        json={"agent": "Cortex", "tokens": 500, "tasks": 0},
    )
    assert breach.status_code == 429

    snapshot = client.get("/api/v1/cortex/budgets/Cortex")
    assert snapshot.status_code == 200
    assert snapshot.json()["tokens_used"] == 600
    assert snapshot.json()["paused"] is True
    assert snapshot.json()["token_budget"] == 1_000

    assert [a["agent"] for a in agent_budgets.ledger.alerts()] == ["Cortex"]


def test_budget_store_failure_receipt_never_discloses_driver_message(monkeypatch, caplog):
    """Run real store and HTTP status paths with a fully synthetic adapter."""
    import asyncio
    from unittest.mock import AsyncMock
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from cortex_api import agent_budgets as module

    raw = RuntimeError("fixture-driver-private " + "fixture%40encoded" + " fixture-query-secret")
    observed = {"usage": {}, "alerts": [], "alert_deliveries": []}
    def forbidden_factory():
        raise AssertionError("real session factory called")
    store = module.DatabaseBudgetStore(session_factory=forbidden_factory)
    monkeypatch.setattr(store, "_run", asyncio.run)
    monkeypatch.setattr(store, "_load_async", AsyncMock(side_effect=[observed, raw, observed]))
    monkeypatch.setattr(store, "_save_async", AsyncMock(side_effect=[raw, None]))
    assert store.load() == observed and store.status()["durable"] is True
    assert store.load() == observed and store.status()["durable"] is False
    assert store.status()["load_errors"] == 1
    assert store.status()["last_error"] == "RuntimeError"

    # Use the actual budget route, but replace its ledger's store with this fake.
    ledger = small_ledger()
    ledger.store = store
    monkeypatch.setattr(module, "ledger", ledger)
    app = FastAPI()
    app.include_router(module.router)
    with TestClient(app) as client:
        response = client.get("/api/v1/cortex/budgets")
        assert response.status_code == 200
        receipt = response.json()["store"]
        assert receipt["durable"] is False and receipt["last_error"] == "RuntimeError"
        for private in ("fixture-driver-private", "fixture%40encoded", "fixture-query-secret"):
            assert private not in response.text and private not in caplog.text
    assert store.load() == observed and store.status()["durable"] is True
    assert store.status()["last_error"] is None
    store.save(observed)
    assert store.status()["durable"] is False and store.status()["save_errors"] == 1
    assert store.status()["last_error"] == "RuntimeError"
    store.save(observed)
    assert store.status()["durable"] is True and store.status()["last_error"] is None
    assert store.status()["load_errors"] == store.status()["save_errors"] == 1
    assert "fixture-driver-private" not in caplog.text


def test_budget_failed_alert_receipts_and_legacy_history_redact_exception_messages(monkeypatch, caplog):
    from unittest.mock import Mock
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from cortex_api import agent_budgets as module
    import httpx

    raw = RuntimeError("fixture-alert-secret partial%2Fencoded")
    # Synthetic HTTP adapter only: no external request is performed.
    transport = Mock(side_effect=raw)
    monkeypatch.setattr(httpx, "post", transport)
    sink = module.WebhookBreachAlertSink("https://fixture.example/notification")
    direct = sink({"agent":"Forge","date":"2026-12-24","reason":"fixture"})
    transport.assert_called_once()
    assert direct["delivered"] is False and direct["detail"] == "RuntimeError"

    old_store = InMemoryBudgetStore()
    old_store.save({"alert_deliveries": [
        {"agent":"Forge", "delivered":False, "detail":"RuntimeError: fixture-alert-secret"},
        {"agent":"Cortex", "delivered":False, "detail":"alert sink raised RuntimeError: partial%2Fencoded"},
        {"agent":"Sentinel", "delivered":True, "detail":"delivered"},
    ]})
    ledger = BudgetLedger(
        {a: AgentBudget(a, 1000, 3) for a in FLEET_AGENTS},
        store=old_store, now_fn=FakeClock(), alert_sink=Mock(side_effect=raw),
    )
    # Restoration hides known legacy receipt exception messages; successful
    # historical delivery evidence remains unchanged.
    assert [item["detail"] for item in ledger.alert_deliveries()] == [
        "RuntimeError", "alert sink raised RuntimeError", "delivered"
    ]
    decision = ledger.record_usage("Memora", tokens=2000, tasks=1)
    assert not decision.allowed and decision.paused
    persisted = old_store.load()["alert_deliveries"]
    assert persisted[-1]["detail"] == "alert sink raised RuntimeError"
    assert persisted[-1]["delivered"] is False
    assert persisted[2]["delivered"] is True
    monkeypatch.setattr(module, "ledger", ledger)
    app = FastAPI()
    app.include_router(module.router)
    response = TestClient(app).get("/api/v1/cortex/budgets")
    assert response.status_code == 200
    assert response.json()["alert_deliveries"][-1]["delivered"] is False
    for private in ("fixture-alert-secret", "partial%2Fencoded"):
        assert private not in response.text and private not in repr(persisted) and private not in caplog.text
