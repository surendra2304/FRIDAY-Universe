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
    max_weight = max(weights.values())
    if max_weight <= 0:
        raise ValueError("weights must sum positive")
    normalized = {c: w / max_weight for c, w in weights.items()}
    total = sum(normalized.values())
    scale = max((abs(float(v)) for scores in options.values()
                 for v in scores.values()), default=0.0)
    if scale == 0:
        return {name: 0.0 for name in options}
    result = {}
    for name, scores in options.items():
        value = sum(normalized[c] * (float(scores.get(c, 0.0)) / scale)
                    for c in normalized) / total * scale
        if not math.isfinite(value):
            raise ValueError("non-finite score")
        result[name] = value
    return result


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
    clean_weights = {}
    for key, value in weights.items():
        cleaned = key.strip()
        if cleaned in clean_weights:
            raise ValueError("duplicate criterion identity")
        clean_weights[cleaned] = float(value)
    clean_options = {}
    for name, scores in options.items():
        cleaned_name = name.strip()
        if cleaned_name in clean_options:
            raise ValueError("duplicate option identity")
        clean_scores = {}
        for key, value in scores.items():
            cleaned = key.strip() if isinstance(key, str) else key
            if cleaned in clean_scores:
                raise ValueError("duplicate criterion identity")
            clean_scores[cleaned] = float(value)
        if set(clean_scores) != set(clean_weights):
            raise ValueError("incomplete matrix")
        clean_options[cleaned_name] = clean_scores
    options, weights = clean_options, clean_weights
    base_scores = _scores(options, weights)
    original_winner = _winner(base_scores)
    scenarios = []
    largest_shift = 0.0
    for criterion in sorted(weights):
        for direction, multiplier in (("decrease", factor),
                                      ("increase", 1.0 + factor)):
            max_weight = max(weights.values())
            scenario_weights = {c: w / max_weight for c, w in weights.items()}
            scenario_weights[criterion] = scenario_weights[criterion] * multiplier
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
