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
        "identity_mismatch": 0,
        "duplicate_identity": 0,
        "unverified_resolution": 0,
        "invalid_probability": 0,
        "invalid_binary_outcome": 0,
        "future_resolution": 0,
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


@pytest.mark.parametrize("kind,reason", [
    ("wrong_forecast_id", "identity_mismatch"),
    ("ambiguous", "unverified_resolution"),
    ("ambiguity_note", "unverified_resolution"),
    ("blank_rule", "unverified_resolution"),
    ("unknown_auto_rule", "unverified_resolution"),
    ("numeric_only_rule", "unverified_resolution"),
    ("wrong_rule_version", "unverified_resolution"),
    ("future_resolution", "future_resolution"),
    ("horizon_disagrees", "not_fresh"),
    ("nan_probability", "invalid_probability"),
    ("infinite_probability", "invalid_probability"),
    ("out_of_bounds_probability", "invalid_probability"),
    ("boolean_probability", "invalid_probability"),
    ("invalid_binary_outcome", "invalid_binary_outcome"),
])
def test_invalid_probability_pair_cannot_become_measured_evidence(kind, reason):
    forecast, outcome = _pair(0.8, True)
    report_at = RESOLVED + timedelta(hours=1)
    if kind == "wrong_forecast_id":
        outcome = outcome.model_copy(update={"forecast_id": uuid4()})
    elif kind == "ambiguous":
        outcome = outcome.model_copy(update={"resolution_method": ResolutionMethod.AMBIGUOUS})
    elif kind == "ambiguity_note":
        outcome = outcome.model_copy(update={"ambiguity_note": "conflicting measurements"})
    elif kind == "blank_rule":
        outcome = outcome.model_copy(update={"resolution_rule_version": " "})
    elif kind == "unknown_auto_rule":
        outcome = outcome.model_copy(update={"resolution_rule_version": "rule:unknown:v1"})
    elif kind == "numeric_only_rule":
        outcome = outcome.model_copy(update={"resolution_rule_version": "rule:target_value:v1.0"})
    elif kind == "wrong_rule_version":
        outcome = outcome.model_copy(update={"resolution_rule_version": "rule:fleet_forecast_demand:v999"})
    elif kind == "future_resolution":
        outcome = outcome.model_copy(update={"resolved_at": report_at + timedelta(seconds=1)})
    elif kind == "horizon_disagrees":
        forecast = forecast.model_copy(update={"horizon": timedelta(hours=1)})
    elif kind == "nan_probability":
        forecast = forecast.model_copy(update={"probability": float("nan")})
    elif kind == "infinite_probability":
        forecast = forecast.model_copy(update={"probability": float("inf")})
    elif kind == "out_of_bounds_probability":
        forecast = forecast.model_copy(update={"probability": 1.1})
    elif kind == "boolean_probability":
        forecast = forecast.model_copy(update={"probability": True})
    elif kind == "invalid_binary_outcome":
        outcome = outcome.model_copy(update={"event_occurred": "false"})
    report = build_probability_score_report([(forecast, outcome)], now=report_at)
    assert report["resolved_count"] == 0
    assert report["sample"]["excluded"][reason] == 1
    assert sum(report["sample"]["excluded"].values()) == 1
    assert report["brier_score"] is None
    assert not report["skill_claim_allowed"]


@pytest.mark.parametrize("kind", ["identical", "conflicting_actual", "same_outcome_id"])
def test_duplicate_pairs_never_inflate_sample_threshold(kind):
    left = _pair(0.9, True)
    right = _pair(0.1, False)
    if kind == "identical":
        pairs = [left, right] * 20
    elif kind == "conflicting_actual":
        f, o = left
        pairs = [left, (f, o.model_copy(update={"outcome_id": uuid4(), "event_occurred": False}))]
    else:
        f, o = right
        pairs = [left, (f, o.model_copy(update={"outcome_id": left[1].outcome_id}))]
    # Independent clean observations remain eligible; duplicates never get
    # selected by order or by favourable score.
    pairs += [_pair(0.8, True), _pair(0.2, False)]
    report = build_probability_score_report(pairs, now=RESOLVED + timedelta(hours=1))
    assert report["resolved_count"] == 2
    assert report["sample"]["excluded"]["duplicate_identity"] == len(pairs) - 2
    assert report["brier_score"] == pytest.approx(0.04)
    assert not report["skill_claim_allowed"]


@pytest.mark.asyncio
async def test_score_route_cannot_claim_skill_from_repeated_or_unlinked_pairs():
    left, right = _pair(0.99, True), _pair(0.01, False)
    f, o = _pair(0.99, True)
    unlinked = (f, o.model_copy(update={"forecast_id": uuid4()}))
    class _Repo:
        async def list_resolved_with_forecasts(self, limit=5000):
            return [left, right] * 20 + [unlinked, _pair(0.8, True), _pair(0.2, False)]

    app.dependency_overrides[get_outcome_repo] = lambda: _Repo()
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver") as client:
            response = await client.get("/v1/forecasts/score")
    finally:
        app.dependency_overrides.pop(get_outcome_repo, None)
    assert response.status_code == 200, response.text
    report = response.json()
    assert report["resolved_count"] == 2
    assert report["sample"]["excluded"]["duplicate_identity"] == 40
    assert report["sample"]["excluded"]["identity_mismatch"] == 1
    assert report["brier_score"] == pytest.approx(0.04)
    assert report["status"] == "insufficient_data"
    assert not report["skill_claim_allowed"]
    assert not report["decision_authority"]
