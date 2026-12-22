"""Live forecast-vs-actual tracker (TASK-FUT-006).

Futuris already *stores* every forecast it issues (the ``forecasts`` table,
written by ``ForecastRepository.create`` on every issuance path) and the
calibration sweep already *resolves* expired forecasts into the ``outcomes``
table. What was missing is the scoring layer in between: nobody compared
the stored prediction with the landed actual, so ``/v1/futuris/accuracy``
could only ever answer ``insufficient_data`` and interval calibration was
never measured on live forecasts at all. This module is that layer -- the
live, ongoing counterpart to TASK-FUT-004's offline walk-forward harness.

What it does:

* :func:`score_forecast` -- pure per-forecast scoring: signed/absolute
  error, interval hit, interval width, and the Winkler interval score,
  against the interval's *nominal level* (see :func:`derive_nominal_level`).
* :class:`ForecastTracker` -- the ongoing store. ``score_resolved`` sweeps
  every resolved forecast that has a numeric actual and no score row yet
  and persists one ``forecast_scores`` row per forecast (issuance snapshot
  + measured error). ``calibration_report`` aggregates the store into the
  rolling calibration picture: MAE/RMSE, empirical coverage vs the nominal
  level, mean width, mean Winkler -- overall, per nominal level, per
  target, and per evidence class.

Shared schema with TASK-FUT-004 (one scoring language, no duplication):
the nominal level is 0.90 (the production adapters emit nominal-90%
intervals, ``z = 1.645`` in ``BaseStatsForecastAdapter._build_prediction``),
metric keys match the harness scorecard (``mae``, ``rmse``,
``coverage_90``, ``coverage_gap_vs_nominal``, ``mean_interval_width``,
``winkler_90``), aggregates are computed with the shared
``futuris.evaluation.metrics`` functions, and the Winkler definition is
identical (``alpha = 1 - level``; overshoot penalised by ``2/alpha``).

Honesty rules (the FUT-002/003/004 standard):

* A forecast whose outcome has no numeric ``observed_value`` (event-only
  resolutions) is *not scorable*: it is counted as skipped, never scored
  as zero error, and never given a substituted actual.
* A forecast with no outcome yet is simply absent from the store -- the
  tracker never invents actuals.
* The calibration report calls itself ``insufficient_data`` with null
  metrics below :data:`MIN_REPORT_SAMPLES` scored forecasts; the count is
  always reported, so a small sample can never masquerade as a verdict.
* Provenance is never blended silently: every score row snapshots the
  forecast's ``evidence_class`` and the report breaks aggregates down by
  it, so synthetic/demo forecasts cannot inflate the live record.
"""

from __future__ import annotations

import fnmatch
import math
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from futuris.core.enums import EvidenceClass
from futuris.core.schemas import Forecast, Outcome
from futuris.evaluation.metrics import interval_coverage, interval_width, mae, rmse
from futuris.storage.models import ForecastScoreModel
from futuris.storage.score_repository import ForecastScoreRepository

#: Nominal level of the prediction intervals the production adapters emit
#: (z = 1.645 in ``BaseStatsForecastAdapter._build_prediction``). Shared
#: with TASK-FUT-004's offline harness (``NOMINAL_COVERAGE`` there).
DEFAULT_NOMINAL_LEVEL = 0.90

#: Minimum scored forecasts before the calibration report will call itself
#: "measured". Below this it reports ``insufficient_data`` and null metrics.
MIN_REPORT_SAMPLES = 30

#: Rolling window (days) for the hit-rate on the status surface: the share
#: of scored forecasts whose actual landed inside the interval, over the
#: most recent window, not over all time.
ROLLING_HIT_RATE_WINDOW_DAYS = 30

#: Maximum score rows the rolling hit-rate reads. The status surface is a
#: liveness endpoint the mesh polls constantly, so the query is bounded:
#: the newest rows are the window, and the window is what the hit-rate is.
ROLLING_HIT_RATE_ROW_LIMIT = 1000

#: |empirical coverage - nominal level| within this band reads "calibrated".
CALIBRATION_TOLERANCE = 0.05

TRACKER_VERSION = "fut006-forecast-tracker/1.0"

#: Stage 5 predeclared probability-scoring sample. The window and inclusion
#: rules are fixed here before the score is read, so a thin sample cannot be
#: presented as a skill claim after the fact.
STAGE5_SAMPLE_NAME = "stage5-predeclared-probability-score-v1"
STAGE5_SAMPLE_START_UTC = datetime(2026, 11, 21, 0, 0, tzinfo=UTC)
STAGE5_SAMPLE_END_UTC = datetime(2026, 12, 22, 0, 0, tzinfo=UTC)
STAGE5_MIN_SAMPLES = MIN_REPORT_SAMPLES

