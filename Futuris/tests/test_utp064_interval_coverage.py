"""UTP-064: interval coverage from observed outcomes only."""

from futuris.upgrade.interval_coverage import interval_coverage_report

RECORDS = [
    {"prediction": 10, "lower": 8, "upper": 12, "observed": 11},
    {"prediction": 20, "lower": 18, "upper": 22, "observed": 30},
    {"prediction": 5, "lower": 4, "upper": 6, "observed": None},
]


def test_one_of_two_observed_covered():
    report = interval_coverage_report(RECORDS, interval_level_pct=90)
    assert report["status"] == "measured"
    assert report["eligible_observed"] == 2
    assert report["covered"] == 1
    assert report["coverage_fraction"] == 0.5
    assert report["coverage_pct"] == 50
    assert report["unresolved"] == 1
    assert report["interval_level_pct"] == 90
    assert report["provenance"] == "observed_outcomes_only"


def test_replay_identical():
    assert interval_coverage_report(RECORDS) == interval_coverage_report(RECORDS)


def test_zero_eligible_is_insufficient_data_not_zero_misses():
    stripped = [{**r, "observed": None} for r in RECORDS]
    report = interval_coverage_report(stripped)
    assert report["status"] == "insufficient_data"
    assert report["eligible_observed"] == 0
    assert report["coverage_fraction"] is None
    assert "unknown" in report["summary"]


def test_forecast_never_its_own_observed_outcome():
    # Prediction inside its interval but no observed value: unscored.
    report = interval_coverage_report(
        [{"prediction": 10, "lower": 8, "upper": 12}]
    )
    assert report["status"] == "insufficient_data"
    assert report["covered"] == 0
