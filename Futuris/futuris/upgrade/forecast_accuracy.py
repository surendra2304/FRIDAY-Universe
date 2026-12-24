"""UTP-019: forecasting accuracy measured apart from scoring-job success.

Versioned synthetic holdout fixture only. A scoring job that merely
ran is not predictive quality: with no eligible observed outcomes the
report is insufficient_evidence with unknown scores. Eligible binary
forecasts are scored per horizon with Brier score and delta to the
fixed reference forecast; unresolved and invalid records are excluded
from scores and counted in coverage. Duplicate forecast IDs with
conflicting values invalidate the report instead of being scored.
"""

from __future__ import annotations

import math
from typing import Any, Iterable, Mapping

# A skill claim needs more than a lucky outcome: at least this many
# eligible outcomes in a horizon before delta > 0 may claim skill.
MIN_SKILL_SAMPLE = 5


def _probability(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(number) or not 0.0 <= number <= 1.0:
        return None
    return number


def score_holdout(records: Iterable[Any], *,
                  holdout_version: str = "fixture-v1") -> dict[str, Any]:
    """Score a versioned binary-forecast holdout by horizon."""
    if not isinstance(holdout_version, str) \
            or not holdout_version.strip():
        return {"status": "invalid_holdout_version",
                "holdout_version": None, "sample_count": 0,
                "skill_claimed": False, "horizons": {}}
    holdout_version = holdout_version.strip()
    seen: dict[str, tuple[Any, ...]] = {}
    eligible: list[dict[str, Any]] = []
    unresolved = 0
    invalid = 0
    duplicates = 0
    try:
        iterator = iter(records) if records is not None else iter(())
    except TypeError:
        iterator = iter(())
    for record in iterator:
        if not isinstance(record, Mapping):
            invalid += 1
            continue
        forecast_id = record.get("forecast_id")
        horizon = record.get("horizon")
        probability = _probability(record.get("probability"))
        reference = _probability(record.get("reference_probability"))
        outcome = record.get("outcome")
        if not isinstance(forecast_id, str) or not forecast_id.strip() \
                or not isinstance(horizon, str) or not horizon.strip() \
                or probability is None or reference is None \
                or outcome not in (0, 1, None) \
                or isinstance(outcome, bool):
            invalid += 1
            continue
        forecast_id = forecast_id.strip()
        horizon = horizon.strip()
        signature = (horizon, probability, reference, outcome)
        if forecast_id in seen:
            if seen[forecast_id] == signature:
                duplicates += 1
                continue
            return {"status": "invalid_duplicate",
                    "holdout_version": holdout_version,
                    "forecast_id": forecast_id,
                    "skill_claimed": False, "horizons": {}}
        seen[forecast_id] = signature
        if outcome is None:
            unresolved += 1
            continue
        eligible.append({"horizon": horizon,
                         "probability": probability,
                         "reference_probability": reference,
                         "outcome": outcome})
    total_valid = len(eligible) + unresolved
    coverage = (len(eligible) / total_valid) if total_valid else None
    if not eligible:
        return {"status": "insufficient_evidence",
                "holdout_version": holdout_version,
                "sample_count": 0, "unresolved_count": unresolved,
                "invalid_count": invalid, "duplicate_count": duplicates,
                "coverage": coverage, "skill_claimed": False,
                "horizons": {}}
    horizons: dict[str, dict[str, Any]] = {}
    for horizon in sorted({r["horizon"] for r in eligible}):
        rows = [r for r in eligible if r["horizon"] == horizon]
        brier = sum((r["probability"] - r["outcome"]) ** 2
                    for r in rows) / len(rows)
        reference_brier = sum(
            (r["reference_probability"] - r["outcome"]) ** 2
            for r in rows) / len(rows)
        delta = reference_brier - brier
        horizons[horizon] = {
            "sample_count": len(rows),
            "brier_score": brier,
            "reference_brier_score": reference_brier,
            "delta_to_baseline": delta,
            "skill_sample_minimum": MIN_SKILL_SAMPLE,
            "skill_claimed": delta > 0
            and len(rows) >= MIN_SKILL_SAMPLE,
        }
    return {"status": "measured", "holdout_version": holdout_version,
            "sample_count": len(eligible),
            "unresolved_count": unresolved, "invalid_count": invalid,
            "duplicate_count": duplicates, "coverage": coverage,
            "skill_claimed": all(h["skill_claimed"]
                                 for h in horizons.values()),
            "horizons": horizons}
