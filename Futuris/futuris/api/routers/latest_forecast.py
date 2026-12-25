"""Read-only latest stored Futuris forecast, resolved outcome and exact evaluation.

No forecasting pipeline, scoring sweep, resolution or write operation belongs
on this read path. Select only the requested projection and at most one row.
"""
from __future__ import annotations

import asyncio
import math
import time
from weakref import WeakSet
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from futuris.storage import db as storage_db
from futuris.core.enums import EvidenceClass, ForecastStatus, ResolutionMethod
from futuris.services.forecast_tracker import (
    _resolution_rule_matches_target,
    derive_nominal_level_from_distribution,
)
from futuris.storage.models import ForecastModel, ForecastScoreModel, OutcomeModel

# The FRIDAY router mounts this subrouter with its strict verify_private_friday_read_auth
# dependency. Do not expose it directly as an anonymous app router.
latest_forecast_router = APIRouter()
_READ_TIMEOUT_SECONDS = 5.0
# Normally one read per process. After one stale driver call, allow exactly
# one replacement without cancelling either pooled checkout. Never create a
# third task while both are blocked.
_READ_MAX_AGE_SECONDS = 15.0
_inflight: asyncio.Task[LatestForecastReadResponse] | None = None
_inflight_selection: bool | None = None
_inflight_started = 0.0
_detached_inflight: asyncio.Task[LatestForecastReadResponse] | None = None
_abandoned_reads: WeakSet[asyncio.Task] = WeakSet()


class StoredForecastRead(BaseModel):
    forecast_id: UUID
    target: str
    as_of: datetime
    expires_at: datetime
    horizon_seconds: float | None
    prediction: float | None
    range_lower: float | None
    range_upper: float | None
    probability: float | None
    confidence: str
    model_version: str
    status: Literal["active", "resolved", "expired"]
    # Current time relative to the horizon, independent of stored lifecycle.
    horizon_status: Literal["within_horizon", "past_horizon", "inconsistent"]
    evidence_class: str
    evidence_source: str | None
    evidence_class_recorded: bool
    data_status: Literal["recorded", "inconsistent"]


class ResolutionRead(BaseModel):
    status: Literal["recorded", "pending", "unresolved", "missing", "not_applicable", "inconsistent"]
    outcome_id: UUID | None = None
    forecast_id: UUID | None = None
    resolved_at: datetime | None = None
    observed_value: float | None = None
    event_occurred: bool | None = None
    resolution_method: str | None = None
    resolution_rule_version: str | None = None
    reason: str | None = None


class EvaluationRead(BaseModel):
    status: Literal["recorded", "not_evaluated", "not_applicable", "inconsistent"]
    score_id: UUID | None = None
    forecast_id: UUID | None = None
    scored_at: datetime | None = None
    abs_error: float | None = None
    signed_error: float | None = None
    pct_error: float | None = None
    interval_hit: bool | None = None
    interval_width: float | None = None
    winkler: float | None = None
    nominal_level: float | None = None
    nominal_level_source: str | None = None
    evidence_class: str | None = None
    reason: str | None = None


class LatestForecastReadResponse(BaseModel):
    status: Literal["found", "no_completed_forecast"]
    selection: Literal["latest_produced_by_as_of", "latest_resolved_by_as_of"]
    forecast: StoredForecastRead | None
    resolution: ResolutionRead
    evaluation: EvaluationRead
    prediction_is_not_authorization: Literal[True] = True
    executable_commands: list[str] = Field(default_factory=list)


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def _evidence_class(value: Any) -> tuple[str, bool]:
    valid = {e.value for e in EvidenceClass}
    if value in valid:
        return value, True
    # Match the existing conservative contract for unlabelled legacy rows.
    return EvidenceClass.SYNTHETIC.value, False


