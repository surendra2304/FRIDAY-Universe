"""UTP-267: disposable test state before verdict revision."""

from app.selfrepair.disposable_test_state import revise_verdict

CLEAN = {"disposable": True, "isolated": True, "inherited_status": None}
PRIOR = [{"head": "old-head", "result": "failed",
          "receipt": "receipt-old"}]


def test_fresh_disposable_run_accepted():
    result = revise_verdict(
        current_head="new-head", current_inputs=["fixture-input"],
        store=CLEAN, fresh_result="passed", prior_receipts=PRIOR)
    assert result["accepted"] is True
    assert result["verdict"] == "passed"
    assert result["head"] == "new-head"


def test_contaminated_store_green_refused():
    stale = {**CLEAN, "inherited_status": "passed"}
    result = revise_verdict(
        current_head="new-head", current_inputs=["fixture-input"],
        store=stale, fresh_result="passed", prior_receipts=PRIOR)
    assert result["accepted"] is False
    assert result["reason"] == "inherited_stale_status"
    assert result["verdict"] is None


def test_non_disposable_store_refused():
    result = revise_verdict(
        current_head="new-head", current_inputs=["fixture-input"],
        store={"disposable": False, "isolated": False},
        fresh_result="passed")
    assert result["accepted"] is False
    assert result["reason"] == "store_not_disposable_isolated"


def test_prior_receipts_stay_attributable_to_original_head():
    result = revise_verdict(
        current_head="new-head", current_inputs=["fixture-input"],
        store=CLEAN, fresh_result="failed", prior_receipts=PRIOR)
    assert result["verdict"] == "failed"
    assert result["prior_receipts"] == PRIOR
    assert result["prior_receipts"][0]["head"] == "old-head"
