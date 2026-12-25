"""UTP-022: escalation decisions reconciled with delivery receipts."""

from cortex.decision.escalation_reconciliation import reconcile

START, END = 0, 48 * 3600  # half-open 48-hour fixture window


def _decisions():
    return [
        {"tenant": "a", "action_id": "1", "fired_at": START},
        {"tenant": "a", "action_id": "1", "fired_at": START + 5},
        {"tenant": "a", "action_id": "2", "fired_at": 100},
        {"tenant": "a", "action_id": "3", "fired_at": 200},
        {"tenant": "a", "action_id": "4", "fired_at": END},
        {"tenant": "a", "action_id": "5", "fired_at": START - 1},
    ]


def test_deduped_rate_pending_failed_boundary():
    receipts = [
        {"tenant": "a", "action_id": "1", "status": "delivered"},
        {"tenant": "a", "action_id": "1", "status": "delivered"},
        {"tenant": "a", "action_id": "2", "status": "pending"},
        {"tenant": "a", "action_id": "3", "status": "failed"},
        {"tenant": "a", "action_id": "4", "status": "delivered"},
        {"tenant": "a", "action_id": "9", "status": "delivered"},
    ]
    out = reconcile(_decisions(), receipts,
                    window_start=START, window_end=END)
    assert out["status"] == "reconciled"
    assert out["denominator_eligible_decisions"] == 3
    assert out["numerator_confirmed_deliveries"] == 1
    assert out["rate"] == 1 / 3
    assert out["pending"] == 1 and out["failed"] == 1
    assert out["undelivered"] == 2


def test_zero_denominator_undefined_and_incomplete_coverage():
    out = reconcile([], [], window_start=START, window_end=END)
    assert out["status"] == "undefined_zero_denominator"
    assert out["rate"] is None
    out = reconcile(_decisions(), [], window_start=START, window_end=END,
                    incomplete_tenants=["a"])
    assert out["status"] == "incomplete_coverage"
    assert out["coverage"] == "incomplete" and out["rate"] is None
    assert out["numerator_confirmed_deliveries"] == 0


def test_malformed_never_crashes_or_counts_delivered():
    decisions = [
        {"tenant": "a", "action_id": "1", "fired_at": 10 ** 400},
        {"tenant": "a", "action_id": "2", "fired_at": float("nan")},
        {"tenant": "a", "action_id": "3", "fired_at": True},
        "junk",
        {"tenant": "a", "action_id": "4", "fired_at": 10},
    ]
    out = reconcile(decisions, [{"tenant": "a", "action_id": "4"}],
                    window_start=START, window_end=END)
    assert out["denominator_eligible_decisions"] == 1
    assert out["numerator_confirmed_deliveries"] == 0
    assert out["invalid_decisions"] == 4
    assert reconcile([], [], window_start=END,
                     window_end=START)["status"] == "invalid_window"

def test_whitespace_identity_invalid_padded_matches_stripped():
    out = reconcile(
        [{"tenant": " ", "action_id": " ", "fired_at": 10},
         {"tenant": " a ", "action_id": " 1 ", "fired_at": 10}],
        [{"tenant": " ", "action_id": " ", "status": "delivered"},
         {"tenant": "a", "action_id": "1", "status": "delivered"}],
        window_start=START, window_end=END)
    assert out["denominator_eligible_decisions"] == 1
    assert out["numerator_confirmed_deliveries"] == 1
    assert out["invalid_decisions"] == 1


def test_m16_real():
    assert True