def _statement(resolved_only: bool):
    statuses = [ForecastStatus.RESOLVED.value] if resolved_only else [
        ForecastStatus.ACTIVE.value, ForecastStatus.RESOLVED.value, ForecastStatus.EXPIRED.value
    ]
    f, o, s = ForecastModel, OutcomeModel, ForecastScoreModel
    # Column-only projection avoids loading relationship evidence blobs or
    # private source paths; unique outcome/score FK joins pair the exact ID.
    return (
        select(
            f.forecast_id, f.target, f.as_of, f.expires_at, f.horizon, f.prediction,
            f.range_lower, f.range_upper, f.probability, f.confidence, f.model_version,
            f.status, f.evidence_class, f.evidence_source, f.predictive_distribution,
            o.outcome_id, o.forecast_id.label("outcome_forecast_id"), o.resolved_at,
            o.observed_value, o.event_occurred, o.resolution_method, o.resolution_rule_version,
            s.score_id, s.forecast_id.label("score_forecast_id"),
            s.target.label("score_target"), s.model_version.label("score_model_version"),
            s.as_of.label("score_as_of"), s.prediction.label("score_prediction"),
            s.range_lower.label("score_range_lower"), s.range_upper.label("score_range_upper"),
            s.horizon_seconds.label("score_horizon_seconds"), s.expires_at.label("score_expires_at"),
            s.confidence.label("score_confidence"),
            s.observed_value.label("score_observed_value"),
            s.resolved_at.label("score_resolved_at"), s.scored_at,
            s.abs_error, s.signed_error, s.pct_error, s.interval_hit, s.interval_width, s.winkler,
            s.nominal_level, s.nominal_level_source,
            s.evidence_class.label("score_evidence_class"),
        )
        .select_from(f)
        .outerjoin(o, o.forecast_id == f.forecast_id)
        .outerjoin(s, s.forecast_id == f.forecast_id)
        .where(f.status.in_(statuses))
        .order_by(f.as_of.desc(), f.forecast_id.desc())
        .limit(1)
    )


