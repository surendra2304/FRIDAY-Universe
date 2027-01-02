"""UTP-180: rotation from completed work, not skipped records."""

from app.verification.experiment_rotation import Candidate, LedgerRow, select_next


def test_different_spec_skipped_free_discarded_context_scoped():
    ledger = [
        LedgerRow("spec-a", "probe", "completed", "ctx-1"),
        LedgerRow("spec-b", "skip-me", "skipped", "ctx-1"),
        LedgerRow("spec-c", "bad-mutation", "discarded", "ctx-1"),
    ]
    candidates = [
        Candidate("spec-a", "runner-up", 10),
        Candidate("spec-b", "different", 5),
        Candidate("spec-c", "bad-mutation", 9),
    ]
    result = select_next(candidates, ledger, context="ctx-1")
    assert result["selected"] == {"spec": "spec-b", "mutation": "different"}
    assert result["quota_spent"] == 1
    assert result["rotation_counter"] == 1
    assert result["skipped_quota_spent"] == 0
    # Changed context: discarded mutation is separately eligible.
    result2 = select_next([Candidate("spec-c", "bad-mutation", 9)],
                          ledger, context="ctx-2")
    assert result2["selected"] == {"spec": "spec-c", "mutation": "bad-mutation"}
    assert result2["context"] == "ctx-2"


def test_whitespace_and_nan_rank_ineligible():
    candidates = [Candidate("  ", "m", 10), Candidate("s", "m", float("nan")),
                  Candidate("ok", "m", 1.0)]
    result = select_next(candidates, [], context="ctx")
    assert result["selected"]["spec"] == "ok"


def test_padded_spec_and_non_candidate():
    result = select_next([Candidate(" ok ", " m ", 1.0), "bad", None], [], context="ctx")
    assert result["selected"] == {"spec": "ok", "mutation": "m"}


def test_m16_empty_candidates():
    assert select_next([],ledger=[],context="ctx")["selected"] is None


def test_m16_discarded_same_context_not_retried():
    ledger = [LedgerRow("spec-a", "bad", "discarded", "ctx-1")]
    result = select_next([Candidate("spec-a", "bad", 9)], ledger, context="ctx-1")
    assert result["selected"] is None


def test_m16_skipped_never_spends_quota():
    ledger = [LedgerRow("spec-b", "skip-me", "skipped", "ctx-1")]
    result = select_next([Candidate("spec-b", "different", 5)], ledger, context="ctx-1")
    assert result["skipped_quota_spent"] == 0
