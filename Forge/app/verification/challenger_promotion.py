"""UTP-181: never promote a fast challenger without a usable project.

Promotion gate first: a real (non-empty) artifact and passing required
tests with at least one executed test. No-test evidence is not passed
required tests. Speed/score count only after the gate. Every decision
records the exact threshold/tie reason; the incumbent is preserved
otherwise. A failed champion cannot block a qualifying candidate.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any


@dataclass(frozen=True)
class Candidate:
    name: str
    artifact: str | None
    required_tests_passed: bool
    tests_executed: int
    score: float


def _finite(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def _usable(candidate: Candidate) -> bool:
    return (isinstance(candidate.artifact, str)
            and bool(candidate.artifact.strip())
            and candidate.required_tests_passed is True
            and isinstance(candidate.tests_executed, int)
            and not isinstance(candidate.tests_executed, bool)
            and candidate.tests_executed >= 1
            and _finite(candidate.score))


def judge(champion: Candidate, challenger: Candidate, *,
          threshold: float) -> dict[str, Any]:
    if not _finite(threshold) or threshold < 0:
        return {"promoted": champion.name, "challenger": challenger.name,
                "reason": "invalid_threshold", "threshold": None}
    if not _usable(challenger):
        return {"promoted": champion.name, "challenger": challenger.name,
                "reason": "challenger_not_usable", "threshold": threshold}
    if not _usable(champion):
        return {"promoted": challenger.name, "challenger": challenger.name,
                "reason": "champion_not_usable", "threshold": threshold}
    margin = challenger.score - champion.score
    if margin > threshold:
        return {"promoted": challenger.name, "challenger": challenger.name,
                "reason": "above_threshold", "margin": margin,
                "threshold": threshold}
    if margin == threshold:
        return {"promoted": champion.name, "challenger": challenger.name,
                "reason": "exact_threshold_tie_incumbent", "margin": margin,
                "threshold": threshold}
    return {"promoted": champion.name, "challenger": challenger.name,
            "reason": "below_threshold", "margin": margin,
            "threshold": threshold}
