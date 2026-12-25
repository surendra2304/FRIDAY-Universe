"""UTP-126 probe: check receipt per slot. Run from repo root."""
import sys

sys.path.insert(0, ".")
from Sentinel.app.services.check_receipt import (
    AssessmentScheduler,
    BlockedAssessment,
)

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


sched = AssessmentScheduler()
sched.schedule("slot-1", due_at=100.0)
check("pending before due", sched.status("slot-1", now=50.0) == "pending")
check("due at slot time", sched.status("slot-1", now=100.0) == "due")
calls = []
receipt = sched.run_due("slot-1", now=100.0,
                        check=lambda: calls.append(1) or {"result": "pass"},
                        deliver=lambda r: None)
print(receipt)
again = sched.run_due("slot-1", now=101.0, check=lambda: calls.append(2))
check("exactly one execution, delivered state",
      receipt["state"] == "delivered" and again == receipt
      and calls == [1] and sched.executions == 1)
sched.schedule("slot-2", due_at=10.0)
blocked = sched.run_due(
    "slot-2", now=10.0,
    check=lambda: (_ for _ in ()).throw(BlockedAssessment("blocked")))
check("blocked: no fabricated assessment or alert",
      blocked["state"] == "blocked" and blocked["assessment"] is None
      and blocked["alert"] is None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
