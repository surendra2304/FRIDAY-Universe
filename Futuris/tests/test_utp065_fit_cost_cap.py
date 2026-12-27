"""UTP-065: fit-cost cap respected while scoring forecasts."""
import os
import sys

import pytest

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
    with pytest.raises(ValueError):
        FitCostScheduler(cap_units=float("nan"))


# --- regressions for #4755 verdict 6502561396 -------------------------

def test_fit_exception_typed_failed_receipt_no_echo_no_rerun():
    calls = []

    def boom():
        calls.append("x")
        raise RuntimeError("secret-detail-xyz")

    sched = FitCostScheduler(cap_units=10)
    receipt = sched.submit("a", 4, boom)
    assert receipt["status"] == "failed"
    assert receipt["reason"] == "fit_failed"
    assert receipt["score"] is None
    assert "secret-detail-xyz" not in repr(receipt)
    assert "secret-detail-xyz" not in repr(sched.snapshot())
    # attempt was charged exactly once; retry replays, never re-runs
    assert sched.used_units == 4
    replay = sched.submit("a", 4, boom)
    assert replay["replayed"] is True and replay["status"] == "failed"
    assert calls == ["x"] and sched.used_units == 4


def test_cap_cannot_be_raised_after_construction():
    sched = FitCostScheduler(cap_units=10)
    sched.submit("a", 10, lambda: 0.9)
    with pytest.raises(AttributeError):
        sched.cap_units = 100
    over = sched.submit("b", 50, lambda: 0.8)
    assert over["status"] == "deferred"
    assert sched.cap_units == 10 and sched.used_units == 10


def test_mutable_score_deep_copied_on_store_and_return():
    score = {"x": [1]}
    sched = FitCostScheduler(cap_units=10)
    receipt = sched.submit("a", 4, lambda: score)
    receipt["score"]["x"].append(99)
    score["x"].append(7)
    replay = sched.submit("a", 4, lambda: 0)
    assert replay["score"] == {"x": [1]}
    snap = sched.snapshot()
    assert snap["receipts"][0]["score"] == {"x": [1]}
    snap["receipts"][0]["score"]["x"].append(5)
    assert sched.snapshot()["receipts"][0]["score"] == {"x": [1]}


def test_surrogate_and_hostile_job_id_refused():
    sched = FitCostScheduler(cap_units=10)
    with pytest.raises(ValueError):
        sched.submit("bad\ud800", 1, lambda: 0.5)

    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError("evil-secret")

    with pytest.raises(ValueError) as excinfo:
        sched.submit(EvilStr("a"), 1, lambda: 0.5)
    assert "evil-secret" not in str(excinfo.value)
    with pytest.raises(ValueError):
        sched.submit("x" * 100000, 1, lambda: 0.5)
    with pytest.raises(ValueError):
        sched.submit("api-key-1234567890abcdef", 1, lambda: 0.5)
    # benign lookalikes still work
    assert sched.submit("token-1", 1, lambda: 0.5)["status"] == "completed"
    assert sched.submit("secretary-1", 1,
                        lambda: 0.5)["status"] == "completed"


def test_nonfinite_and_invalid_scores_failed_not_completed():
    for bad in (float("nan"), float("inf"), float("-inf"),
                object(), {"x": float("nan")}, ["\ud800"]):
        calls = []
        sched = FitCostScheduler(cap_units=10)
        receipt = sched.submit(
            "a", 3, lambda bad=bad: calls.append(1) or bad)
        assert receipt["status"] == "failed"
        assert receipt["reason"] == "invalid_score"
        assert receipt["score"] is None
        assert sched.used_units == 3
        replay = sched.submit("a", 3, lambda: calls.append(1))
        assert replay["replayed"] is True and calls == [1]


def test_hostile_numbers_and_noncallable_fit_refused():
    class EvilFloat(float):
        pass

    with pytest.raises(ValueError):
        FitCostScheduler(cap_units=EvilFloat(10))
    sched = FitCostScheduler(cap_units=10)
    with pytest.raises(ValueError):
        sched.submit("a", EvilFloat(1), lambda: 0.5)
    with pytest.raises(ValueError):
        sched.submit("a", True, lambda: 0.5)
    with pytest.raises(ValueError):
        sched.submit("a", 1, None)
    assert sched.used_units == 0 and sched.snapshot()["receipts"] == []


def test_muse11_credential_job_refused():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        sched = FitCostScheduler(cap_units=10)
        with pytest.raises(ValueError):
            sched.submit(bad, 4, lambda: 0.9)
