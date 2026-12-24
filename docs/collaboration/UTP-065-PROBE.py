"""UTP-065 probe: fit-cost cap while scoring. Run from Futuris/."""
import os, sys
os.environ.setdefault("DATABASE_URL", "sqlite:///./probe.db")
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from futuris.services.fit_cost_scheduler import FitCostScheduler
except ImportError:
    FitCostScheduler = None
check("fit-cost scheduler API exists", FitCostScheduler is not None)
if FitCostScheduler:
    calls = []
    sched = FitCostScheduler(cap_units=10)
    below = sched.submit("below", 4, lambda: calls.append("below") or 0.9)
    at = sched.submit("at", 6, lambda: calls.append("at") or 0.8)
    over = sched.submit("over", 1, lambda: calls.append("over") or 0.7)
    replay = sched.submit("below", 4, lambda: calls.append("below") or 0.9)
    print(sched.snapshot())
    check("below-cap admitted with receipt",
          below["status"] == "completed" and below["score"] == 0.9)
    check("at-cap admitted, cap exactly reached",
          at["status"] == "completed" and sched.used_units == 10)
    check("over-cap deferred before fitting, no fabricated score",
          over["status"] == "deferred" and over["score"] is None
          and calls == ["below", "at"])
    check("replay does not double-count fit cost",
          replay["replayed"] is True and sched.used_units == 10
          and calls == ["below", "at"])
    check("completed job alone does not prove accuracy",
          sched.snapshot()["accuracy_claim"] == "not_claimed")
    check("cap never silently raised", sched.cap_units == 10)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
