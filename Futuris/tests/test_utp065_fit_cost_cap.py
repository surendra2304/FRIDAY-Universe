"""UTP-065: fit-cost cap respected while scoring forecasts."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from futuris.services.fit_cost_scheduler import FitCostScheduler


def test_below_at_and_over_cap():
    calls = []
    sched = FitCostScheduler(cap_units=10)
    below = sched.submit("a", 4, lambda: calls.append("a") or 0.9)
    at = sched.submit("b", 6, lambda: calls.append("b") or 0.8)
    over = sched.submit("c", 1, lambda: calls.append("c") or 0.7)
    assert below["status"] == "completed" and below["score"] == 0.9
    assert at["status"] == "completed" and at["used_units"] == 10
    assert over["status"] == "deferred" and over["reason"] == "over_cap"
    assert over["score"] is None  # no fabricated score for skipped work
    assert calls == ["a", "b"]  # over-cap job never fitted
    assert sched.used_units == 10 and sched.remaining_units == 0


def test_single_job_over_cap_deferred_before_fitting():
    calls = []
    sched = FitCostScheduler(cap_units=5)
    receipt = sched.submit("big", 6, lambda: calls.append("big"))
    assert receipt["status"] == "deferred"
    assert calls == [] and sched.used_units == 0


def test_replay_does_not_double_count():
    calls = []
    sched = FitCostScheduler(cap_units=10)
    first = sched.submit("a", 4, lambda: calls.append("a") or 0.9)
    replay = sched.submit("a", 4, lambda: calls.append("a") or 0.9)
    assert first["replayed"] is False and replay["replayed"] is True
    assert replay["score"] == 0.9 and calls == ["a"]
    assert sched.used_units == 4


def test_conflicting_replay_rejected_and_no_accuracy_claim():
    sched = FitCostScheduler(cap_units=10)
    sched.submit("a", 4, lambda: 0.9)
    conflict = sched.submit("a", 5, lambda: 0.1)
    assert conflict["status"] == "rejected"
    assert conflict["reason"] == "request_conflict"
    assert sched.used_units == 4
    snap = sched.snapshot()
    assert snap["accuracy_claim"] == "not_claimed"
    assert all(r["accuracy_claim"] == "not_claimed" for r in snap["receipts"])


def test_nan_cap_rejected():
    import pytest
    with pytest.raises(ValueError):
        FitCostScheduler(cap_units=float("nan"))


def test_m16_over_cap_never_fitted():
    calls = []
    sched = FitCostScheduler(cap_units=3)
    receipt = sched.submit("x", 4, lambda: calls.append("x"))
    assert receipt["status"] == "deferred"
    assert calls == []
