"""Scoring must never emit nonfinite metrics or misclassify invalid evidence."""
from datetime import UTC, datetime, timedelta
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import (
    ForecastScore, ForecastTracker, _score_forecast_receipt, score_forecast,
)

AS_OF = datetime(2026, 12, 25, tzinfo=UTC)


def _forecast(prediction=2.0, lower=0.0, upper=4.0, **changes):
    forecast = Forecast(
        target="fixture:metric", as_of=AS_OF, horizon=timedelta(hours=1),
        expires_at=AS_OF + timedelta(hours=1), prediction=2.0, range_lower=0.0,
        range_upper=4.0, probability=.7, confidence=ConfidenceLevel.MEDIUM,
        model_version="synthetic", review_at=AS_OF,
        predictive_distribution={"p5": 0.0, "p95": 4.0},
        evidence_class=EvidenceClass.SYNTHETIC, evidence_source="fixture",
    )
    return forecast.model_copy(update={
        "prediction": prediction, "range_lower": lower, "range_upper": upper,
        "predictive_distribution": {"p5": lower, "p95": upper}, **changes,
    })


def _outcome(forecast, observed):
    return Outcome(
        forecast_id=forecast.forecast_id, observed_value=None,
        event_occurred=False, resolved_at=forecast.expires_at,
        resolution_method=ResolutionMethod.AUTOMATIC, resolution_rule_version="fixture",
    ).model_copy(update={"observed_value": observed})


@pytest.mark.parametrize("observed", [float("nan"), float("inf"), -float("inf"), True, "3", 10**400, 1e-320])
def test_nonfinite_or_overflowing_actual_never_scores(observed):
    forecast = _forecast()
    outcome = _outcome(forecast, observed)
    assert _score_forecast_receipt(forecast, outcome) == (None, "invalid_numeric_evidence")
    assert score_forecast(forecast, outcome) is None


@pytest.mark.parametrize("prediction,lower,upper,observed", [
    (float("nan"), 0.0, 4.0, 3.0),
    (float("inf"), 0.0, 4.0, 3.0),
    (True, 0.0, 4.0, 3.0),
    (2.0, float("-inf"), 4.0, 3.0),
    (2.0, 0.0, float("inf"), 3.0),
    (2.0, 3.0, 4.0, 3.0),
    (-1e308, -1e308, 0.0, 1e308),
    (0.0, -1e308, 1e308, 0.0),
    (0.0, 0.0, 1.0, -1e308),
])
def test_invalid_forecast_or_derived_arithmetic_never_scores(prediction, lower, upper, observed):
    forecast = _forecast(prediction, lower, upper)
    outcome = _outcome(forecast, observed)
    assert _score_forecast_receipt(forecast, outcome) == (None, "invalid_numeric_evidence")
    assert score_forecast(forecast, outcome) is None


def test_valid_finite_and_event_controls_and_interval_provenance():
    forecast = _forecast()
    outcome = _outcome(forecast, 3.0)
    score, reason = _score_forecast_receipt(forecast, outcome)
    assert reason is None
    assert score.signed_error == 1.0
    assert score.abs_error == 1.0
    assert score.pct_error == pytest.approx(100/3)
    assert score.nominal_level == .9
    assert score.nominal_level_source == "predictive_distribution:p5/p95"
    assert score.winkler == 4.0
    assert score.interval_hit is True
    assert forecast.probability == .7 and outcome.event_occurred is False

    zero = score_forecast(forecast, _outcome(forecast, 0.0))
    assert zero.abs_error == 2.0 and zero.pct_error is None
    assert _score_forecast_receipt(forecast, _outcome(forecast, None)) == (None, "no_numeric_actual")
    for distribution in ({"p5": 1, "p95": 3}, {"p5": 0, "p95": 4, "p10": 0, "p90": 4}):
        mismatch = _forecast(predictive_distribution=distribution)
        assert _score_forecast_receipt(mismatch, _outcome(mismatch, 3.0)) == (None, "unverified_interval")


@pytest.mark.asyncio
async def test_actual_tracker_classifies_invalid_numeric_before_any_write(monkeypatch):
    good = _forecast()
    no_actual = _forecast()
    invalid = _forecast()
    mismatch = _forecast(predictive_distribution={"p5": 1.0, "p95": 3.0})
    pairs = [(good, _outcome(good, 3.0)), (no_actual, _outcome(no_actual, None)),
             (invalid, _outcome(invalid, float("nan"))), (mismatch, _outcome(mismatch, 3.0))]
    repo = SimpleNamespace(
        list_unscored_resolved=AsyncMock(return_value=pairs),
        record_score=AsyncMock(), count_event_only_resolved=AsyncMock(return_value=1),
    )

    @asynccontextmanager
    async def fake_savepoint():
        yield

    tracker = object.__new__(ForecastTracker)
    tracker.score_repo = repo
    tracker.session = SimpleNamespace(begin_nested=fake_savepoint)
    monkeypatch.setattr(ForecastScore, "to_model", lambda self: self)
    summary = await tracker.score_resolved(limit=8)
    assert summary == {"considered": 4, "scored": 1, "skipped_no_numeric_actual": 1,
                       "skipped_unverified_interval": 1, "skipped_invalid_numeric_evidence": 1,
                       "skipped_duplicate": 0, "event_only_resolved": 1}
    repo.record_score.assert_awaited_once()
    assert repo.record_score.await_args.args[0].forecast_id == good.forecast_id
