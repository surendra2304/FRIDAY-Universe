"""Stage 5 forecast scoring tests: Brier, buckets, baseline and honesty.

These pin the probability-scoring contract on a throwaway in-memory set of
domain objects (no database required for the pure report), plus one route
contract test for ``GET /v1/forecasts/score``:

* Brier score, calibration buckets and skill against a base-rate baseline are
  computed from hand-verifiable pairs;
* below the minimum sample the report says plainly that the sample is too
  small to claim skill, even though the measured Brier value is shown;
* a full-size single-class sample withholds the skill claim because its
  base-rate baseline is degenerate;
* synthetic/backtest rows, legacy mismatched resolution rules, unfresh rows
  and outcomes with no binary event or probability are excluded and counted,
  never filled in or invented;
* the fleet demand rule stores the real exceedance event against the target's
  declared threshold and defers when the expiry day is incomplete.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest

from futuris.api.app import app
from futuris.api.deps import get_outcome_repo
from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.resolution import (
    FleetForecastDemandResolutionRuleV1,
    ResolutionNotReadyError,
)
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import (
    STAGE5_SAMPLE_END_UTC,
    STAGE5_SAMPLE_START_UTC,
    build_probability_score_report,
)

AS_OF = datetime(2026, 12, 1, 0, 0, tzinfo=UTC)
EXPIRES = AS_OF + timedelta(hours=24)
RESOLVED = EXPIRES + timedelta(hours=1)
FLEET_TARGET = "friday:fleet:forecast_demand_24h"
FLEET_RULE = "rule:fleet_forecast_demand:v1.1"


def _pair(
    probability: float | None,
    event: bool | None,
    *,
    target: str = FLEET_TARGET,
    rule: str = FLEET_RULE,
    evidence: EvidenceClass = EvidenceClass.LIVE,
    as_of: datetime = AS_OF,
    expires_at: datetime = EXPIRES,
    resolved_at: datetime = RESOLVED,
) -> tuple[Forecast, Outcome]:
    forecast = Forecast(
        target=target,
        as_of=as_of,
        horizon=expires_at - as_of,
        expires_at=expires_at,
        prediction=300.0,
        range_lower=250.0,
        range_upper=350.0,
        probability=probability,
        confidence=ConfidenceLevel.MEDIUM,
        model_version="test@v1",
        review_at=expires_at,
        evidence_class=evidence,
        evidence_source="stage5 test fixture",
    )
    outcome = Outcome(
        outcome_id=uuid4(),
        forecast_id=forecast.forecast_id,
        observed_value=310.0,
        event_occurred=event,
        resolved_at=resolved_at,
        resolution_method=ResolutionMethod.AUTOMATIC,
        resolution_rule_version=rule,
    )
    return forecast, outcome


def test_brier_buckets_and_baseline_are_hand_computed() -> None:
    pairs = [
        _pair(0.8, True),
        _pair(0.2, False),
        _pair(0.9, True),
        _pair(0.1, False),
    ]
    report = build_probability_score_report(pairs)

    # (0.8-1)^2 + (0.2-0)^2 + (0.9-1)^2 + (0.1-0)^2 = 0.10 -> Brier 0.025.
    assert report["resolved_count"] == 4
    assert report["brier_score"] == pytest.approx(0.025)
    assert report["brier_baseline"]["base_rate"] == pytest.approx(0.5)
    assert report["brier_baseline"]["base_rate_brier_score"] == pytest.approx(0.25)
    assert report["brier_baseline"]["coin_flip_brier_score"] == pytest.approx(0.25)
    assert report["brier_baseline"]["brier_skill_vs_base_rate"] == pytest.approx(0.9)
    assert report["ece"] == pytest.approx(0.15)

    non_empty = [b for b in report["calibration_buckets"] if b["n"] > 0]
    assert len(non_empty) == 4
    for bucket in non_empty:
        assert bucket["n"] == 1
        assert bucket["observed_rate"] in (0.0, 1.0)
    empty = [b for b in report["calibration_buckets"] if b["n"] == 0]
    assert len(empty) == 6
    assert all(b["mean_predicted"] is None for b in empty)

    # Four is below the minimum 30: the score is shown but no skill is claimed.
    assert report["status"] == "insufficient_data"
    assert report["sample_too_small"] is True
    assert report["skill_claim_allowed"] is False
    assert report["skill_verdict"] == "insufficient_data"
    assert "too small to claim skill" in report["sample_note"]
    assert report["decision_authority"] is False
    assert report["prediction_is_not_authorization"] is True


def test_single_class_full_sample_withholds_skill_claim() -> None:
    pairs = [_pair(0.9, False) for _ in range(30)]
    report = build_probability_score_report(pairs)

    assert report["resolved_count"] == 30
    assert report["brier_score"] == pytest.approx(0.81)
    assert report["brier_baseline"]["base_rate"] == 0.0
    assert report["brier_baseline"]["base_rate_brier_score"] == 0.0
    assert report["brier_baseline"]["brier_skill_vs_base_rate"] is None
    assert report["single_class_outcomes"] is True
    assert report["sample_too_small"] is False
    assert report["skill_claim_allowed"] is False
    assert report["skill_verdict"] == "withheld_single_class_outcomes"
    assert "no skill claim is made" in report["sample_note"]


def test_enough_two_class_samples_compare_to_base_rate_without_authority() -> None:
    pairs = [_pair(0.9, True) for _ in range(20)] + [
        _pair(0.1, False) for _ in range(20)
    ]
    report = build_probability_score_report(pairs)

    assert report["resolved_count"] == 40
    assert report["brier_score"] == pytest.approx(0.01)
    assert report["brier_baseline"]["base_rate"] == pytest.approx(0.5)
    assert report["brier_baseline"]["base_rate_brier_score"] == pytest.approx(0.25)
    assert report["brier_baseline"]["brier_skill_vs_base_rate"] == pytest.approx(0.96)
    assert report["status"] == "measured"
    assert report["sample_too_small"] is False
    assert report["single_class_outcomes"] is False
    assert report["skill_claim_allowed"] is True
    assert report["skill_verdict"] == "better_than_base_rate"
    assert report["decision_authority"] is False
    assert report["prediction_is_not_authorization"] is True


def test_exclusions_are_counted_and_no_outcomes_are_invented() -> None:
    pairs = [
        # Outside the predeclared window.
        _pair(0.8, True, resolved_at=datetime(2026, 11, 1, tzinfo=UTC)),
        # Demo/synthetic evidence is not the live record.
        _pair(0.8, True, evidence=EvidenceClass.SYNTHETIC),
        # Legacy wrong-target rule: fleet resolved by the capacity rule.
        _pair(
            0.8,
            False,
            target=FLEET_TARGET,
            rule="rule:capacity_exceedance:v1.0",
        ),
        # Real numeric-only fleet outcome: no binary event, must not be filled.
        _pair(0.8, None),
        # Probability absent.
        _pair(None, True),
        # Resolved before the horizon ended: not a fresh matured forecast.
        _pair(0.8, True, resolved_at=EXPIRES - timedelta(minutes=1)),
    ]
    report = build_probability_score_report(pairs)

    assert report["resolved_count"] == 0
    assert report["status"] == "insufficient_data"
    assert report["brier_score"] is None
    assert report["calibration_buckets"] == []
    assert report["skill_claim_allowed"] is False
    assert "too small to claim skill" in report["sample_note"]
    assert report["sample"]["excluded"] == {
        "outside_timeframe": 1,
        "not_live_evidence": 1,
        "not_fresh": 1,
        "rule_target_mismatch": 1,
        "missing_probability": 1,
        "missing_binary_outcome": 1,
    }


def test_fleet_rule_records_real_event_and_defers_missing_day() -> None:
    rule = FleetForecastDemandResolutionRuleV1()
    forecast, _ = _pair(0.8, None)
    counts = lambda value: __import__("pandas").DataFrame(  # noqa: E731
        [{"timestamp": datetime(2026, 12, 2, tzinfo=UTC), "value": value}]
    )

    high = rule.resolve(forecast, counts(322.0))
    low = rule.resolve(forecast, counts(100.0))
    assert high.observed_value == pytest.approx(322.0)
    assert high.event_occurred is True
    assert low.observed_value == pytest.approx(100.0)
    assert low.event_occurred is False

    with pytest.raises(ResolutionNotReadyError, match="not complete yet"):
        rule.resolve(forecast, counts(322.0).iloc[0:0])


@pytest.mark.asyncio
async def test_score_route_exposes_report() -> None:
    class _Repo:
        async def list_resolved_with_forecasts(self, limit: int = 5000):
            return [_pair(0.8, True), _pair(0.2, False)]

    app.dependency_overrides[get_outcome_repo] = lambda: _Repo()
    try:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            response = await client.get("/v1/forecasts/score")
    finally:
        app.dependency_overrides.pop(get_outcome_repo, None)

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["resolved_count"] == 2
    assert body["brier_score"] == pytest.approx(0.04)
    assert body["sample"]["predeclared"] is True
    assert body["sample"]["timeframe_start_utc"] == STAGE5_SAMPLE_START_UTC.isoformat()
    assert body["sample"]["timeframe_end_utc"] == STAGE5_SAMPLE_END_UTC.isoformat()
    assert body["skill_claim_allowed"] is False
    assert body["decision_authority"] is False
    assert "too small to claim skill" in body["sample_note"]