#: Percentile pairs in ``Forecast.predictive_distribution`` that pin the
#: nominal level of the stored range, widest (most standard) first.
_PERCENTILE_PAIRS: tuple[tuple[str, str, float], ...] = (
    ("p5", "p95", 0.90),
    ("p10", "p90", 0.80),
    ("p25", "p75", 0.50),
)


def derive_nominal_level(forecast: Forecast) -> tuple[float, str]:
    """Nominal level of a stored forecast's interval, with its source.

    The stored ``range_lower``/``range_upper`` carry no level column, so the
    level is recovered from the forecast's own predictive distribution when
    it records the percentile pair the range was built from (p5/p95 ->
    0.90, p10/p90 -> 0.80, p25/p75 -> 0.50). Otherwise the production
    adapters' documented nominal level (0.90) applies. The source is
    returned alongside and persisted on every score row, so an assumed
    level is always labelled as assumed -- never silently treated as
    recorded fact.
    """
    dist = forecast.predictive_distribution or {}
    for lower_key, upper_key, level in _PERCENTILE_PAIRS:
        if lower_key in dist and upper_key in dist:
            return level, f"predictive_distribution:{lower_key}/{upper_key}"
    return DEFAULT_NOMINAL_LEVEL, "adapter_default"


def winkler_score(actual: float, lower: float, upper: float, level: float) -> float:
    """Winkler interval score for one observation (lower is better).

    Same definition as TASK-FUT-004's harness: the interval width, plus
    ``2/alpha`` times the overshoot when the actual falls outside the
    interval, with ``alpha = 1 - level``.
    """
    alpha = 1.0 - level
    width = upper - lower
    if actual < lower:
        return width + (2.0 / alpha) * (lower - actual)
    if actual > upper:
        return width + (2.0 / alpha) * (actual - upper)
    return width


@dataclass(frozen=True)
class ForecastScore:
    """One scored forecast: the issuance snapshot plus the measured error."""

    forecast_id: UUID
    target: str
    model_version: str
    evidence_class: str
    confidence: str
    as_of: datetime
    horizon_seconds: float
    expires_at: datetime
    prediction: float
    range_lower: float
    range_upper: float
    nominal_level: float
    nominal_level_source: str
    observed_value: float
    resolved_at: datetime
    signed_error: float
    abs_error: float
    pct_error: float | None
    interval_hit: bool
    interval_width: float
    winkler: float
    scored_at: datetime

    def to_model(self) -> ForecastScoreModel:
        return ForecastScoreModel(
            score_id=uuid4(),
            forecast_id=self.forecast_id,
            target=self.target,
            model_version=self.model_version,
            evidence_class=self.evidence_class,
            confidence=self.confidence,
            as_of=self.as_of,
            horizon_seconds=self.horizon_seconds,
            expires_at=self.expires_at,
            prediction=self.prediction,
            range_lower=self.range_lower,
            range_upper=self.range_upper,
            nominal_level=self.nominal_level,
            nominal_level_source=self.nominal_level_source,
            observed_value=self.observed_value,
            resolved_at=self.resolved_at,
            signed_error=self.signed_error,
            abs_error=self.abs_error,
            pct_error=self.pct_error,
            interval_hit=self.interval_hit,
            interval_width=self.interval_width,
            winkler=self.winkler,
            scored_at=self.scored_at,
        )


def score_forecast(
    forecast: Forecast, outcome: Outcome, *, scored_at: datetime | None = None
) -> ForecastScore | None:
    """Score one resolved forecast against its landed actual.

    Returns ``None`` when the outcome carries no numeric observed value
    (event-only resolution): such a forecast is not scorable as a numeric
    forecast-vs-actual pair, and the caller counts it as skipped rather
    than recording a fabricated zero error.
    """
    if outcome.observed_value is None:
        return None
    level, level_source = derive_nominal_level(forecast)
    observed = float(outcome.observed_value)
    signed = observed - forecast.prediction
    abs_err = abs(signed)
    pct = (abs_err / abs(observed) * 100.0) if observed != 0 else None
    return ForecastScore(
        forecast_id=forecast.forecast_id,
        target=forecast.target,
        model_version=forecast.model_version,
        evidence_class=forecast.evidence_class.value,
        confidence=forecast.confidence.value,
        as_of=forecast.as_of,
        horizon_seconds=forecast.horizon.total_seconds(),
        expires_at=forecast.expires_at,
        prediction=forecast.prediction,
        range_lower=forecast.range_lower,
        range_upper=forecast.range_upper,
        nominal_level=level,
        nominal_level_source=level_source,
        observed_value=observed,
        resolved_at=outcome.resolved_at,
        signed_error=signed,
        abs_error=abs_err,
        pct_error=pct,
        interval_hit=forecast.range_lower <= observed <= forecast.range_upper,
        interval_width=forecast.range_upper - forecast.range_lower,
        winkler=winkler_score(
            observed, forecast.range_lower, forecast.range_upper, level
        ),
        scored_at=scored_at or datetime.now(UTC),
    )


