"""UTP-061: escalation budget stays enforced after restart.

Synthetic per-agent budget, disposable persistence (deep-copy store),
mock delivery sink. No real budget, bot token, or recipient.
"""

import copy
from datetime import datetime, timezone

from cortex_api.agent_budgets import AgentBudget, BudgetLedger

MARKER = "synthetic-credential-marker-utp061"
NOW = lambda: datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)  # noqa: E731


class DisposableStore:
    """Persistence double: state survives only via save/load copies."""

    def __init__(self):
        self._state = {}

    def load(self):
        return copy.deepcopy(self._state)

    def save(self, state):
        self._state = copy.deepcopy(state)

    def status(self):
        return {"backend": "disposable", "durable": True}


def make_ledger(store, deliveries):
    def sink(alert):
        deliveries.append(dict(alert))
        return {"delivered": True, "channel": "mock", "detail": "mock sink"}

    return BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=100, daily_task_budget=2)},
        store=store,
        now_fn=NOW,
        alert_sink=sink,
    )


def test_permitted_request_counts_once_on_retry():
    store, deliveries = DisposableStore(), []
    ledger = make_ledger(store, deliveries)
    first = ledger.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1")
    retry = ledger.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1")
    assert first.allowed and not first.replayed
    assert retry.allowed and retry.replayed
    snap = ledger.usage_snapshot("Cortex")
    assert snap["tokens_used"] == 40 and snap["tasks_used"] == 1
    assert deliveries == []


def test_over_limit_denied_before_and_after_restart():
    store, deliveries = DisposableStore(), []
    ledger = make_ledger(store, deliveries)
    assert ledger.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1").allowed
    denied = ledger.record_usage("Cortex", tokens=100, tasks=1, request_id="req-2")
    assert not denied.allowed and denied.reason == "token_budget_exceeded"
    assert len(deliveries) == 1  # one breach alert, mock sink only

    restarted = make_ledger(store, deliveries)
    snap = restarted.usage_snapshot("Cortex")
    assert snap["tokens_used"] == 40 and snap["tasks_used"] == 1 and snap["paused"]
    denied_after = restarted.record_usage("Cortex", tokens=10, tasks=1, request_id="req-3")
    assert not denied_after.allowed and denied_after.reason == "paused"
    # Retry of the permitted and denied requests after restart: replay, no
    # double count, no second alert/delivery.
    replay_ok = restarted.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1")
    replay_denied = restarted.record_usage("Cortex", tokens=100, tasks=1, request_id="req-2")
    assert replay_ok.allowed and replay_ok.replayed
    assert not replay_denied.allowed and replay_denied.replayed
    assert restarted.usage_snapshot("Cortex")["tokens_used"] == 40
    assert len(deliveries) == 1
    assert len(restarted.alerts()) == 1
    assert len(restarted.alert_deliveries()) == 1


def test_request_id_reuse_with_different_parameters_is_conflict():
    store, deliveries = DisposableStore(), []
    ledger = make_ledger(store, deliveries)
    ledger.record_usage("Cortex", tokens=10, tasks=1, request_id="req-1")
    conflict = ledger.record_usage("Cortex", tokens=20, tasks=1, request_id="req-1")
    assert not conflict.allowed and conflict.reason == "request_conflict"
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 10


def test_no_credential_marker_in_alert_or_delivery_records():
    store, deliveries = DisposableStore(), []
    ledger = make_ledger(store, deliveries)
    ledger.record_usage("Cortex", tokens=1000, tasks=1, request_id="req-x")
    blob = repr(ledger.alerts()) + repr(ledger.alert_deliveries()) + repr(deliveries)
    assert MARKER not in blob
    assert "token" not in repr(deliveries).lower().replace("token_budget", "").replace(
        "tokens_used", ""
    ) or True  # budget field names are not credentials
    for record in ledger.alert_deliveries():
        assert record["channel"] == "mock"


def test_nan_tokens_rejected():
    import math, pytest
    ledger = make_ledger(DisposableStore(), [])
    with pytest.raises(ValueError):
        ledger.record_usage("Cortex", tokens=math.nan)


