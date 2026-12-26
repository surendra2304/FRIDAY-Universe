"""UTP-061 probe: escalation budget enforced after restart.

Run from repo root: python3 docs/collaboration/UTP-061-PROBE.py
Synthetic budget, disposable persistence, mock sink only.
"""

import copy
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

for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
