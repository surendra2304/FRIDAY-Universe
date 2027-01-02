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


def test_reentrant_submit_cannot_overrun_cap():
    sched = FitCostScheduler(cap_units=10)
    inner = {}
    def fit():
        inner["r"] = sched.submit("inner", 6, lambda: 0.1)
        inner["same"] = sched.submit("outer", 6, lambda: 0.2)
        return 0.9
    outer = sched.submit("outer", 6, fit)
    assert outer["status"] == "completed"
    assert inner["r"]["status"] == "deferred"  # reservation already charged
    assert inner["same"]["status"] in ("rejected", "running")
    assert sched.used_units == 6 and sched.remaining_units == 4


def test_cap_immutable_and_job_id_screened():
    import pytest
    sched = FitCostScheduler(cap_units=10)
    with pytest.raises(Exception):
        sched.cap_units = 999
    assert sched.cap_units == 10
    for bad in ("secret-1", "https://user:pass@host/x", "admin:hunter2", "t0ken-1", "  ", "x" * 129):
        with pytest.raises(ValueError):
            sched.submit(bad, 1, lambda: 0.1)
    assert sched.submit("secretary-1", 1, lambda: 0.5)["status"] == "completed"
    assert sched.submit("task-1", 1, lambda: 0.5)["status"] == "completed"


def test_fit_exception_typed_no_echo_charge_kept():
    sched = FitCostScheduler(cap_units=10)
    def boom():
        raise RuntimeError("secret-1 hunter2")
    r = sched.submit("a", 4, boom)
    assert r["status"] == "failed" and r["reason"] == "fit_failed"
    assert r["error_type"] == "RuntimeError" and r["score"] is None
    assert "hunter2" not in str(r) and sched.used_units == 4