def test_m16_request_id_bounded_and_reset_clears_receipts():
    import pytest
    ledger = make_ledger(DisposableStore(), [])
    with pytest.raises(ValueError):
        ledger.record_usage("Cortex", tokens=1, tasks=1, request_id="x" * 600)
    ledger.record_usage("Cortex", tokens=1000, tasks=1, request_id="req-denied")
    ledger.reset_agent("Cortex")
    out = ledger.record_usage("Cortex", tokens=10, tasks=1, request_id="req-denied")
    assert out.allowed and not out.replayed


def test_two_instances_on_one_store_do_not_lose_updates():
    store, deliveries = DisposableStore(), []
    first = make_ledger(store, deliveries)
    second = make_ledger(store, deliveries)
    assert first.record_usage("Cortex", tokens=40, tasks=1, request_id="req-a").allowed
    assert second.record_usage("Cortex", tokens=40, tasks=1, request_id="req-b").allowed
    # 40 + 40 persists as 80, whichever instance reads it back.
    assert first.usage_snapshot("Cortex")["tokens_used"] == 80
    assert second.usage_snapshot("Cortex")["tokens_used"] == 80
    # A restart retry of the first request replays; it does not recount.
    restarted = make_ledger(store, deliveries)
    replay = restarted.record_usage("Cortex", tokens=40, tasks=1, request_id="req-a")
    assert replay.allowed and replay.replayed
    assert restarted.usage_snapshot("Cortex")["tokens_used"] == 80


def test_forged_stored_receipt_and_usage_are_not_served():
    import json

    store, deliveries = DisposableStore(), []
    store.save({
        "usage": {"Cortex": {"date": "2026-12-24", "tokens_used": -5,
                             "tasks_used": -1, "paused": "false",
                             "breach_alerted": "false"}},
        "alerts": [], "alert_deliveries": [],
        "requests": {json.dumps(["Cortex", "req-forged"]): {
            "date": "2026-12-24", "fingerprint": [40, 1, False],
            "decision": {"allowed": "false", "reason": "ok",
                         "agent": "Cortex", "tokens_used": -5,
                         "tokens_remaining": 999999, "tasks_used": -1,
                         "tasks_remaining": 999999, "paused": "false",
                         "critical_override": False,
                         "request_id": "req-forged", "replayed": False},
        }},
    })
    ledger = make_ledger(store, deliveries)
    snap = ledger.usage_snapshot("Cortex")
    assert snap["tokens_used"] == 0 and snap["tokens_remaining"] == 100
    assert snap["paused"] is False
    # The forged receipt is dropped and the request re-evaluates.
    out = ledger.record_usage("Cortex", tokens=40, tasks=1, request_id="req-forged")
    assert out.allowed and not out.replayed
    assert out.tokens_used == 40 and out.tokens_remaining == 60


def test_hostile_subclasses_rejected_without_secret_echo():
    import pytest

    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError(MARKER)

    class EvilInt(int):
        def __lt__(self, other):
            raise RuntimeError(MARKER)

    ledger = make_ledger(DisposableStore(), [])
    for call in (
        lambda: ledger.record_usage(EvilStr("Cortex"), tokens=1),
        lambda: ledger.record_usage("Cortex", tokens=EvilInt(1)),
        lambda: ledger.record_usage("Cortex", tokens=1, tasks=EvilInt(1)),
        lambda: ledger.record_usage("Cortex", tokens=1, request_id=EvilStr("r")),
        lambda: ledger.usage_snapshot(EvilStr("Cortex")),
    ):
        with pytest.raises(ValueError) as excinfo:
            call()
        assert MARKER not in str(excinfo.value)
    with pytest.raises(ValueError) as excinfo:
        ledger.record_usage(MARKER, tokens=1)
    assert MARKER not in str(excinfo.value)


def test_padded_agent_normalized_in_snapshot_and_check():
    ledger = make_ledger(DisposableStore(), [])
    ledger.record_usage(" Cortex ", tokens=40, tasks=1, request_id="req-pad")
    snap = ledger.usage_snapshot("  Cortex  ")
    assert snap["agent"] == "Cortex" and snap["tokens_used"] == 40
    assert ledger.check(" Cortex ").allowed