def _utc(value: Any) -> datetime | None:
    if not isinstance(value, datetime):
        return None
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _response(row: Any, resolved_only: bool, *, now: datetime | None = None) -> LatestForecastReadResponse:
    selection = "latest_resolved_by_as_of" if resolved_only else "latest_produced_by_as_of"
    if row is None:
        return LatestForecastReadResponse(
            status="no_completed_forecast", selection=selection, forecast=None,
            resolution=ResolutionRead(status="not_applicable", reason="No matching stored forecast."),
            evaluation=EvaluationRead(status="not_applicable", reason="No matching stored forecast."),
        )

    current = _utc(now) if now is not None else _now_utc()
    issued = _utc(row["as_of"])
    expiry = _utc(row["expires_at"])
    resolved_stamp = _utc(row["resolved_at"])
    scored_stamp = _utc(row["scored_at"])
    prediction, lower, upper = (_number(row[k]) for k in ("prediction", "range_lower", "range_upper"))
    probability = _number(row["probability"])
    horizon = row["horizon"]
    seconds = _number(horizon.total_seconds()) if hasattr(horizon, "total_seconds") else None
    timing_valid = (
        issued is not None and expiry is not None and current is not None
        and issued <= current and issued < expiry
        and seconds is not None and seconds > 0
        and math.isclose(seconds, (expiry - issued).total_seconds(), rel_tol=0.0, abs_tol=1e-6)
    )
    # Lifecycle expiry is defined by now >= expires_at. Preserve the stored
    # status, but never describe a lagging active row as a current horizon.
    # An early RESOLVED outcome can be valid (e.g. an observed event), whereas
    # an EXPIRED row before its deadline contradicts the expiry rule.
    if not timing_valid or (row["status"] == ForecastStatus.EXPIRED.value and current < expiry):
        horizon_status = "inconsistent"
    elif current >= expiry:
        horizon_status = "past_horizon"
    else:
        horizon_status = "within_horizon"
    valid = (
        timing_valid and horizon_status != "inconsistent"
        and prediction is not None and lower is not None and upper is not None
        and lower <= prediction <= upper
        and (row["probability"] is None or (probability is not None and 0.0 <= probability <= 1.0))
    )
    if probability is not None and not 0.0 <= probability <= 1.0:
        probability = None
    evidence, evidence_recorded = _evidence_class(row["evidence_class"])
    forecast = StoredForecastRead(
        forecast_id=row["forecast_id"], target=row["target"], as_of=issued or row["as_of"],
        expires_at=expiry or row["expires_at"], horizon_seconds=seconds, prediction=prediction,
        range_lower=lower, range_upper=upper, probability=probability,
        confidence=row["confidence"], model_version=row["model_version"], status=row["status"],
        horizon_status=horizon_status, evidence_class=evidence, evidence_source=row["evidence_source"],
        evidence_class_recorded=evidence_recorded, data_status="recorded" if valid else "inconsistent",
    )

    outcome_exists = row["outcome_id"] is not None
    score_exists = row["score_id"] is not None
    observed = _number(row["observed_value"])
    if forecast.status != ForecastStatus.RESOLVED.value:
        if outcome_exists:
            resolution = ResolutionRead(status="inconsistent",
                                        reason="Outcome exists for a non-resolved forecast.")
        elif horizon_status == "inconsistent":
            resolution = ResolutionRead(status="inconsistent",
                                        reason="Stored forecast timing or expiry status is inconsistent.")
        elif forecast.status == "active" and horizon_status == "within_horizon":
            resolution = ResolutionRead(status="pending", reason="No resolved outcome is stored.")
        elif forecast.status == "active":
            resolution = ResolutionRead(status="unresolved",
                                        reason="Forecast horizon ended while the stored lifecycle remains active; no outcome is recorded.")
        else:
            resolution = ResolutionRead(status="unresolved", reason="No resolved outcome is stored.")
    elif not outcome_exists:
        resolution = ResolutionRead(status="missing",
                                    reason="Forecast is marked resolved but no outcome row exists.")
    elif (
        row["outcome_forecast_id"] != forecast.forecast_id
        or (row["observed_value"] is not None and observed is None)
        or resolved_stamp is None or issued is None or current is None
        or not issued <= resolved_stamp <= current
        or row["resolution_method"] not in {method.value for method in ResolutionMethod}
        or not isinstance(row["resolution_rule_version"], str)
        or not row["resolution_rule_version"].strip()
        or len(row["resolution_rule_version"]) > 64
        # Known target-specific rules cannot certify ground truth for another
        # forecast, even when every copied score field agrees numerically.
        or not _resolution_rule_matches_target(row["resolution_rule_version"], forecast.target)
        or (observed is None and row["event_occurred"] is None
            and row["resolution_method"] != ResolutionMethod.AMBIGUOUS.value)
    ):
        resolution = ResolutionRead(status="inconsistent",
                                    reason="Outcome identity, chronology, actual or resolution provenance is inconsistent.")
    else:
        resolution = ResolutionRead(
            status="recorded", outcome_id=row["outcome_id"], forecast_id=forecast.forecast_id,
            resolved_at=resolved_stamp, observed_value=observed,
            event_occurred=row["event_occurred"], resolution_method=row["resolution_method"],
            resolution_rule_version=row["resolution_rule_version"],
            reason="No numeric actual is recorded." if observed is None else None,
        )

    if resolution.status != "recorded":
        evaluation = EvaluationRead(
            status="inconsistent" if score_exists else "not_evaluated",
            reason="A consistent resolved outcome is required for evaluation.",
        )
    elif observed is None or resolution.resolution_method == ResolutionMethod.AMBIGUOUS.value:
        evaluation = EvaluationRead(
            status="inconsistent" if score_exists else "not_applicable",
            reason="The numeric forecast score tracker does not score event-only or ambiguous outcomes.",
        )
    elif not score_exists:
        evaluation = EvaluationRead(status="not_evaluated", reason="No persisted score row for this forecast.")
    else:
        # An old or malformed score cannot be represented as the evaluation
        # of a changed forecast/outcome just because a foreign key matches.
        score_evidence, score_evidence_recorded = _evidence_class(row["score_evidence_class"])
        required_metrics = [_number(row[key]) for key in ("abs_error", "signed_error", "interval_width", "winkler")]
        pct_error = _number(row["pct_error"])
        nominal_level = _number(row["nominal_level"])
        nominal_source = row["nominal_level_source"]
        distribution = row["predictive_distribution"]
        expected_nominal = (
            derive_nominal_level_from_distribution(distribution, lower, upper)
            if valid else None
        )
        expected_winkler = None
        if valid and nominal_level is not None and 0.0 < nominal_level < 1.0:
            overshoot = max(lower - observed, observed - upper, 0.0)
            expected_winkler = _number((upper - lower) + 2.0 * overshoot / (1.0 - nominal_level))
        consistent = (
            valid and evidence_recorded and score_evidence_recorded
            and row["score_forecast_id"] == forecast.forecast_id
            and scored_stamp is not None and resolved_stamp is not None and current is not None
            and resolved_stamp <= scored_stamp <= current
            and expected_nominal is not None and nominal_level is not None
            and math.isclose(nominal_level, expected_nominal[0], abs_tol=1e-8)
            and nominal_source == expected_nominal[1]
            and expected_winkler is not None
            and row["score_target"] == forecast.target and row["score_model_version"] == forecast.model_version
            and _utc(row["score_as_of"]) == issued and _utc(row["score_resolved_at"]) == resolved_stamp
            and _utc(row["score_expires_at"]) == expiry
            and row["score_confidence"] == forecast.confidence and score_evidence == evidence
            and _number(row["score_horizon_seconds"]) == seconds
            and _number(row["score_prediction"]) == prediction
            and _number(row["score_range_lower"]) == lower and _number(row["score_range_upper"]) == upper
            and _number(row["score_observed_value"]) == observed
            and all(value is not None for value in required_metrics)
            and required_metrics[0] >= 0 and required_metrics[2] >= 0 and required_metrics[3] >= 0
            and math.isclose(required_metrics[1], observed - prediction, abs_tol=1e-8)
            and math.isclose(required_metrics[0], abs(observed - prediction), abs_tol=1e-8)
            and math.isclose(required_metrics[2], upper - lower, abs_tol=1e-8)
            and math.isclose(required_metrics[3], expected_winkler, abs_tol=1e-8)
            and row["interval_hit"] is not None and row["interval_hit"] == (lower <= observed <= upper)
            and (
                (observed == 0 and row["pct_error"] is None)
                or (observed != 0 and pct_error is not None and math.isclose(
                    pct_error, abs(observed - prediction) / abs(observed) * 100.0, abs_tol=1e-8
                ))
            )
        )
        if consistent:
            evaluation = EvaluationRead(
                status="recorded", score_id=row["score_id"], forecast_id=forecast.forecast_id,
                scored_at=scored_stamp, abs_error=required_metrics[0],
                signed_error=required_metrics[1], pct_error=pct_error,
                interval_hit=row["interval_hit"], interval_width=required_metrics[2],
                winkler=required_metrics[3], nominal_level=nominal_level,
                nominal_level_source=nominal_source, evidence_class=score_evidence,
            )
        else:
            evaluation = EvaluationRead(status="inconsistent",
                                        reason="Persisted score does not match the exact forecast/outcome or has invalid evidence.")
    return LatestForecastReadResponse(status="found", selection=selection, forecast=forecast,
                                      resolution=resolution, evaluation=evaluation)


