"""UTP-275: malformed decision scores refused before mutation.

Local fixture matrix only. A score write is accepted only for a
known choice and criterion with a real finite numeric value (bool
and numeric strings are malformed). Malformed, non-finite and
unknown-criterion writes are refused before any mutation, so an
existing good measurement is never overwritten; a missing cell stays
missing. A complete finite matrix still returns the expected
recommendation (highest total, deterministic tiebreak).
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Optional, Sequence


class DecisionMatrix:
    def __init__(self, *, choices: Sequence[str],
                 criteria: Sequence[str]) -> None:
        self.choices = self._validated(choices, "choices")
        self.criteria = self._validated(criteria, "criteria")
        self.cells: dict[tuple[str, str], float] = {}

    @staticmethod
    def _validated(values, name):
        if values is None or isinstance(values, (str, bytes)):
            raise ValueError(f"{name} must be a collection of non-blank strings")
        try:
            items = list(values)
        except TypeError:
            raise ValueError(f"{name} must be a collection of non-blank strings")
        result = []
        for item in items:
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"{name} must be non-blank strings")
            cleaned = item.strip()
            if cleaned not in result:
                result.append(cleaned)
        if not result:
            raise ValueError(f"{name} must not be empty")
        return result

    def set_score(self, *, choice: str, criterion: str,
                  value: Any) -> dict[str, Any]:
        choice = choice.strip() if isinstance(choice, str) else choice
        criterion = criterion.strip() if isinstance(criterion, str) else criterion
        if choice not in self.choices:
            return {"accepted": False, "reason": "unknown_choice"}
        if criterion not in self.criteria:
            return {"accepted": False, "reason": "unknown_criterion"}
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return {"accepted": False, "reason": "malformed_score"}
        try:
            numeric = float(value)
        except OverflowError:
            return {"accepted": False, "reason": "non_finite_score"}
        if not math.isfinite(numeric):
            return {"accepted": False, "reason": "non_finite_score"}
        self.cells[(choice, criterion)] = numeric
        return {"accepted": True, "reason": "stored",
                "choice": choice, "criterion": criterion,
                "value": numeric}

    def get_score(self, choice: str, criterion: str) -> Optional[float]:
        if isinstance(choice, str):
            choice = choice.strip()
        if isinstance(criterion, str):
            criterion = criterion.strip()
        return self.cells.get((choice, criterion))

    def recommend(self) -> dict[str, Any]:
        missing = [(c, k) for c in self.choices for k in self.criteria
                   if (c, k) not in self.cells]
        if missing:
            return {"status": "incomplete", "choice": None,
                    "missing": missing}
        totals = {c: sum(self.cells[(c, k)] for k in self.criteria)
                  for c in self.choices}
        if not all(math.isfinite(t) for t in totals.values()):
            return {"status": "incomplete", "choice": None,
                    "reason": "non_finite_total", "totals": None}
        best = min(totals, key=lambda c: (-totals[c], c))
        return {"status": "recommended", "choice": best,
                "totals": totals}
