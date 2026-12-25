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
        return not isinstance(v,bool) and isinstance(v,(int,float)) and v>=0 and math.isfinite(float(v))
    if not all(_valid(v) for v in training + holdout):
        return {
            "status": "invalid_series",
            "abstained": True,
            "training_count": len(training),
            "holdout_count": len(holdout),
            "units": units,
            "skill_claimed": False,
        }
    model_forecast = sum(training) / len(training)
    baseline_forecast = training[-1]
    n = len(holdout)
    model_mae = sum(abs(model_forecast - v) for v in holdout) / n
    baseline_mae = sum(abs(baseline_forecast - v) for v in holdout) / n
    beats = model_mae < baseline_mae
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