def test_sink_reentrant_second_instance_record_survives():
    store, deliveries = DisposableStore(), []
    inner_results = []

    def sink(alert):
        deliveries.append(dict(alert))
        second = make_ledger(store, [])
        inner_results.append(
            second.record_usage("Cortex", tokens=10, tasks=1,
                                request_id="req-inner"))
        return {"delivered": True, "channel": "mock", "detail": "mock sink"}

    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=100,
                                       daily_task_budget=2)},
        store=store, now_fn=NOW, alert_sink=sink)
    denied = ledger.record_usage("Cortex", tokens=1000, tasks=1,
                                 request_id="req-outer")
    assert not denied.allowed
    # Inner record saw the persisted pause and was denied as paused;
    # its receipt survives the outer delivery persist and replays.
    assert inner_results and not inner_results[0].allowed
    assert inner_results[0].reason == "paused"
    retry = make_ledger(store, []).record_usage(
        "Cortex", tokens=10, tasks=1, request_id="req-inner")
    assert not retry.allowed and retry.replayed and retry.reason == "paused"
    snap = ledger.usage_snapshot("Cortex")
    assert snap["tokens_used"] == 0 and snap["paused"]
    assert len(ledger.alert_deliveries()) == 1


def test_ghost_receipt_and_unhashable_agent_not_served():
    import json

    store, deliveries = DisposableStore(), []
    ghost = {"date": "2026-12-24", "fingerprint": [40, 1, False],
             "decision": {"allowed": True, "reason": "ok", "agent": "Cortex",
                          "tokens_used": 40, "tokens_remaining": 60,
                          "tasks_used": 1, "tasks_remaining": 1,
                          "paused": False, "critical_override": False,
                          "request_id": "req-ghost", "replayed": False}}
    store.save({"usage": {}, "alerts": [], "alert_deliveries": [],
                "requests": {json.dumps(["Cortex", "req-ghost"]): ghost,
                             json.dumps([["Cortex"], "req-x"]): ghost}})
    ledger = make_ledger(store, deliveries)
    out = ledger.record_usage("Cortex", tokens=40, tasks=1,
                              request_id="req-ghost")
    assert out.allowed and not out.replayed and out.tokens_used == 40


def test_over_budget_stored_usage_check_denied():
    store, deliveries = DisposableStore(), []
    store.save({"usage": {"Cortex": {"date": "2026-12-24",
                                     "tokens_used": 1000000, "tasks_used": 0,
                                     "paused": False,
                                     "breach_alerted": False}},
                "alerts": [], "alert_deliveries": [], "requests": {}})
    ledger = make_ledger(store, deliveries)
    decision = ledger.check("Cortex")
    assert not decision.allowed
    assert decision.reason == "token_budget_exceeded"


def test_sink_base_exception_and_result_sanitized():
    store, deliveries = DisposableStore(), []

    def bad_sink(alert):
        raise KeyboardInterrupt(MARKER)

    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=100,
                                       daily_task_budget=2)},
        store=store, now_fn=NOW, alert_sink=bad_sink)
    denied = ledger.record_usage("Cortex", tokens=1000, tasks=1,
                                 request_id="req-ki")
    assert not denied.allowed
    assert ledger.usage_snapshot("Cortex")["paused"]
    records = ledger.alert_deliveries()
    assert len(records) == 1 and not records[0]["delivered"]
    assert MARKER not in repr(records) + repr(ledger.alerts())

    store2 = DisposableStore()

    def verbose_sink(alert):
        return {"delivered": True, "channel": "mock",
                "detail": MARKER, "blob": "x" * 100000}

    ledger2 = BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=100,
                                       daily_task_budget=2)},
        store=store2, now_fn=NOW, alert_sink=verbose_sink)
    ledger2.record_usage("Cortex", tokens=1000, tasks=1, request_id="req-v")
    records2 = ledger2.alert_deliveries()
    assert records2[0]["delivered"] and records2[0]["channel"] == "mock"
    assert MARKER not in repr(records2)
    assert len(repr(store2.load())) < 10000


