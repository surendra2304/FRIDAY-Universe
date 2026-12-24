"""UTP-157: decision sensitivity from the whole weighted matrix.

Normalized score uses every criterion in the matrix:
sum(weight * score) / sum(weights). Each scenario scales one
criterion's weight down or up and re-scores the whole matrix, so a
single positive-weight criterion keeps its normalized score
unchanged. Output identifies each scenario, whether the winner
changed, and quantifies the original winner's largest score shift.
"""

from __future__ import annotations

import math
from typing import Any, Mapping


def _scores(options, weights):
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("weights must sum positive")
    return {
        name: sum(weights[c] * scores.get(c, 0.0) for c in weights) / total
        for name, scores in options.items()
    }


def _winner(scores):
    return max(sorted(scores), key=lambda name: scores[name])


def measure_sensitivity(
    options: Mapping[str, Mapping[str, float]],
    weights: Mapping[str, float],
    *,
    factor: float = 0.5,
) -> dict[str, Any]:
    def _finite(value):
        if isinstance(value, bool) \
                or not isinstance(value, (int, float)):
            return False
        try:
            return math.isfinite(float(value))
        except OverflowError:
            return False

    if not isinstance(options, Mapping) or not options \
            or not isinstance(weights, Mapping) or not weights:
        raise ValueError("options and weights required")
    if any(not isinstance(k, str) or not k.strip() or not _finite(w)
           or w <= 0 for k, w in weights.items()):
        raise ValueError("weights must be positive finite")
    if not _finite(factor) or not 0 < factor < 1:
        raise ValueError("factor must be between 0 and 1")
    for name, scores in options.items():
        if not isinstance(name, str) or not name.strip() \
                or not isinstance(scores, Mapping):
            raise ValueError("invalid option")
        if set(scores) != set(weights):
            raise ValueError("incomplete matrix")
        if any(not _finite(v) for v in scores.values()):
            raise ValueError("scores must be finite")
    base_scores = _scores(options, weights)
    original_winner = _winner(base_scores)
    scenarios = []
    largest_shift = 0.0
    for criterion in sorted(weights):
        for direction, multiplier in (("decrease", factor),
                                      ("increase", 1.0 + factor)):
            scenario_weights = dict(weights)
            scenario_weights[criterion] = weights[criterion] * multiplier
            scores = _scores(options, scenario_weights)
            winner = _winner(scores)
            shift = abs(scores[original_winner] - base_scores[original_winner])
            largest_shift = max(largest_shift, shift)
            scenarios.append({
                "scenario": f"{criterion}_{direction}",
                "criterion": criterion,
                "direction": direction,
                "weights": scenario_weights,
                "scores": scores,
                "winner": winner,
                "winner_changed": winner != original_winner,
                "original_winner_score": scores[original_winner],
                "original_winner_shift": shift,
            })
    return {
        "original_winner": original_winner,
        "base_scores": base_scores,
        "scenarios": scenarios,
        "largest_original_winner_shift": largest_shift,
    }
