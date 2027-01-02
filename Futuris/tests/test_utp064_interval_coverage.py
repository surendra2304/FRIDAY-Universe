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


def test_nan_inf_bool_malformed_oversized_excluded_never_crash():
    import math
    bad = [
        {"lower": 8, "upper": 12, "observed": math.nan},
        {"lower": 8, "upper": 12, "observed": math.inf},
        {"lower": 8, "upper": 12, "observed": True},
        {"lower": 0, "upper": 2, "observed": True},
        {"lower": "8", "upper": 12, "observed": 11},
        {"lower": [8], "upper": 12, "observed": 11},
        {"lower": 8, "upper": 12, "observed": [11]},
        {"lower": 8, "upper": 12, "observed": "11"},
        {"lower": 8, "upper": 12, "observed": 10 ** 400},
        {"lower": -(10 ** 400), "upper": 12, "observed": 11},
        "not-a-record",
        None,
    ]
    report = interval_coverage_report(bad)
    assert report["status"] == "insufficient_data"
    assert report["eligible_observed"] == 0
    assert report["covered"] == 0
    assert report["unresolved"] == len(bad)
    # Valid records still measured alongside invalid ones.
    mixed = interval_coverage_report(RECORDS + bad)
    assert mixed["eligible_observed"] == 2
    assert mixed["covered"] == 1


def test_invalid_level_provenance_inverted():
    rec = [{"lower": 0, "upper": 10, "observed": 5}]
    assert interval_coverage_report(rec, interval_level_pct=float("nan"))["status"] == "invalid_request"
    assert interval_coverage_report(rec, interval_level_pct=999)["status"] == "invalid_request"
    assert interval_coverage_report(rec, provenance="  ")["status"] == "invalid_request"
    out = interval_coverage_report([{"lower": 10, "upper": 0, "observed": 5}])
    assert out["status"] == "insufficient_data" and out["unresolved"] == 1


def test_m16_provenance_records_and_decimal():
    from decimal import Decimal
    rec = [{"lower": Decimal("0"), "upper": Decimal("10"), "observed": Decimal("5")}]
    assert interval_coverage_report(rec)["covered"] == 1
    assert interval_coverage_report(rec, provenance="SECRET-VALUE")["status"] == "invalid_request"
    assert interval_coverage_report("junk")["status"] == "invalid_request"
    assert interval_coverage_report(None)["status"] == "invalid_request"


def test_m16_padded_provenance_invalid():
    report = interval_coverage_report(RECORDS, provenance=" observed ")
    assert report["status"] == "invalid_request"


def test_m16_exact_numeric():
    report = interval_coverage_report(RECORDS, interval_level_pct=True)
    assert report["status"] == "invalid_request"


def test_m16_exact_records_list():
    report = interval_coverage_report(tuple(RECORDS))
    assert report["status"] == "invalid_request"


def test_m16_unresolved_never_covered():
    report = interval_coverage_report(
        [{"prediction": 10, "lower": 8, "upper": 12, "observed": None}])
    assert report["status"] == "insufficient_data"
    assert report["covered"] == 0