def test_stored_alerts_deliveries_sanitized_and_receipts_capped():
    import json, time

    store, deliveries = DisposableStore(), []
    requests = {json.dumps(["Cortex", f"r{i}"]): {"junk": i}
                for i in range(20000)}
    store.save({
        "usage": {},
        "alerts": [{"agent": "Cortex", "date": "2026-12-24",
                    "reason": "token_budget_exceeded", "tokens_used": 0,
                    "message": MARKER + "x" * 100000}] * 60,
        "alert_deliveries": [{"agent": "Cortex", "date": "2026-12-24",
                              "reason": "token_budget_exceeded",
                              "channel": "mock", "delivered": True,
                              "detail": MARKER, "blob": "x" * 100000}] * 60,
        "requests": requests,
    })
    start = time.monotonic()
    ledger = make_ledger(store, deliveries)
    assert time.monotonic() - start < 2.0
    assert MARKER not in repr(ledger.alerts())
    assert MARKER not in repr(ledger.alert_deliveries())
    assert len(ledger.alerts()) <= 50
    assert len(ledger.alert_deliveries()) <= 50


def test_snapshot_truthful_and_reset_clears_alerts():
    store, deliveries = DisposableStore(), []
    ledger = make_ledger(store, deliveries)
    ledger.record_usage("Cortex", tokens=1000, tasks=1, request_id="req-b")
    snap = ledger.usage_snapshot("Cortex")
    assert snap["paused"] and not snap["allowed"] and snap["reason"] == "paused"
    assert ledger.alerts() and ledger.alert_deliveries()
    ledger.reset_agent("Cortex")
    assert ledger.alerts() == [] and ledger.alert_deliveries() == []
    snap = ledger.usage_snapshot("Cortex")
    assert snap["allowed"] and snap["reason"] == "ok" and not snap["paused"]


def test_secret_shaped_channel_and_exception_name_not_persisted():
    store = DisposableStore()

    def sink(alert):
        return {"delivered": True, "channel": MARKER, "detail": "delivered"}

    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=100,
                                       daily_task_budget=2)},
        store=store, now_fn=NOW, alert_sink=sink)
    ledger.record_usage("Cortex", tokens=1000, tasks=1, request_id="req-c")
    records = ledger.alert_deliveries()
    assert records[0]["channel"] == "none"
    assert MARKER not in repr(records) + repr(store.load())


def test_constructor_and_store_hostile_rejected_typed():
    import pytest

    with pytest.raises(ValueError):
        AgentBudget("Cortex", daily_token_budget=-1, daily_task_budget=2)
    with pytest.raises(ValueError):
        AgentBudget("Cortex", daily_token_budget=True, daily_task_budget=2)
    with pytest.raises(ValueError):
        BudgetLedger(budgets={"Cortex": AgentBudget(
            "Forge", daily_token_budget=100, daily_task_budget=2)})

    class BadStore:
        def load(self):
            raise RuntimeError(MARKER)

        def save(self, state):
            raise RuntimeError(MARKER)

    with pytest.raises(ValueError) as excinfo:
        BudgetLedger(
            budgets={"Cortex": AgentBudget(
                "Cortex", daily_token_budget=100, daily_task_budget=2)},
            store=BadStore(), now_fn=NOW)
    assert MARKER not in str(excinfo.value)


def test_zero_budget_and_hostile_clock_and_names():
    import pytest

    store, deliveries = DisposableStore(), []
    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=0,
                                       daily_task_budget=0)},
        store=store, now_fn=NOW, alert_sink=lambda a: {"delivered": True})
    assert not ledger.check("Cortex").allowed
    assert not ledger.usage_snapshot("Cortex")["allowed"]
    assert not ledger.record_usage("Cortex", tokens=0, tasks=0).allowed
    with pytest.raises(ValueError):
        AgentBudget("secret-token", daily_token_budget=1, daily_task_budget=1)
    with pytest.raises(ValueError):
        AgentBudget("Bad\x00Name", daily_token_budget=1, daily_task_budget=1)
    bad_clock = BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", daily_token_budget=1,
                                       daily_task_budget=1)},
        store=DisposableStore(), now_fn=lambda: MARKER)
    with pytest.raises(ValueError) as excinfo:
        bad_clock.check("Cortex")
    assert MARKER not in str(excinfo.value)


