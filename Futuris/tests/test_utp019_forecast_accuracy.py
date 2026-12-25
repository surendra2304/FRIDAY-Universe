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
    # Delta > 0 but only 2 outcomes: below the minimum sample, so
    # no skill is claimed on so little evidence.
    assert one["skill_claimed"] is False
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


def test_padded_identity_and_horizon_normalized():
    padded = [dict(RECORDS[0], forecast_id=" a ", horizon=" 1d ")]
    # Same normalized ID with a conflicting outcome invalidates,
    # instead of double-counting as a distinct forecast.
    conflict = score_holdout(RECORDS + padded[:0] + [
        dict(RECORDS[0], forecast_id=" a ", outcome=0)])
    assert conflict["status"] == "invalid_duplicate"
    assert conflict["forecast_id"] == "a"
    # Padded horizon groups with the unpadded horizon.
    report = score_holdout(padded + [RECORDS[1]])
    assert list(report["horizons"]) == ["1d"]
    assert report["horizons"]["1d"]["sample_count"] == 2
    # Identical padded duplicate is a duplicate, not a new sample.
    dup = score_holdout([RECORDS[0], dict(RECORDS[0],
                                          forecast_id=" a ")])
    assert dup["duplicate_count"] == 1
    assert dup["sample_count"] == 1


def test_single_outcome_never_claims_skill():
    one = score_holdout([RECORDS[0]])
    horizon = one["horizons"]["1d"]
    assert horizon["sample_count"] == 1
    assert horizon["delta_to_baseline"] > 0
    assert horizon["skill_claimed"] is False
    assert one["skill_claimed"] is False
    enough = [dict(RECORDS[0], forecast_id=f"f{i}")
              for i in range(horizon["skill_sample_minimum"])]
    report = score_holdout(enough)
    assert report["horizons"]["1d"]["skill_claimed"] is True
    assert report["skill_claimed"] is True

def test_blank_or_typed_holdout_version_never_measured():
    enough = [dict(RECORDS[0], forecast_id=f"f{i}") for i in range(5)]
    for bad_version in ("", "   ", None, 123, True):
        report = score_holdout(enough, holdout_version=bad_version)
        assert report["status"] == "invalid_holdout_version"
        assert report["holdout_version"] is None
        assert report["skill_claimed"] is False
        assert report["horizons"] == {}
    padded = score_holdout(enough, holdout_version=" fixture-v2 ")
    assert padded["status"] == "measured"
    assert padded["holdout_version"] == "fixture-v2"


def test_m16_bool_outcome():
    from futuris.upgrade.forecast_accuracy import score_holdout
    assert score_holdout([{"forecast_id":"a","horizon":"h","probability":0.5,"reference_probability":0.5,"outcome":True}])["invalid_count"]==1
