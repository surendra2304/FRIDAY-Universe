"""CRM demand forecast vs simple time-ordered baseline (UTP-093).

Gap this closes: a forecast could be reported as skill with no
like-for-like baseline, holdout leakage, or an insufficient series
silently scored.

Here the model (training mean) and last-observation baseline are fit
only on observations before the holdout and scored over the same
held-out days, reporting finite sample count, coverage, units and
errors for each. Insufficient history abstains; a worse result is
reported as worse, never as skill. Synthetic consent-free counts
only; no CRM action.
"""

from __future__ import annotations

import math

MIN_TRAINING = 3


def compare(*, training: list, holdout: list, units: str = "follow-ups/day") -> dict:
    """Score model vs last-observation baseline on the same holdout."""
    units_clean = units.strip() if isinstance(units, str) and units.strip() else None
    try:
        units_clean.encode("utf-8") if units_clean else None
    except UnicodeEncodeError:
        units_clean = None
    if units_clean is None or not isinstance(training, (list, tuple)) or not isinstance(holdout, (list, tuple)):
        return {"status": "invalid_request", "abstained": True,
                "training_count": len(training) if isinstance(training, (list, tuple)) else 0,
                "holdout_count": len(holdout) if isinstance(holdout, (list, tuple)) else 0,
                "units": units_clean, "skill_claimed": False}
    units = units_clean
    training, holdout = list(training), list(holdout)
    if len(training) < MIN_TRAINING or not holdout:
        return {
            "status": "insufficient_history",
            "abstained": True,
            "training_count": len(training),
            "holdout_count": len(holdout),
            "units": units,
            "skill_claimed": False,
        }
    def _valid(v):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
            return False
        try:
            return math.isfinite(float(v)) and float(v) <= 1e15
        except OverflowError:
            return False
    if not all(_valid(v) for v in training + holdout):
        return {
            "status": "invalid_series",
            "abstained": True,
            "training_count": len(training),
            "holdout_count": len(holdout),
            "units": units,
            "skill_claimed": False,
        }
    model_forecast = math.fsum(v / len(training) for v in training)
    baseline_forecast = float(training[-1])
    n = len(holdout)
    model_mae = math.fsum(abs(model_forecast - float(v)) / n for v in holdout)
    baseline_mae = math.fsum(abs(baseline_forecast - float(v)) / n for v in holdout)
    if not all(math.isfinite(x) for x in (model_forecast, model_mae, baseline_mae)):
        return {"status": "invalid_series", "abstained": True,
                "training_count": len(training), "holdout_count": n,
                "units": units, "skill_claimed": False}
    beats = model_mae < baseline_mae and n >= 3
    return {
        "status": "compared",
        "abstained": False,
        "sample_count": n,
        "training_count": len(training),
        "coverage": f"{n}/{n} holdout days scored for both methods",
        "units": units,
        "model": {"forecast": model_forecast, "mae": model_mae},
        "baseline": {"method": "last_observation",
                     "forecast": baseline_forecast, "mae": baseline_mae},
        "leakage": "none: fit on pre-holdout observations only",
        "beats_baseline": beats,
        "skill_claimed": beats,
        "verdict": ("model beats baseline on this holdout" if beats
                    else "model does not beat baseline; no skill claimed"),
    }
