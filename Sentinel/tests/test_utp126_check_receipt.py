"""UTP-126: one local check receipt per scheduled assessment."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from Sentinel.app.services.check_receipt import (
    AssessmentScheduler,
    BlockedAssessment,
)


def test_one_execution_per_due_slot_states_distinguished():
    sched = AssessmentScheduler()
    sched.schedule("slot-1", due_at=100.0)
    assert sched.status("slot-1", now=50.0) == "pending"
    early = sched.run_due("slot-1", now=50.0, check=lambda: "ok")
    assert early["state"] == "pending" and sched.executions == 0
    assert sched.status("slot-1", now=100.0) == "due"
    calls, delivered = [], []
    receipt = sched.run_due(
        "slot-1", now=100.0,
        check=lambda: calls.append(1) or {"result": "pass"},
        deliver=lambda r: delivered.append(r["slot_id"]))
    assert receipt["state"] == "delivered"
    assert receipt["assessment"] == {"result": "pass"}
    assert sched.status("slot-1", now=101.0) == "delivered"
    # Re-run: same receipt, no second logical execution or delivery.
    again = sched.run_due("slot-1", now=102.0,
                          check=lambda: calls.append(2),
                          deliver=lambda r: delivered.append("again"))
    assert again == receipt and calls == [1] and delivered == ["slot-1"]
    assert sched.executions == 1


def test_blocked_no_fabricated_assessment_or_alert():
    sched = AssessmentScheduler()
    sched.schedule("slot-2", due_at=10.0)

    def blocked():
        raise BlockedAssessment("fixture blocked")

    receipt = sched.run_due("slot-2", now=10.0, check=blocked)
    assert receipt["state"] == "blocked"
    assert receipt["assessment"] is None and receipt["alert"] is None
    assert sched.status("slot-2", now=11.0) == "blocked"
    again = sched.run_due("slot-2", now=12.0, check=lambda: "pass")
    assert again == receipt and sched.executions == 1


def test_whitespace_slot_and_nan_time_invalid():
    sched = AssessmentScheduler()
    assert sched.schedule("  ", due_at=10)["state"] == "invalid"
    assert sched.schedule("s", due_at=float("nan"))["state"] == "invalid"
    sched.schedule("s", due_at=10)
    out = sched.run_due("s", now=float("nan"), check=lambda: "ok")
    assert out["state"] == "invalid" and sched.executions == 0


def test_check_exception_typed_once():
    sched = AssessmentScheduler()
    sched.schedule("s", due_at=0)
    def boom():
        raise ValueError("secret")
    out = sched.run_due("s", now=1, check=boom)
    assert out["state"] == "blocked" and out["reason"] == "ValueError"
    assert sched.run_due("s", now=2, check=lambda: {"ok": True})["state"] == "blocked"
    assert sched.executions == 1
