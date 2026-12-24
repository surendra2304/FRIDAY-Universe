"""UTP-065: respect the configured fit-cost cap while scoring.

Admitted fit work never exceeds the cap; an over-cap job is deferred
before fitting (no fabricated score receipt); replaying a job does
not double-count cost. The cap is never silently increased, and a
completed job alone does not claim accuracy.
"""
from __future__ import annotations

from typing import Any, Callable


class FitCostBudget:
    def __init__(self, *, cap_units: float) -> None:
        if cap_units < 0:
            raise ValueError("cap_units must be non-negative")
        self.cap_units = cap_units
        self.spent_units = 0.0
        self._receipts: dict[str, dict[str, Any]] = {}

    def submit(self, job_id: str, *, cost_units: float,
               fit: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
        if job_id in self._receipts:
            return {**self._receipts[job_id], "status": "duplicate"}
        if cost_units < 0:
            raise ValueError("cost_units must be non-negative")
        if self.spent_units + cost_units > self.cap_units:
            return {"status": "deferred_over_cap", "job_id": job_id,
                    "cost_units": cost_units, "cap_units": self.cap_units,
                    "spent_units": self.spent_units, "score_receipt": None,
                    "accuracy_claimed": False}
        result = fit(job_id)
        self.spent_units += cost_units
        receipt = {"status": "admitted", "job_id": job_id,
                   "cost_units": cost_units, "cap_units": self.cap_units,
                   "spent_units": self.spent_units,
                   "score_receipt": result.get("score_receipt"),
                   "accuracy_claimed": False}
        self._receipts[job_id] = receipt
        return dict(receipt)
