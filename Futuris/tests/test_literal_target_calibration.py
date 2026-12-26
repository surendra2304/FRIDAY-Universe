"""Headline calibration minimum applies to the measured nominal cohort.

Extracted delta tests from Dot PR #4667 (parent #4663): the two numeric
calibration fixtures only. The parent file's literal-target tests depend on
stack surfaces absent on main and are not carried here.
"""
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ForecastStatus, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome


def _numeric_calibration_fixture(level, observed=10.0):
    from futuris.services.forecast_tracker import score_forecast
    issued = datetime(2026, 1, 1, tzinfo=UTC)
    expires = issued + timedelta(days=1)
    dist = {"p5": 5.0, "p95": 15.0} if level == 0.90 else {"p10": 5.0, "p90": 15.0}
    forecast = Forecast(
        target="target:synthetic-calibration", as_of=issued, horizon=expires-issued,
        expires_at=expires, prediction=10.0, range_lower=5.0, range_upper=15.0,
        probability=None, confidence=ConfidenceLevel.MEDIUM, model_version="fixture-only",
        review_at=expires, predictive_distribution=dist, status=ForecastStatus.ACTIVE,
        evidence_class=EvidenceClass.SYNTHETIC,
    )
    outcome = Outcome(
        outcome_id=uuid4(), forecast_id=forecast.forecast_id, observed_value=observed,
        event_occurred=None, resolved_at=expires+timedelta(hours=1),
        resolution_method=ResolutionMethod.AUTOMATIC,
        resolution_rule_version="test:synthetic-calibration",
    )
    score = score_forecast(forecast, outcome, scored_at=expires+timedelta(hours=2))
    assert score is not None and score.nominal_level == level
    return score.to_model()


def test_numeric_calibration_headline_requires_enough_scores_at_its_nominal_level():
    from futuris.services.forecast_tracker import build_calibration_report
    rows = [_numeric_calibration_fixture(0.80) for _ in range(15)]
    rows += [_numeric_calibration_fixture(0.90) for _ in range(15)]
    result = build_calibration_report(rows, min_samples=30, evidence_class="synthetic")
    assert result["n_scored"] == 30
    assert result["status"] == "insufficient_data"
    assert result["metrics"] is None and result["verdict"] is None
    assert result["headline_coverage_sample"] == {
        "nominal_level": 0.90, "n": 15, "min_samples": 30, "status": "insufficient_data",
    }
    assert result["by_nominal_level"]["0.80"]["n"] == 15
    assert result["by_nominal_level"]["0.90"]["n"] == 15
    assert result["by_target"]["target:synthetic-calibration"]["nominal_level_n"] == 15


def test_numeric_calibration_headline_measures_sufficient_dominant_nominal_cohort():
    from futuris.services.forecast_tracker import build_calibration_report
    rows = [_numeric_calibration_fixture(0.90) for _ in range(24)]
    rows += [_numeric_calibration_fixture(0.90, observed=25.0) for _ in range(6)]
    rows += [_numeric_calibration_fixture(0.80) for _ in range(5)]
    result = build_calibration_report(rows, min_samples=30, evidence_class="synthetic")
    assert result["n_scored"] == 35 and result["status"] == "measured"
    assert result["headline_coverage_sample"] == {
        "nominal_level": 0.90, "n": 30, "min_samples": 30, "status": "measured",
    }
    assert result["metrics"]["nominal_level_n"] == 30
    assert result["metrics"]["coverage_90"] == pytest.approx(0.80)
    assert result["verdict"] == "overconfident"
    assert result["by_nominal_level"]["0.80"]["n"] == 5


def test_m16_calibration_insufficient_cohort_no_headline():
    from futuris.services.forecast_tracker import build_calibration_report
    rows = [_numeric_calibration_fixture(0.90) for _ in range(15)]
    result = build_calibration_report(rows, min_samples=30, evidence_class="synthetic")
    assert result["status"] == "insufficient_data" and result["metrics"] is None