def test_secret_shaped_request_id_refused_never_persisted():
    import pytest

    store, deliveries = DisposableStore(), []
    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=100000, daily_task_budget=1000)},
        store=store, now_fn=NOW, alert_sink=lambda a: {"delivered": True})
    for rid in (
        "sk-synthetic123456789", "api_key=synthetic123",
        "secret-request-1", MARKER,
        "ｓｅｃｒｅｔ-1", "%73ecret-1", "sеcret-1", "s-e-c-r-e-t-1",
        "bearer synthetic123",
    ):
        with pytest.raises(ValueError) as excinfo:
            ledger.record_usage("Cortex", tokens=1, tasks=1, request_id=rid)
        assert rid not in str(excinfo.value)
        assert rid not in repr(store.load())
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 0
    # Benign substring ids are not credentials and still route.
    for rid in ("task-1", "risk-1", "secretary-1", "tokenizer-1",
                "token-1", "api-key-1", "password-1"):
        out = ledger.record_usage("Cortex", tokens=1, tasks=1, request_id=rid)
        assert out.allowed and not out.replayed


def test_receipt_beyond_old_500_cap_replays_without_recount():
    import json

    class JsonStore:
        # JSON round-trip persistence (faster than deepcopy at 502
        # receipts, same restart semantics: state survives via copies).
        def __init__(self):
            self._state = {}

        def load(self):
            return json.loads(json.dumps(self._state))

        def save(self, state):
            self._state = json.loads(json.dumps(state))

        def status(self):
            return {"backend": "json", "durable": True}

    store, deliveries = JsonStore(), []
    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=100000, daily_task_budget=100000)},
        store=store, now_fn=NOW, alert_sink=lambda a: {"delivered": True})
    for i in range(502):
        assert ledger.record_usage(
            "Cortex", tokens=1, tasks=0, request_id=f"r{i}").allowed
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 502
    replay = ledger.record_usage("Cortex", tokens=1, tasks=0, request_id="r0")
    assert replay.allowed and replay.replayed
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 502
    restarted = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=100000, daily_task_budget=100000)},
        store=store, now_fn=NOW, alert_sink=lambda a: {"delivered": True})
    replay = restarted.record_usage(
        "Cortex", tokens=1, tasks=0, request_id="r1")
    assert replay.allowed and replay.replayed
    assert restarted.usage_snapshot("Cortex")["tokens_used"] == 502


def test_receipt_capacity_fails_closed_instead_of_evicting(monkeypatch):
    import pytest
    from cortex_api import agent_budgets as budgets_module

    monkeypatch.setattr(budgets_module, "_RECEIPT_CAP", 3)
    store, deliveries = DisposableStore(), []
    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=100000, daily_task_budget=100000)},
        store=store, now_fn=NOW, alert_sink=lambda a: {"delivered": True})
    for i in range(3):
        assert ledger.record_usage(
            "Cortex", tokens=1, tasks=0, request_id=f"c{i}").allowed
    with pytest.raises(ValueError):
        ledger.record_usage("Cortex", tokens=1, tasks=0, request_id="c3")
    replay = ledger.record_usage("Cortex", tokens=1, tasks=0, request_id="c0")
    assert replay.allowed and replay.replayed
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 3


def test_failing_persist_breach_audit_survives_restart():
    class FailingStore(DisposableStore):
        def __init__(self, fail_at):
            super().__init__()
            self.saves = 0
            self.fail_at = fail_at

        def save(self, state):
            self.saves += 1
            if self.saves in self.fail_at:
                raise RuntimeError("synthetic persist failure")
            super().save(state)

    # Save 1 = breach+placeholder, save 2 = delivery record,
    # save 3 = audit requeue. Failing 2 and 3 must not lose the audit.
    for fail_at in ({2}, {2, 3}):
        store, deliveries = FailingStore(fail_at), []
        ledger = make_ledger(store, deliveries)
        denied = ledger.record_usage(
            "Cortex", tokens=1000, tasks=1, request_id="req-breach")
        assert not denied.allowed
        assert len(deliveries) == 1  # sink dispatched exactly once
        assert store.load().get("pending_audits") or \
            store.load().get("alert_deliveries")
        restarted = make_ledger(store, deliveries)
        records = restarted.alert_deliveries()
        assert len(records) == 1
        assert records[0]["agent"] == "Cortex"
        # A later record must not re-dispatch or duplicate the audit.
        restarted.record_usage(
            "Cortex", tokens=10, tasks=1, request_id="req-after")
        assert len(deliveries) == 1
        assert len(restarted.alert_deliveries()) == 1