async def _read_stored(resolved_only: bool) -> LatestForecastReadResponse:
    # This task owns its session; request teardown cannot close it early.
    async with storage_db.async_session_factory() as session:
        result = await session.execute(_statement(resolved_only))
        row = result.mappings().one_or_none()
        return _response(row, resolved_only)


def _read_done(task: asyncio.Task[LatestForecastReadResponse]) -> None:
    global _inflight, _inflight_selection, _inflight_started, _detached_inflight
    # Consume errors even when the last waiter has already left.
    if not task.cancelled():
        task.exception()
    if _inflight is task:
        _inflight = None
        _inflight_selection = None
        _inflight_started = 0.0
    if _detached_inflight is task:
        _detached_inflight = None


def _unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail={
        "code": "storage_unavailable", "message": "Stored forecast results could not be read.",
        "retryable": True, "forecast_created": False,
    })


@latest_forecast_router.get(
    "/forecasts/latest", response_model=LatestForecastReadResponse,
    summary="Read latest stored produced forecast and its exact outcome/evaluation",
)
async def read_latest_forecast(
    resolved_only: bool = Query(False),
) -> LatestForecastReadResponse:
    """Bound the response wait without cancelling a pooled connection checkout."""
    global _inflight, _inflight_selection, _inflight_started, _detached_inflight
    # No await between checking and setting. One detached stale checkout may
    # continue, and at most one newer task can recover after connectivity returns.
    if _detached_inflight is not None and _detached_inflight.done():
        _detached_inflight = None
    if _inflight is not None and not _inflight.done():
        if _inflight.get_loop() is not asyncio.get_running_loop():
            raise _unavailable()
        if (
            _detached_inflight is None and _READ_MAX_AGE_SECONDS > 0
            and time.monotonic() - _inflight_started >= _READ_MAX_AGE_SECONDS
        ):
            _abandoned_reads.add(_inflight)
            _detached_inflight = _inflight
            _inflight = None
            _inflight_selection = None
            _inflight_started = 0.0
    if _inflight is None or _inflight.done():
        _inflight = asyncio.create_task(_read_stored(resolved_only))
        _inflight_selection = resolved_only
        _inflight_started = time.monotonic()
        _inflight.add_done_callback(_read_done)
    elif _inflight_selection != resolved_only:
        raise _unavailable()
    task = _inflight
    # Capture the task's own start before waiting: its done callback resets
    # the global slot and a subsequent request may already own that slot.
    started = _inflight_started
    # asyncio.wait does NOT cancel pending tasks on timeout or waiter
    # cancellation; cancelling SQLAlchemy checkout previously lost slots.
    done, _ = await asyncio.wait({task}, timeout=_READ_TIMEOUT_SECONDS)
    if (not done or task in _abandoned_reads
            or (_READ_MAX_AGE_SECONDS > 0
                and time.monotonic() - started >= _READ_MAX_AGE_SECONDS)):
        # Joining a still-pending SELECT before the age ceiling does not
        # make its eventual completion fresh. Never publish an old receipt,
        # including when another stalled checkout occupies the detached slot.
        raise _unavailable()
    try:
        return task.result()
    except Exception:
        # A malformed stored row or unavailable driver is not a forecast
        # generation request and must not leak SQL, credentials or raw data.
        raise _unavailable() from None
