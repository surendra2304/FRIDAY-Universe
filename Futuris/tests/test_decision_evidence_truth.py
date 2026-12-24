"""DecisionSupport must not invent risk, units or mitigation outcomes."""

from datetime import datetime, timedelta, timezone

import pytest

from futuris.core.decision import DecisionSupport
from futuris.core.enums import ConfidenceLevel
from futuris.core.schemas import Forecast

CHECKOUT = "service:checkout:capacity_exceedance_24h"


def _forecast(target, probability):
    as_of = datetime(2026, 8, 28, 12, tzinfo=timezone.utc)
    return Forecast(
        target=target, probability=probability, as_of=as_of,
        horizon=timedelta(hours=4), expires_at=as_of + timedelta(hours=4),
        prediction=4200.0, range_lower=3800.0, range_upper=4600.0,
        confidence=ConfidenceLevel.HIGH, model_version="synthetic-fixture",
        review_at=as_of + timedelta(hours=1),
    )


@pytest.mark.parametrize("target", [CHECKOUT, "fleet:forecasts:daily_count"])
def test_missing_probability_is_not_zero_risk(target):
    ds = DecisionSupport()
    forecast = _forecast(target, None)
    implication = ds.implications(forecast)
    assert implication.urgency == "monitor"
    assert "probability unavailable" in implication.expected_impact.lower()
    assert "0%" not in implication.expected_impact
    recommendations = ds.recommendations(forecast)
    assert [r.action_type for r in recommendations] == ["review_forecast_evidence"]
    assert "do not infer zero risk" in recommendations[0].rationale
    assert not recommendations[0].executable_commands


@pytest.mark.parametrize("probability", [0.0, 0.45, 0.85])
def test_noncheckout_target_does_not_inherit_capacity_units_or_actions(probability):
    ds = DecisionSupport()
    forecast = _forecast("fleet:forecasts:daily_count", probability)
    implication = ds.implications(forecast)
    assert implication.urgency == "monitor"
    assert f"{probability * 100:.0f}%" in implication.expected_impact
    assert "rpm" not in implication.expected_impact.lower()
    assert "capacity breach" not in implication.expected_impact.lower()
    assert implication.watch_list == []
    recommendations = ds.recommendations(forecast)
    assert [r.action_type for r in recommendations] == ["review_forecast_evidence"]


def test_checkout_high_risk_keeps_urgency_and_approval_without_imaginary_mitigation():
    ds = DecisionSupport()
    forecast = _forecast(CHECKOUT, 0.85)
    implication = ds.implications(forecast, capacity_threshold=4000.0)
    assert implication.urgency == "now"
    assert "High risk" in implication.expected_impact
    assert "200 rpm" in implication.expected_impact
    recommendations = ds.recommendations(forecast)
    assert {r.action_type for r in recommendations} == {"scale_capacity", "enable_traffic_shedding_policy"}
    assert all(r.requires_approval and not r.executable_commands for r in recommendations)
    assert all("Not estimated" in r.estimated_mitigation_effect for r in recommendations)


def test_known_zero_probability_is_not_unknown_or_safe_guarantee():
    ds = DecisionSupport()
    forecast = _forecast(CHECKOUT, 0.0)
    implication = ds.implications(forecast)
    assert "0%" in implication.expected_impact
    assert "not a verified safe operating envelope" in implication.expected_impact
    recommendations = ds.recommendations(forecast)
    assert [r.action_type for r in recommendations] == ["continue_monitoring"]
    assert "safe operational envelope" not in recommendations[0].rationale


def test_checkout_moderate_probability_does_not_claim_instant_scaling():
    recs = DecisionSupport().recommendations(_forecast(CHECKOUT, 0.45))
    assert [r.action_type for r in recs] == ["prepare_warm_standby"]
    assert recs[0].requires_approval
    assert "Not estimated" in recs[0].estimated_mitigation_effect
