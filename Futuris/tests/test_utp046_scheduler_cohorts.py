"""UTP-046: scheduler coverage vs scored cohorts, reported separately."""
from futuris.services.scheduler_verification import (
    WindowReceipt,
    verify_scheduler_and_scoring,
)

WINDOWS = ["2026-12-01T00", "2026-12-01T01", "2026-12-01T02"]
RECEIPTS = [WindowReceipt(WINDOWS[0], ("f1", "f2")),
            WindowReceipt(WINDOWS[1], ("f3",)),
            WindowReceipt(WINDOWS[2], ("f4",))]


def test_three_windows_oldest_cohort_scored_separately():
    report = verify_scheduler_and_scoring(
        expected_window_ids=WINDOWS, receipts=RECEIPTS,
        outcomes={"f1": 105.0, "f2": 180.0},
        scored_forecast_ids={"f1", "f2"}, evidence_class="synthetic")
    assert report["scheduled_coverage"]["present"] == WINDOWS
    assert report["scheduled_coverage"]["missing"] == []
    assert report["scheduled_coverage"]["distinct_receipts"] == 3
    sp = report["scoring_persistence"]
    assert sp["cohort_window_id"] == WINDOWS[0]
    assert sp["forecast_ids"] == ["f1", "f2"]
    assert sp["outcomes"] == {"f1": 105.0, "f2": 180.0}
    assert sp["persisted"] is True
    assert report["forecast_quality"]["status"] == "not_claimed"


def test_missing_window_named_outcomeless_not_scored():
    report = verify_scheduler_and_scoring(
        expected_window_ids=WINDOWS, receipts=[RECEIPTS[0], RECEIPTS[2]],
        outcomes={"f1": 105.0}, scored_forecast_ids={"f1"},
        evidence_class="synthetic")
    assert report["scheduled_coverage"]["missing"] == [WINDOWS[1]]
    sp = report["scoring_persistence"]
    assert sp["forecast_ids"] == ["f1"]
    assert sp["unscored_no_outcome"] == ["f2"]
    assert report["forecast_quality"]["status"] == "not_claimed"
