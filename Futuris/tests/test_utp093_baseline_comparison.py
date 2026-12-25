"""UTP-093: CRM forecast vs time-ordered baseline, no leakage."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from futuris.services.baseline_comparison import compare


def test_same_days_count_coverage_units_errors():
    result = compare(training=[10, 12, 11, 13], holdout=[12, 12, 13])
    assert result["status"] == "compared"
    assert result["sample_count"] == 3
    assert result["units"] == "follow-ups/day"
    assert "3/3" in result["coverage"]
    assert result["baseline"]["method"] == "last_observation"
    assert result["baseline"]["forecast"] == 13
    assert result["model"]["mae"] >= 0 and result["baseline"]["mae"] >= 0


def test_no_holdout_leakage_into_training():
    # Holdout values far from training must not move the forecast.
    result = compare(training=[10, 10, 10], holdout=[1000, 1000])
    assert result["model"]["forecast"] == 10
    assert result["baseline"]["forecast"] == 10
    assert result["leakage"].startswith("none")


def test_insufficient_series_abstains():
    result = compare(training=[10, 12], holdout=[11])
    assert result["status"] == "insufficient_history"
    assert result["abstained"] is True
    assert result["skill_claimed"] is False


def test_worse_result_not_reported_as_skill():
    # Training mean far from holdout; last observation close.
    result = compare(training=[0, 0, 30], holdout=[30, 30])
    assert result["model"]["mae"] > result["baseline"]["mae"]
    assert result["beats_baseline"] is False
    assert result["skill_claimed"] is False
    assert "no skill claimed" in result["verdict"]


def test_nonfinite_series_abstains():
    result = compare(training=[10, float("nan"), 11], holdout=[12])
    assert result["abstained"] is True
    assert result["skill_claimed"] is False


def test_negative_count_invalid():
    out = compare(training=[1,2,-1], holdout=[2])
    assert out["status"] == "invalid_series"


def test_m16_overflow_series_and_min_holdout():
    assert compare(training=[1e308, 1e308, 1e308], holdout=[1])["status"] == "invalid_series"
    assert compare(training="abc", holdout=[1])["status"] == "invalid_request"
    assert compare(training=[1, 2, 10], holdout=[4])["skill_claimed"] is False
