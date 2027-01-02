"""UTP-065 probe: fit-cost cap while scoring. Run from Futuris/."""
import os
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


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

    # Failure path: typed failed receipt, no echo, no re-run, charged.
    fail_calls = []

    def boom():
        fail_calls.append("x")
        raise RuntimeError("secret-detail-xyz")

    failing = FitCostScheduler(cap_units=10)
    failed = failing.submit("a", 4, boom)
    failed_replay = failing.submit("a", 4, boom)
    check("fit exception is a typed failed receipt, detail not echoed",
          failed["status"] == "failed" and failed["reason"] == "fit_failed"
          and "secret-detail-xyz" not in repr(failing.snapshot()))
    check("failed attempt charged once and never re-run",
          failing.used_units == 4 and fail_calls == ["x"]
          and failed_replay["replayed"] is True)

    # Cap is immutable after construction.
    capped = FitCostScheduler(cap_units=10)
    capped.submit("a", 10, lambda: 0.9)
    try:
        capped.cap_units = 100
        raised = False
    except AttributeError:
        raised = True
    check("cap assignment refused, further work still deferred",
          raised and capped.submit("b", 50, lambda: 0.8)["status"]
          == "deferred" and capped.used_units == 10)

    # Mutable scores are deep-copied; nan scores fail, never complete.
    aliasing = FitCostScheduler(cap_units=10)
    receipt = aliasing.submit("a", 4, lambda: {"x": [1]})
    receipt["score"]["x"].append(99)
    check("mutating a returned score cannot corrupt stored receipt",
          aliasing.snapshot()["receipts"][0]["score"] == {"x": [1]})
    nan_sched = FitCostScheduler(cap_units=10)
    nan_receipt = nan_sched.submit("a", 1, lambda: float("nan"))
    check("nan score is failed, not completed",
          nan_receipt["status"] == "failed"
          and nan_receipt["reason"] == "invalid_score")
    try:
        FitCostScheduler(cap_units=10).submit("bad\ud800", 1, lambda: 0.5)
        surrogate_refused = False
    except ValueError:
        surrogate_refused = True
    check("lone-surrogate job id refused", surrogate_refused)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
