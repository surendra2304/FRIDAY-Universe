"""UTP-019: accuracy separate from successful scoring jobs."""

import math

from futuris.upgrade.forecast_accuracy import score_holdout

RECORDS = [
    {"forecast_id": "a", "horizon": "1d", "probability": 0.8,
     "reference_probability": 0.5, "outcome": 1},
    {"forecast_id": "b", "horizon": "1d", "probability": 0.2,
     "reference_probability": 0.5, "outcome": 0},
    {"forecast_id": "c", "horizon": "7d", "probability": 0.9,
     "reference_probability": 0.5, "outcome": 0},
    {"forecast_id": "d", "horizon": "1d", "probability": 0.7,
     "reference_probability": 0.5, "outcome": None},
]


def test_brier_delta_coverage_and_worse_than_baseline():
    report = score_holdout(RECORDS)
    assert report["status"] == "measured"
    assert report["sample_count"] == 3
    assert report["unresolved_count"] == 1
    assert report["coverage"] == 0.75
    one = report["horizons"]["1d"]
    assert one["sample_count"] == 2
    assert abs(one["brier_score"] - 0.04) < 1e-12
    assert abs(one["reference_brier_score"] - 0.25) < 1e-12
    assert abs(one["delta_to_baseline"] - 0.21) < 1e-12
    assert one["skill_claimed"] is True
    seven = report["horizons"]["7d"]
    assert abs(seven["brier_score"] - 0.81) < 1e-12
    assert seven["delta_to_baseline"] < 0
    assert seven["skill_claimed"] is False
    assert report["skill_claimed"] is False


def test_replay_identical_and_no_outcomes_insufficient():
    assert score_holdout(RECORDS) == score_holdout(RECORDS)
    unresolved = [dict(r, outcome=None) for r in RECORDS]
    report = score_holdout(unresolved)
    assert report["status"] == "insufficient_evidence"
    assert report["sample_count"] == 0
    assert report["coverage"] == 0.0
    assert report["skill_claimed"] is False
    assert report["horizons"] == {}


def test_invalid_and_conflicting_duplicate_never_scored():
    bad = [
        {"forecast_id": "nan", "horizon": "1d",
         "probability": math.nan, "reference_probability": 0.5,
         "outcome": 1},
        {"forecast_id": "bool", "horizon": "1d", "probability": True,
         "reference_probability": 0.5, "outcome": 1},
        {"forecast_id": "huge", "horizon": "1d",
         "probability": 10 ** 400, "reference_probability": 0.5,
         "outcome": 1},
        {"forecast_id": "str", "horizon": "1d", "probability": "0.5",
         "reference_probability": 0.5, "outcome": 1},
        "not-a-record",
    ]
    report = score_holdout(bad)
    assert report["status"] == "insufficient_evidence"
    assert report["invalid_count"] == len(bad)
    conflict = score_holdout(RECORDS + [dict(RECORDS[0], outcome=0)])
    assert conflict["status"] == "invalid_duplicate"
    assert conflict["skill_claimed"] is False
