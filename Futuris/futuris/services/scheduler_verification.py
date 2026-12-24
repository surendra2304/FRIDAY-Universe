"""UTP-046: verify scheduler output separately from scored cohorts.

Three separate reports, never conflated:
- scheduled_coverage: which expected windows produced a persisted
  forecast receipt, missing windows named;
- scoring_persistence: the oldest eligible cohort (earliest window
  with forecasts whose observed outcomes are actually present), tied
  to forecast IDs + outcomes, and whether scores for them persisted;
  outcome-less forecasts are named unscored, never scored;
- forecast_quality: not claimed from scheduler/scoring evidence —
  synthetic or missing inputs never become a skill claim.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class WindowReceipt:
    window_id: str
    forecast_ids: tuple[str, ...]


def verify_scheduler_and_scoring(
    *,
    expected_window_ids: Sequence[str],
    receipts: Sequence[WindowReceipt],
    outcomes: Mapping[str, float],
    scored_forecast_ids: set[str] | frozenset[str],
    evidence_class: str = "synthetic",
) -> dict[str, Any]:
    by_window = {r.window_id: r for r in receipts}
    present = [w for w in expected_window_ids if w in by_window]
    missing = [w for w in expected_window_ids if w not in by_window]

    # Oldest eligible cohort: earliest expected window, in order, that
    # has at least one forecast with an observed outcome present.
    cohort_window = None
    cohort_ids: list[str] = []
    unscored_no_outcome: list[str] = []
    for window_id in expected_window_ids:
        receipt = by_window.get(window_id)
        if receipt is None:
            continue
        with_outcome = [f for f in receipt.forecast_ids if f in outcomes]
        if with_outcome:
            cohort_window = window_id
            cohort_ids = with_outcome
            unscored_no_outcome = [f for f in receipt.forecast_ids
                                   if f not in outcomes]
            break

    persisted = bool(cohort_ids) and all(
        f in scored_forecast_ids for f in cohort_ids)
    return {
        "scheduled_coverage": {
            "expected": list(expected_window_ids),
            "present": present,
            "missing": missing,
            "distinct_receipts": len({r.window_id for r in receipts}),
        },
        "scoring_persistence": {
            "cohort_window_id": cohort_window,
            "forecast_ids": cohort_ids,
            "outcomes": {f: outcomes[f] for f in cohort_ids},
            "unscored_no_outcome": unscored_no_outcome,
            "persisted": persisted,
        },
        "forecast_quality": {
            "status": "not_claimed",
            "evidence_class": evidence_class,
            "reason": ("scheduler coverage and scoring persistence do not "
                       "establish forecast skill"),
        },
    }