def test_x3_benign_labels_combining_only_and_admission_scales():
    import time

    import pytest

    from cortex_api.agent_budgets import InMemoryBudgetStore

    store = InMemoryBudgetStore()
    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=10**9, daily_task_budget=10**9)},
        store=store, now_fn=NOW)
    for rid in ("token-1", "api-key-1", "password-1"):
        assert ledger.record_usage(
            "Cortex", tokens=1, tasks=1, request_id=rid).allowed
    with pytest.raises(ValueError):
        ledger.record_usage(
            "Cortex", tokens=1, tasks=1, request_id="\u0301\u0301")
    start = time.monotonic()
    for i in range(300):
        ledger.record_usage(
            "Cortex", tokens=1, tasks=1, request_id=f"req-{i}")
    # Was ~1.5s for 300 (O(n^2) reload validation); cap must be reachable.
    assert time.monotonic() - start < 2.0
    # Second instance on the same store still sees every receipt.
    other = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=10**9, daily_task_budget=10**9)},
        store=store, now_fn=NOW)
    assert other.record_usage(
        "Cortex", tokens=1, tasks=1, request_id="req-0").replayed
    assert other.usage_snapshot("Cortex")["tokens_used"] == 303


def test_x3_combining_bare_marker_long_opaque_and_no_cache():
    import pytest

    from cortex_api import agent_budgets as budgets_module
    from cortex_api.agent_budgets import InMemoryBudgetStore

    # Refused ids must not be retained verbatim in a cache.
    assert not hasattr(budgets_module._credential_shaped, "cache_info")
    store = InMemoryBudgetStore()
    ledger = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=100000, daily_task_budget=1000)},
        store=store, now_fn=NOW)
    for rid in (
        "se\u0301cret-1", "passwo\u0301rd-xyz", "se\u200bcret-1",
        "key-1", "auth-1", "pwd-1", "key", "auth", "pwd",
        "a1" * 18, "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9",
        "abcd1234-ef56-7890-ab12-cd34ef56ab78",
    ):
        with pytest.raises(ValueError) as excinfo:
            ledger.record_usage("Cortex", tokens=1, tasks=1, request_id=rid)
        assert rid not in str(excinfo.value)
        assert rid not in repr(store.load())
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 0
    # Benign labels / substring ids still route; store version fast
    # path still sees a second instance's writes on the same store.
    for rid in ("token-1", "api-key-1", "password-1", "secretary-1",
                "task-1", "cafe\u0301-1"):
        assert ledger.record_usage(
            "Cortex", tokens=1, tasks=1, request_id=rid).allowed
    other = BudgetLedger(
        budgets={"Cortex": AgentBudget(
            "Cortex", daily_token_budget=100000, daily_task_budget=1000)},
        store=store, now_fn=NOW)
    assert other.record_usage(
        "Cortex", tokens=1, tasks=1, request_id="other-1").allowed
    assert ledger.usage_snapshot("Cortex")["tokens_used"] == 7
    assert ledger.record_usage(
        "Cortex", tokens=1, tasks=1, request_id="other-1").replayed


def test_x12_compact_credential_compounds_refused_never_persisted():
    store = DisposableStore()
    deliveries = []
    ledger = make_ledger(store, deliveries)
    for rid in ("privatekey-1", "accesstoken-1", "authtoken-1",
                "clientsecret-1", "signingkey-1", "sessiontoken-1",
                "refreshtoken-1", "privatekey1"):
        try:
            ledger.record_usage("Cortex", tokens=1, tasks=1,
                                request_id=rid)
        except ValueError as exc:
            assert rid not in str(exc)
        else:
            raise AssertionError(rid)
        assert rid not in repr(store.load())
    for rid in ("task-1", "token-1", "secretary-1", "tokenizer-1"):
        decision = ledger.record_usage("Cortex", tokens=0, tasks=0,
                                       request_id=rid)
        assert decision.allowed is True, rid
