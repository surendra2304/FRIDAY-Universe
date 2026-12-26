"""UTP-061 probe: escalation budget enforced after restart.

Run from repo root: python3 docs/collaboration/UTP-061-PROBE.py
Synthetic budget, disposable persistence, mock sink only.
"""

import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Cortex/apps/api/src"))

from cortex_api.agent_budgets import AgentBudget, BudgetLedger  # noqa: E402

NOW = lambda: datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)  # noqa: E731
MARKER = "synthetic-credential-marker-utp061"


class DisposableStore:
    def __init__(self):
        self._state = {}

    def load(self):
        return copy.deepcopy(self._state)

    def save(self, state):
        self._state = copy.deepcopy(state)

    def status(self):
        return {"backend": "disposable", "durable": True}


store, deliveries = DisposableStore(), []


def make():
    def sink(alert):
        deliveries.append(dict(alert))
        return {"delivered": True, "channel": "mock", "detail": "mock sink"}

    return BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", 100, 2)},
        store=store, now_fn=NOW, alert_sink=sink,
    )


ledger = make()
checks = []
first = ledger.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1")
retry = ledger.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1")
checks.append(("permitted request counts once on retry",
               first.allowed and retry.replayed
               and ledger.usage_snapshot("Cortex")["tokens_used"] == 40))
denied = ledger.record_usage("Cortex", tokens=100, tasks=1, request_id="req-2")
checks.append(("over-limit denied, one mock delivery",
               not denied.allowed and len(deliveries) == 1))

restarted = make()
snap = restarted.usage_snapshot("Cortex")
checks.append(("persisted usage matches after restart",
               snap["tokens_used"] == 40 and snap["tasks_used"] == 1 and snap["paused"]))
denied_after = restarted.record_usage("Cortex", tokens=10, tasks=1, request_id="req-3")
checks.append(("over-limit still denied after restart", not denied_after.allowed))
replay = restarted.record_usage("Cortex", tokens=40, tasks=1, request_id="req-1")
checks.append(("retry after restart replays, no double count/alert",
               replay.replayed and restarted.usage_snapshot("Cortex")["tokens_used"] == 40
               and len(deliveries) == 1))
blob = repr(restarted.alerts()) + repr(restarted.alert_deliveries()) + repr(deliveries)
checks.append(("no credential marker in alert/delivery logs", MARKER not in blob))

# Residuals (Muse 3 verdict 8081963804): secret-shaped request_id,
# evicted-receipt recount, failing-persist audit loss.
class JsonStore(DisposableStore):
    def load(self):
        return json.loads(json.dumps(self._state))

    def save(self, state):
        self._state = json.loads(json.dumps(state))


big_store = JsonStore()
big = BudgetLedger(
    budgets={"Cortex": AgentBudget("Cortex", 100000, 100000)},
    store=big_store, now_fn=NOW,
    alert_sink=lambda a: {"delivered": True, "channel": "mock"})
secret_refused = True
for rid in ("sk-synthetic123456789", "api_key=synthetic123", MARKER):
    try:
        big.record_usage("Cortex", tokens=1, tasks=1, request_id=rid)
        secret_refused = False
    except ValueError:
        secret_refused = secret_refused and rid not in repr(big_store.load())
checks.append(("secret-shaped request_id refused, never persisted",
               secret_refused
               and big.usage_snapshot("Cortex")["tokens_used"] == 0))
benign = all(
    big.record_usage("Cortex", tokens=1, tasks=0, request_id=rid).allowed
    for rid in ("task-1", "risk-1", "secretary-1", "tokenizer-1"))
checks.append(("benign substring request_ids route", benign))
for i in range(502):
    big.record_usage("Cortex", tokens=1, tasks=0, request_id=f"r{i}")
before = big.usage_snapshot("Cortex")["tokens_used"]
evicted_replay = big.record_usage("Cortex", tokens=1, tasks=0, request_id="r0")
checks.append(("receipt beyond old 500 cap replays, no recount",
               evicted_replay.replayed
               and big.usage_snapshot("Cortex")["tokens_used"] == before))


class FailingStore(DisposableStore):
    def __init__(self):
        super().__init__()
        self.saves = 0

    def save(self, state):
        self.saves += 1
        if self.saves in (2, 3):  # delivery record + audit requeue
            raise RuntimeError("synthetic persist failure")
        super().save(state)


fail_store, fail_deliveries = FailingStore(), []


def make_failing():
    def sink(alert):
        fail_deliveries.append(dict(alert))
        return {"delivered": True, "channel": "mock", "detail": "mock sink"}

    return BudgetLedger(
        budgets={"Cortex": AgentBudget("Cortex", 100, 2)},
        store=fail_store, now_fn=NOW, alert_sink=sink)


make_failing().record_usage(
    "Cortex", tokens=1000, tasks=1, request_id="req-breach")
fail_restarted = make_failing()
checks.append(("failing-persist breach audit survives restart",
               len(fail_deliveries) == 1
               and len(fail_restarted.alert_deliveries()) == 1))

x3_refused = True
for rid in ("se\u0301cret-1", "key-1", "auth-1", "pwd-1", "a1" * 18):
    try:
        big.record_usage("Cortex", tokens=1, tasks=1, request_id=rid)
        x3_refused = False
    except ValueError:
        x3_refused = x3_refused and rid not in repr(big_store.load())
checks.append(("combining/bare-marker/long-opaque ids refused, not persisted",
               x3_refused))

for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
