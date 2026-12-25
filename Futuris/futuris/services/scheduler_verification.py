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
import math
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class WindowReceipt:
    window_id: str
    forecast_ids: tuple[str, ...]


def _valid_id(value) -> str:
    if type(value) is not str or not value.strip() or len(value) > 512:
        raise ValueError("ids must be non-blank strings")
    cleaned = value.strip()
    if any(ord(c) < 32 or ord(c) == 127 for c in cleaned):
        raise ValueError("ids must not contain control characters")
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("ids must not contain lone surrogates")
    return cleaned


def _id_list(values, name) -> list[str]:
    if values is None or isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a collection of ids")
    try:
        items = list(values)
    except TypeError:
        raise ValueError(f"{name} must be a collection of ids")
    result = []
    for item in items:
        cleaned = _valid_id(item)
        if cleaned not in result:
            result.append(cleaned)
    return result


def verify_scheduler_and_scoring(
    *,
    expected_window_ids: Sequence[str],
    receipts: Sequence[WindowReceipt],
    outcomes: Mapping[str, float],
    scored_forecast_ids: set[str] | frozenset[str],
    evidence_class: str = "synthetic",
) -> dict[str, Any]:
    expected = _id_list(expected_window_ids, "expected_window_ids")
    if not expected:
        raise ValueError("expected_window_ids must not be empty")
    if type(evidence_class) is not str or not evidence_class.strip() or evidence_class != evidence_class.strip() or len(evidence_class) > 512:
        raise ValueError("evidence_class invalid")
    try:
        evidence_class.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("evidence_class invalid") from None
    if receipts is None or isinstance(receipts, (str, bytes)):
        raise ValueError("receipts must be a collection")
    try:
        receipt_list = list(receipts)
    except TypeError:
        raise ValueError("receipts must be a collection")
    if type(outcomes) is not dict:
        raise ValueError("outcomes must be a mapping")
    clean_outcomes = {}
    for key, value in outcomes.items():
        if _valid_id(key) in clean_outcomes:
            raise ValueError("duplicate outcome key")
        cleaned = _valid_id(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("outcomes must be finite numbers")
        try:
            finite = math.isfinite(float(value))
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError("outcomes must be finite numbers")
        clean_outcomes[cleaned] = value
    scored = set(_id_list(scored_forecast_ids, "scored_forecast_ids"))
    by_window: dict[str, tuple[str, ...]] = {}
    for receipt in receipt_list:
        if not isinstance(receipt, WindowReceipt):
            raise ValueError("receipts must be WindowReceipt records")
        window_id = _valid_id(receipt.window_id)
        forecast_ids = tuple(_id_list(receipt.forecast_ids, "forecast_ids"))
        if window_id not in expected:
            raise ValueError("unexpected window receipt")
        if window_id in by_window and by_window[window_id] != forecast_ids:
            raise ValueError(f"conflicting receipts for window {window_id!r}")
        by_window[window_id] = forecast_ids
    present = [w for w in expected if by_window.get(w)]
    missing = [w for w in expected if not by_window.get(w)]
    cohort_window = None
    cohort_ids: list[str] = []
    unscored_no_outcome: list[str] = []
    import re as _re
    def _chron(w):
        m = _re.findall(r"\d+", w)
        return (tuple(int(x) for x in m), w) if m else ((0,), w)
    for window_id in sorted(expected, key=_chron):
        forecast_ids = by_window.get(window_id) or ()
        with_outcome = [f for f in forecast_ids if f in clean_outcomes]
        if with_outcome:
            cohort_window = window_id
            cohort_ids = with_outcome
            unscored_no_outcome = [f for f in forecast_ids if f not in clean_outcomes]
            break
    persisted = bool(cohort_ids) and all(f in scored for f in cohort_ids)
    return {
        "scheduled_coverage": {
            "expected": expected,
            "present": present,
            "missing": missing,
            "distinct_receipts": len([w for w in expected if by_window.get(w)]),
        },
        "scoring_persistence": {
            "cohort_window_id": cohort_window,
            "forecast_ids": cohort_ids,
            "outcomes": {f: clean_outcomes[f] for f in cohort_ids},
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