def _ensure_utc(dt: datetime) -> datetime:
    """Normalise a stored timestamp to aware UTC (SQLite returns naive)."""
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)


def _resolution_rule_matches_target(rule_version: str, target: str) -> bool:
    """Reject outcomes resolved by a rule that does not apply to the target.

    TASK-FUT-043 replaced the old fleet outcomes that the capacity rule had
    written. Those legacy rows are still in the store; they are not valid
    ground truth for the fleet target and must not enter a score sample.
    """
    version = (rule_version or "").strip()
    if version.startswith("rule:capacity_exceedance:"):
        return fnmatch.fnmatchcase(target, "service:*:capacity_exceedance_*")
    if version.startswith("rule:fleet_forecast_demand:"):
        return target == "friday:fleet:forecast_demand_24h"
    if version.startswith("rule:intelx_topic_volume:"):
        return target == "vyralx:trends:topic_volume_24h"
    return True


def build_probability_score_report(
    pairs: list[tuple[Forecast, Outcome]],
    *,
    sample_start: datetime = STAGE5_SAMPLE_START_UTC,
    sample_end: datetime = STAGE5_SAMPLE_END_UTC,
    min_samples: int = STAGE5_MIN_SAMPLES,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Score binary probability forecasts with Brier, buckets and baseline.

    Sample rules are declared in the response and applied before any metric
    is computed: outcome resolved inside the fixed UTC window, forecast is
    LIVE (synthetic/demo/backtest rows excluded), the forecast matured before
    resolution (fresh, not backfilled), the recorded resolution rule applies
    to the target, and both probability and a binary outcome are present.
    Missing binary outcomes are counted and excluded, never filled in.
    """
    start = _ensure_utc(sample_start)
    end = _ensure_utc(sample_end)
    evaluated_at = _ensure_utc(now or datetime.now(UTC))
    window_closed = evaluated_at >= end
    excluded = {
        "outside_timeframe": 0,
        "not_yet_resolved_as_of": 0,
        "invalid_timestamps": 0,
        "not_live_evidence": 0,
        "invalid_evidence_class": 0,
        "not_fresh": 0,
        "rule_target_mismatch": 0,
        "invalid_resolution_metadata": 0,
        "missing_probability": 0,
        "invalid_probability": 0,
        "missing_binary_outcome": 0,
        "invalid_binary_outcome": 0,
        "malformed_forecast_join": 0,
        "invalid_forecast_pair": 0,
        "duplicate_forecast_pair": 0,
        "conflicting_forecast_pair": 0,
    }
    contributions: dict[UUID, tuple[float, bool, datetime, datetime, datetime, str, str]] = {}
    counts: dict[UUID, int] = {}
    conflicts: set[UUID] = set()

    for pair in pairs:
        try:
            forecast, outcome = pair
        except (TypeError, ValueError):
            excluded["malformed_forecast_join"] += 1
            continue
        if (
            not all(hasattr(forecast, field) for field in ("as_of", "expires_at", "evidence_class", "probability"))
            or not all(hasattr(outcome, field) for field in ("resolved_at", "event_occurred"))
        ):
            excluded["malformed_forecast_join"] += 1
            continue
        if not isinstance(outcome.resolved_at, datetime):
            excluded["invalid_timestamps"] += 1
            continue
        resolved_at = _ensure_utc(outcome.resolved_at)
        if resolved_at < start or resolved_at >= end:
            excluded["outside_timeframe"] += 1
            continue
        if resolved_at > evaluated_at:
            excluded["not_yet_resolved_as_of"] += 1
            continue
        # An unknown provenance is not equivalent to intentionally non-live
        # evidence. Otherwise corrupted live rows could be silently dropped
        # while the remaining sample still claims forecasting skill.
        try:
            evidence_class = EvidenceClass(forecast.evidence_class)
        except (TypeError, ValueError):
            excluded["invalid_evidence_class"] += 1
            continue
        if evidence_class != EvidenceClass.LIVE:
            excluded["not_live_evidence"] += 1
            continue
        if not isinstance(forecast.as_of, datetime) or not isinstance(forecast.expires_at, datetime):
            excluded["invalid_timestamps"] += 1
            continue
        as_of = _ensure_utc(forecast.as_of)
        expires_at = _ensure_utc(forecast.expires_at)
        if resolved_at < expires_at or as_of >= expires_at:
            excluded["not_fresh"] += 1
            continue
        rule_version = getattr(outcome, "resolution_rule_version", None)
        target = getattr(forecast, "target", None)
        if not (isinstance(rule_version, str) and rule_version.strip()
                and isinstance(target, str) and target.strip()):
            excluded["invalid_resolution_metadata"] += 1
            continue
        if not _resolution_rule_matches_target(rule_version, target):
            excluded["rule_target_mismatch"] += 1
            continue
        if forecast.probability is None:
            excluded["missing_probability"] += 1
            continue
        try:
            if isinstance(forecast.probability, (bool, str)):
                raise ValueError("expected a numeric probability")
            probability = float(forecast.probability)
            if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
                raise ValueError("probability outside the valid range")
        except (TypeError, ValueError, OverflowError):
            excluded["invalid_probability"] += 1
            continue
        if outcome.event_occurred is None:
            excluded["missing_binary_outcome"] += 1
            continue
        if not isinstance(outcome.event_occurred, bool):
            excluded["invalid_binary_outcome"] += 1
            continue
        forecast_id = getattr(forecast, "forecast_id", None)
        if not isinstance(forecast_id, UUID) or getattr(outcome, "forecast_id", None) != forecast_id:
            excluded["invalid_forecast_pair"] += 1
            continue
        counts[forecast_id] = counts.get(forecast_id, 0) + 1
        if forecast_id in conflicts:
            continue
        candidate = (
            probability, outcome.event_occurred, as_of, expires_at, resolved_at,
            target, rule_version,
        )
        previous = contributions.get(forecast_id)
        if previous is None:
            contributions[forecast_id] = candidate
        elif candidate != previous:
            del contributions[forecast_id]
            conflicts.add(forecast_id)

    # Classify the entire replay group after seeing all its eligible rows.
    # Identical rows in a conflicting group are conflicting evidence, not
    # benign duplicates, regardless of repository iteration order.
    excluded["duplicate_forecast_pair"] = sum(counts[fid] - 1 for fid in contributions)
    excluded["conflicting_forecast_pair"] = sum(counts[fid] for fid in conflicts)

    invalid_values = sum(excluded[key] for key in (
        "invalid_probability", "invalid_binary_outcome", "invalid_resolution_metadata",
        "invalid_timestamps", "invalid_evidence_class",
    ))
    probs = [item[0] for item in contributions.values()]
    actuals = [item[1] for item in contributions.values()]
    n = len(probs)
    sample = {
        "name": STAGE5_SAMPLE_NAME,
        "predeclared": True,
        "timeframe_start_utc": start.isoformat(),
        "timeframe_end_utc": end.isoformat(),
        "window_closed": window_closed,
        "inclusion_rules": [
            "outcome.resolved_at inside the predeclared UTC window and no later than evaluation time",
            "forecast.evidence_class == live (no synthetic/demo/backtest rows)",
            "valid timestamps; forecast issued before expiry and matured before or at outcome.resolved_at",
            "nonempty recorded resolution rule and target; known rule families must match the target",
            "forecast.probability is finite in [0, 1] and outcome.event_occurred is boolean",
            "matching forecast and outcome identifiers; count identical replays once and exclude conflicting pairs",
        ],
        "minimum_samples": min_samples,
        "total_resolved_pairs_considered": len(pairs),
        "resolved_count": n,
        "excluded": excluded,
    }
    base: dict[str, Any] = {
        "sample": sample,
        "resolved_count": n,
        "brier_score": None,
        "ece": None,
        "brier_baseline": {
            "base_rate": None,
            "base_rate_brier_score": None,
            "coin_flip_brier_score": None,
            "brier_skill_vs_base_rate": None,
            "brier_skill_vs_coin_flip": None,
        },
        "calibration_buckets": [],
        "sample_too_small": True,
        "single_class_outcomes": False,
        "skill_claim_allowed": False,
        "skill_verdict": "insufficient_data",
        "decision_authority": False,
        "prediction_is_not_authorization": True,
        "evidence_class": "derived",
        "generated_at_utc": evaluated_at.isoformat(),
    }
    if n == 0:
        base["status"] = "insufficient_data"
        base["sample_note"] = (
            "Resolved count is 0 in the predeclared sample "
            f"({start.isoformat()} to {end.isoformat()}); no valid live binary "
            "probability outcomes exist yet, so the sample is too small to "
            "claim skill and no score is claimed."
        )
        if excluded["malformed_forecast_join"]:
            base.update(
                status="incomplete_data",
                skill_verdict="withheld_malformed_forecast_join",
                sample_note="No usable rows could be scored; the forecast/outcome join returned malformed records.",
            )
        elif conflicts:
            base.update(
                status="incomplete_data",
                skill_verdict="withheld_conflicting_outcomes",
                sample_note="No usable forecasts could be scored; contradictory outcome records need reconciliation.",
            )
        elif excluded["invalid_forecast_pair"]:
            base.update(
                status="incomplete_data",
                skill_verdict="withheld_invalid_forecast_pair",
                sample_note="No usable rows could be scored; forecast and outcome identifiers did not match.",
            )
        elif invalid_values:
            base.update(
                status="incomplete_data",
                skill_verdict="withheld_invalid_forecast_values",
                sample_note="No usable forecasts could be scored; malformed values need reconciliation.",
            )
        return base

    brier = sum((p - (1.0 if y else 0.0)) ** 2 for p, y in zip(probs, actuals)) / n
    base_rate = sum(1 for y in actuals if y) / n
    base_rate_brier = base_rate * (1.0 - base_rate)
    coin_flip_brier = sum((0.5 - (1.0 if y else 0.0)) ** 2 for y in actuals) / n
    skill_base = 1.0 - (brier / base_rate_brier) if base_rate_brier > 0 else None
    skill_coin = 1.0 - (brier / coin_flip_brier) if coin_flip_brier > 0 else None

    buckets: list[dict[str, Any]] = []
    ece_terms: list[float] = []
    for index in range(10):
        lower = index / 10.0
        upper = (index + 1) / 10.0
        in_bin = [
            (p, y)
            for p, y in zip(probs, actuals)
            if (lower <= p < upper if index < 9 else lower <= p <= upper)
        ]
        count = len(in_bin)
        if count:
            mean_pred = sum(p for p, _ in in_bin) / count
            observed_rate = sum(1 for _, y in in_bin if y) / count
            gap = observed_rate - mean_pred
            ece_terms.append((count / n) * abs(gap))
            bucket = {
                "bin_lower": round(lower, 2),
                "bin_upper": round(upper, 2),
                "n": count,
                "mean_predicted": round(mean_pred, 4),
                "observed_rate": round(observed_rate, 4),
                "gap": round(gap, 4),
            }
        else:
            bucket = {
                "bin_lower": round(lower, 2),
                "bin_upper": round(upper, 2),
                "n": 0,
                "mean_predicted": None,
                "observed_rate": None,
                "gap": None,
            }
        buckets.append(bucket)

    ece = sum(ece_terms) if ece_terms else None
    sample_too_small = n < min_samples
    single_class = len(set(actuals)) < 2
    if sample_too_small:
        verdict = "insufficient_data"
        status = "insufficient_data"
        note = (
            f"Resolved count is {n} in the predeclared sample "
            f"({start.isoformat()} to {end.isoformat()}). This is below the "
            f"minimum {min_samples}; the sample is too small to claim skill."
        )
        if single_class:
            note += f" All {n} outcomes are {actuals[0]} (one class)."
    elif single_class:
        verdict = "withheld_single_class_outcomes"
        status = "measured"
        note = (
            f"Resolved count is {n} in the predeclared sample "
            f"({start.isoformat()} to {end.isoformat()}). All {n} outcomes are "
            f"{actuals[0]} (one class); the base-rate baseline is degenerate, "
            "so no skill claim is made."
        )
    else:
        status = "measured"
        if skill_base is not None and skill_base > 0:
            verdict = "better_than_base_rate"
        else:
            verdict = "not_better_than_base_rate"
        note = (
            f"Resolved count is {n} in the predeclared sample "
            f"({start.isoformat()} to {end.isoformat()}). Brier={brier:.4f} vs "
            f"base-rate baseline={base_rate_brier:.4f}; lower is better. "
            f"Verdict: {verdict}. Evaluation only; no decision authority."
        )

    if excluded["malformed_forecast_join"]:
        status = "preliminary"
        verdict = "withheld_malformed_forecast_join"
        note = (
            f"Scores describe {n} usable forecasts only. The forecast/outcome join "
            f"returned {excluded['malformed_forecast_join']} malformed row(s); no skill claim is made."
        )
    elif conflicts:
        status = "preliminary"
        # Metrics describe the usable subset, not an intact closed sample.
        # A subset selected after discarding contradictory outcomes cannot
        # substantiate a skill claim about the full predeclared window.
        verdict = "withheld_conflicting_outcomes"
        note = (
            f"Scores describe {n} usable forecasts only. "
            f"{len(conflicts)} forecast(s) have conflicting records; "
            "no skill claim is made until the evidence is reconciled."
        )

    elif not window_closed and not sample_too_small:
        status = "preliminary"
        verdict = "withheld_open_window"
        note = (
            f"Resolved count is {n}. Scores are preliminary until "
            f"{end.isoformat()}; no skill claim is made before the window closes."
        )

    elif excluded["invalid_forecast_pair"]:
        status = "preliminary"
        verdict = "withheld_invalid_forecast_pair"
        note = (
            f"Scores describe {n} usable forecasts only. "
            f"{excluded['invalid_forecast_pair']} row(s) have invalid forecast/outcome identities; "
            "no skill claim is made until the evidence is reconciled."
        )

    elif invalid_values:
        status = "preliminary"
        verdict = "withheld_invalid_forecast_values"
        note = (
            f"Scores describe {n} usable forecasts only. "
            f"{invalid_values} row(s) returned malformed values; no skill claim is made until reconciled."
        )

    base.update(
        {
            "status": status,
            "brier_score": round(brier, 4),
            "ece": round(ece, 4) if ece is not None else None,
            "brier_baseline": {
                "base_rate": round(base_rate, 4),
                "base_rate_brier_score": round(base_rate_brier, 4),
                "coin_flip_brier_score": round(coin_flip_brier, 4),
                "brier_skill_vs_base_rate": round(skill_base, 4)
                if skill_base is not None
                else None,
                "brier_skill_vs_coin_flip": round(skill_coin, 4)
                if skill_coin is not None
                else None,
            },
            "calibration_buckets": buckets,
            "sample_too_small": sample_too_small,
            "single_class_outcomes": single_class,
            "skill_claim_allowed": verdict == "better_than_base_rate",
            "skill_verdict": verdict,
            "sample_note": note,
        }
    )
    return base


def build_rolling_hit_rate(
    rows: list[ForecastScoreModel],
    *,
    window_days: int = ROLLING_HIT_RATE_WINDOW_DAYS,
    as_of: datetime | None = None,
    min_samples: int = MIN_REPORT_SAMPLES,
) -> dict[str, Any]:
    """Rolling interval hit-rate over the most recent ``window_days``.

    The hit-rate is the share of scored forecasts whose landed actual
    fell inside the issued interval -- the one-number answer to "how
    often was Futuris right lately". The window ends at ``as_of``
    (default: the newest score row, so a report built from stored rows
    is reproducible); rows older than the window do not count. Below
    ``min_samples`` in-window scores the status is ``insufficient_data``
    and the hit-rate is null: a thin window is reported as thin, never
    as a verdict. A hit-rate of exactly 1.0 on a full window is a real
    measurement, not a default.
    """
    total = len(rows)
    if not rows:
        return {
            "window_days": window_days,
            "window_start_utc": None,
            "window_end_utc": None,
            "n_in_window": 0,
            "n_scored_total": 0,
            "hit_rate": None,
            "status": "insufficient_data",
            "min_samples": min_samples,
        }
    end = _ensure_utc(as_of) if as_of is not None else max(
        _ensure_utc(r.scored_at) for r in rows
    )
    start = end - timedelta(days=window_days)
    in_window = [r for r in rows if start <= _ensure_utc(r.scored_at) <= end]
    n = len(in_window)
    if n < min_samples:
        return {
            "window_days": window_days,
            "window_start_utc": start.isoformat(),
            "window_end_utc": end.isoformat(),
            "n_in_window": n,
            "n_scored_total": total,
            "hit_rate": None,
            "status": "insufficient_data",
            "min_samples": min_samples,
        }
    hits = sum(1 for r in in_window if r.interval_hit)
    return {
        "window_days": window_days,
        "window_start_utc": start.isoformat(),
        "window_end_utc": end.isoformat(),
        "n_in_window": n,
        "n_scored_total": total,
        "hit_rate": round(hits / n, 6),
        "status": "measured",
        "min_samples": min_samples,
    }


def _coverage_key(level: float) -> str:
    return f"coverage_{int(round(level * 100))}"


def _winkler_key(level: float) -> str:
    return f"winkler_{int(round(level * 100))}"


def _group_metrics(rows: list[ForecastScoreModel]) -> dict[str, Any]:
    """Headline metrics for one homogeneous group of score rows.

    Coverage and Winkler are computed over the group's dominant nominal
    level (mixed levels would make a single coverage number meaningless);
    MAE/RMSE/width span the whole group. Keys match TASK-FUT-004's
    scorecard for the 0.90 level.
    """
    actuals = [r.observed_value for r in rows]
    preds = [r.prediction for r in rows]
    lowers = [r.range_lower for r in rows]
    uppers = [r.range_upper for r in rows]
    level_counts = Counter(r.nominal_level for r in rows)
    dominant_level = max(
        sorted(level_counts), key=lambda lv: (level_counts[lv], lv)
    )
    at_level = [r for r in rows if r.nominal_level == dominant_level]
    coverage = interval_coverage(
        [r.observed_value for r in at_level],
        [r.range_lower for r in at_level],
        [r.range_upper for r in at_level],
    )
    pcts = [r.pct_error for r in rows if r.pct_error is not None]
    return {
        "n": len(rows),
        "mae": round(mae(actuals, preds), 6),
        "rmse": round(rmse(actuals, preds), 6),
        "nominal_level": dominant_level,
        _coverage_key(dominant_level): round(coverage, 6),
        "coverage_gap_vs_nominal": round(coverage - dominant_level, 6),
        "mean_interval_width": round(interval_width(lowers, uppers), 6),
        _winkler_key(dominant_level): round(
            sum(r.winkler for r in at_level) / len(at_level), 6
        ),
        "mean_pct_error": round(sum(pcts) / len(pcts), 6) if pcts else None,
    }


def _verdict(gap: float) -> str:
    if gap < -CALIBRATION_TOLERANCE:
        return "overconfident"  # intervals cover less than promised: too narrow
    if gap > CALIBRATION_TOLERANCE:
        return "underconfident"  # intervals cover more than promised: too wide
    return "calibrated"


def build_calibration_report(
    rows: list[ForecastScoreModel],
    *,
    target: str | None = None,
    evidence_class: str | None = None,
    min_samples: int = MIN_REPORT_SAMPLES,
) -> dict[str, Any]:
    """Assemble the rolling calibration report from score rows (pure).

    Below ``min_samples`` the headline is ``insufficient_data`` with null
    metrics and no verdict -- the count is the only claim. Per-group
    breakdowns always carry their own ``n`` so a thin group is visible as
    thin wherever its numbers appear.
    """
    report: dict[str, Any] = {
        "task": "TASK-FUT-006",
        "tracker_version": TRACKER_VERSION,
        "kind": "live_forecast_vs_actual",
        "generated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "filters": {"target": target, "evidence_class": evidence_class},
        "min_samples": min_samples,
        "n_scored": len(rows),
        "status": "insufficient_data",
        "metrics": None,
        "verdict": None,
        # TASK-FUT-017: the rolling hit-rate rides in every report, so the
        # status surface and the calibration report never disagree about
        # what "recent accuracy" means.
        "rolling_hit_rate_30d": build_rolling_hit_rate(rows),
        "by_nominal_level": {},
        "by_target": {},
        "by_evidence_class": {},
        "honesty": [
            "scores are computed only from recorded outcomes; a forecast "
            "with no outcome is absent, never assigned a substituted actual",
            "event-only outcomes (no numeric observed value) are excluded "
            "from numeric scoring; the sweep reports their count separately",
            "aggregates below min_samples report insufficient_data with "
            "null metrics; the scored count is always shown",
            "evidence classes are reported separately; synthetic/demo "
            "scores never blend into a live-only report unless requested",
        ],
    }
    if not rows:
        return report

    by_level: dict[str, dict[str, Any]] = {}
    level_groups: dict[float, list[ForecastScoreModel]] = {}
    for r in rows:
        level_groups.setdefault(r.nominal_level, []).append(r)
    for level in sorted(level_groups):
        group = level_groups[level]
        cov = interval_coverage(
            [r.observed_value for r in group],
            [r.range_lower for r in group],
            [r.range_upper for r in group],
        )
        by_level[f"{level:.2f}"] = {
            "n": len(group),
            _coverage_key(level): round(cov, 6),
            "coverage_gap_vs_nominal": round(cov - level, 6),
            f"mean_{_winkler_key(level)}": round(
                sum(r.winkler for r in group) / len(group), 6
            ),
        }
    report["by_nominal_level"] = by_level

    def _breakdown(attr: str) -> dict[str, Any]:
        groups: dict[str, list[ForecastScoreModel]] = {}
        for r in rows:
            groups.setdefault(str(getattr(r, attr)), []).append(r)
        return {name: _group_metrics(groups[name]) for name in sorted(groups)}

    report["by_target"] = _breakdown("target")
    report["by_evidence_class"] = _breakdown("evidence_class")

    if len(rows) >= min_samples:
        metrics = _group_metrics(rows)
        report["status"] = "measured"
        report["metrics"] = metrics
        report["verdict"] = _verdict(metrics["coverage_gap_vs_nominal"])
    return report


class ForecastTracker:
    """The live scoring store: sweeps resolved forecasts, serves reports."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.score_repo = ForecastScoreRepository(session)

    async def score_resolved(self, *, limit: int = 500) -> dict[str, int]:
        """Score every resolved forecast that has no score row yet.

        Idempotent -- a forecast is scored exactly once (unique
        ``forecast_id``), so the sweep may run on any cadence and overlaps
        are harmless. The first pass also backfills historically resolved
        forecasts, so the store covers the full resolved record, not just
        forecasts resolved after this tracker landed.

        TASK-FUT-025: two scoring runs can overlap (the standalone
        30-minute job and a sweep's tail-call pass list the same
        unscored set). Each insert runs inside its own savepoint, so
        the loser of the race skips the duplicate row instead of
        failing the whole sweep on the unique ``forecast_id`` -- and
        never reports the winner's rows as its own. The sweep's
        ``scored`` count is only the rows this run inserted.
        """
        pairs = await self.score_repo.list_unscored_resolved(limit=limit)
        scored = 0
        skipped_no_numeric_actual = 0
        skipped_duplicate = 0
        for forecast, outcome in pairs:
            score = score_forecast(forecast, outcome)
            if score is None:
                skipped_no_numeric_actual += 1
                continue
            try:
                async with self.session.begin_nested():
                    await self.score_repo.record_score(score.to_model())
            except IntegrityError:
                skipped_duplicate += 1
                continue
            scored += 1
        return {
            "considered": len(pairs),
            "scored": scored,
            "skipped_no_numeric_actual": skipped_no_numeric_actual,
            "skipped_duplicate": skipped_duplicate,
            # State count, not work done: event-only resolutions are never
            # numerically scorable, so they stay out of the work queue and
            # are reported here for visibility instead of being re-skipped
            # on every sweep.
            "event_only_resolved": await self.score_repo.count_event_only_resolved(),
        }

    async def calibration_report(
        self,
        *,
        target: str | None = None,
        evidence_class: str | None = None,
        min_samples: int = MIN_REPORT_SAMPLES,
    ) -> dict[str, Any]:
        """Rolling calibration over everything the tracker has scored."""
        rows = await self.score_repo.list_scores(
            target=target, evidence_class=evidence_class
        )
        return build_calibration_report(
            rows,
            target=target,
            evidence_class=evidence_class,
            min_samples=min_samples,
        )

    async def rolling_hit_rate(
        self,
        *,
        window_days: int = ROLLING_HIT_RATE_WINDOW_DAYS,
        as_of: datetime | None = None,
        min_samples: int = MIN_REPORT_SAMPLES,
    ) -> dict[str, Any]:
        """Rolling interval hit-rate for the status surface (TASK-FUT-017).

        Bounded: at most ``ROLLING_HIT_RATE_ROW_LIMIT`` newest score rows
        are read, so the liveness endpoint that serves this never scans
        the whole store. The window ends at ``as_of`` (default: now).
        """
        rows = await self.score_repo.list_recent_scores(
            limit=ROLLING_HIT_RATE_ROW_LIMIT
        )
        result = build_rolling_hit_rate(
            rows,
            window_days=window_days,
            as_of=as_of or datetime.now(UTC),
            min_samples=min_samples,
        )
        result["n_scored_total"] = await self.score_repo.count_scores()
        # The window is computed over the newest rows_read rows; when the
        # store holds more than the read limit, the hit-rate covers the
        # newest slice of the window, and this count says so.
        result["rows_read"] = len(rows)
        result["row_limit"] = ROLLING_HIT_RATE_ROW_LIMIT
        return result
