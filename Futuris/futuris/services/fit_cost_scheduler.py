"""Fit-cost-capped scheduler admission (UTP-065).

Gap this closes: ``futuris.models.fit_cost`` estimates and shortlists
candidates inside a memory budget, but always keeps the cheapest
candidate even when it exceeds the cap, and nothing at scheduler level
admits/defers whole fit jobs against a configured cap with receipts.
A replayed submission could also be charged twice.

This module is the admission control. Jobs are submitted with a
deterministic fit-cost estimate (cost units, metered by the caller).
Admitted work never exceeds the configured cap; an over-cap job is
deferred *before* fitting, with no fabricated score. Every decision
is a traceable receipt. Replaying the same job id with the same cost
returns the original receipt and counts nothing again; the same id
with a different cost is a typed conflict. A completed job is not an
accuracy claim: receipts carry ``accuracy_claim: not_claimed``.

Failure semantics (fix for #4755, verdict 6502561396): an admitted
attempt is charged against the cap whether the fit succeeds, raises,
or returns an invalid score, and its outcome is recorded as a typed
receipt (``failed`` / ``fit_failed`` or ``invalid_score``) with no
exception detail echoed. ``fit`` is therefore called at most once per
job id on every path, and failing jobs cannot bypass the cap. The cap
is fixed at construction behind a read-only property. Scores are
validated, bounded, JSON-like values, deep-copied on store and on
return, so mutating a returned receipt cannot corrupt stored state.
"""

from __future__ import annotations

import math
from decimal import Decimal
import re
import threading
import unicodedata
from typing import Callable

_MAX_UNITS = 1e15
_MAX_JOB_ID = 128
_MAX_JOBS = 10000
_MAX_SCORE_DEPTH = 8
_MAX_SCORE_NODES = 1000
_MAX_SCORE_STRING = 4096
_MAX_SCORE_NUMBER = 1e15

_CREDENTIAL_RE = re.compile(
    r"(?i)(?:api[-_ ]?key|password|passwd|secret|access[-_ ]?token|"
    r"auth[-_ ]?token|bearer|credential|private[-_ ]?key)"
    r"[-_:= ]+[A-Za-z0-9][A-Za-z0-9._\-]{7,}"
    r"|(?:sk|ghp|gho|github_pat|xox[baprs])[-_][A-Za-z0-9_\-]{8,}"
)


def _clean_text(value, *, what, max_len):
    """Exact-str, stripped, NFKC-canonicalised, bounded, safe text."""
    if type(value) is not str:
        raise ValueError(f"{what} must be non-empty text")
    text = unicodedata.normalize("NFKC", value.strip())
    if not text or len(text) > max_len:
        raise ValueError(f"{what} must be non-empty text")
    for ch in text:
        category = unicodedata.category(ch)
        if category.startswith("C") or category in ("Zl", "Zp"):
            raise ValueError(f"{what} must be non-empty text")
    if all(unicodedata.combining(ch) for ch in text):
        raise ValueError(f"{what} must be non-empty text")
    if _CREDENTIAL_RE.search(text):
        raise ValueError(f"{what} must be non-empty text")
    return text


def _units(value, *, what):
    if type(value) not in (int, float):
        raise ValueError(f"{what} must be finite positive")
    try:
        number = float(value)
    except (OverflowError, ValueError):
        raise ValueError(f"{what} must be finite positive") from None
    if not math.isfinite(number) or number <= 0 or number > _MAX_UNITS:
        raise ValueError(f"{what} must be finite positive")
    return number


def _copy_score(value, *, depth=0, budget=None):
    """Validate and hand-copy a bounded JSON-like score.

    Exact built-in types only, so hostile subclasses are refused
    without invoking caller code. Raises ValueError on anything
    non-finite, unbounded, surrogate-bearing or credential-shaped.
    """
    if budget is None:
        budget = [_MAX_SCORE_NODES]
    budget[0] -= 1
    if budget[0] < 0 or depth > _MAX_SCORE_DEPTH:
        raise ValueError("invalid score")
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        if abs(value) > _MAX_SCORE_NUMBER:
            raise ValueError("invalid score")
        return value
    if kind is float:
        if not math.isfinite(value) or abs(value) > _MAX_SCORE_NUMBER:
            raise ValueError("invalid score")
        return value
    if kind is str:
        return _score_string(value)
    if kind is list or kind is tuple:
        copied = [_copy_score(v, depth=depth + 1, budget=budget)
                  for v in value]
        return copied if kind is list else tuple(copied)
    if kind is dict:
        copied = {}
        for key, item in value.items():
            if type(key) is not str or len(key) > 256:
                raise ValueError("invalid score")
            clean_key = _score_string(key)
            if clean_key in copied:
                raise ValueError("invalid score")
            copied[clean_key] = _copy_score(
                item, depth=depth + 1, budget=budget)
        return copied
    raise ValueError("invalid score")


def _score_string(value):
    # Score strings are kept verbatim, but bounded and free of
    # surrogate/control/format characters and credential shapes.
    if len(value) > _MAX_SCORE_STRING:
        raise ValueError("invalid score")
    for ch in value:
        if unicodedata.category(ch).startswith("C"):
            raise ValueError("invalid score")
    if _CREDENTIAL_RE.search(value):
        raise ValueError("invalid score")
    return value


def _copy_receipt(receipt):
    copied = dict(receipt)
    copied["score"] = _copy_score(receipt["score"]) \
        if receipt["score"] is not None else None
    return copied


class FitCostScheduler:
    """Admit fit jobs inside a fixed cost cap, with receipts.

    ``cap_units`` is the configured cap, fixed at construction: it is
    exposed read-only and there is no API to change it afterwards.
    """

    __slots__ = ("__cap_units", "__used_units", "__receipts", "__lock",
                 "__cap_decimal", "__used_decimal")

    def __init__(self, cap_units: float) -> None:
        self.__cap_units = _units(cap_units, what="cap_units")
        # Exact decimal accounting: float accumulation (0.1 + 0.1 + 0.1
        # > 0.3) must not brick the scheduler or over-admit.  Decimal
        # via str() preserves the caller's decimal intent exactly.
        self.__cap_decimal = Decimal(str(self.__cap_units))
        self.__used_decimal = Decimal(0)
        self.__used_units = 0.0
        self.__receipts = {}
        self.__lock = threading.RLock()

    # -- read-only state -------------------------------------------------
    @property
    def cap_units(self) -> float:
        return self.__cap_units

    @property
    def used_units(self) -> float:
        return self.__used_units

    @property
    def remaining_units(self) -> float:
        return float(self.__cap_decimal - self.__used_decimal)

    def _check_state(self) -> None:
        cap = _units(self.__cap_units, what="cap_units")
        used = self.__used_units
        if type(used) not in (int, float) or not math.isfinite(float(used)) \
                or used < 0 or self.__used_decimal < 0 \
                or self.__used_decimal > self.__cap_decimal:
            raise ValueError("scheduler state is invalid")
        if type(self.__receipts) is not dict \
                or len(self.__receipts) > _MAX_JOBS:
            raise ValueError("scheduler state is invalid")

    def _receipt(self, job_id, status, reason, cost, score):
        return {
            "job_id": job_id,
            "status": status,
            "reason": reason,
            "estimated_cost_units": cost,
            "cap_units": self.__cap_units,
            "used_units": self.__used_units,
            "remaining_units": self.remaining_units,
            "score": score,
            "accuracy_claim": "not_claimed",
            "replayed": False,
        }

    def submit(
        self,
        job_id: str,
        estimated_cost_units: float,
        fit: Callable[[], object],
    ) -> dict:
        """Admit and run ``fit`` if it fits the cap, else defer it.

        Returns the decision receipt. ``fit`` is called at most once
        per job id, and only when admitted. An admitted attempt is
        charged whether it completes, raises, or returns an invalid
        score; failures return a typed ``failed`` receipt and the
        exception detail is never echoed.
        """
        job_id = _clean_text(job_id, what="job_id", max_len=_MAX_JOB_ID)
        cost = _units(estimated_cost_units,
                      what="estimated_cost_units")
        if not callable(fit):
            raise ValueError("fit must be callable")

        with self.__lock:
            self._check_state()
            prior = self.__receipts.get(job_id)
            if prior is not None:
                if prior["estimated_cost_units"] != cost:
                    return self._receipt(
                        job_id, "rejected", "request_conflict", cost, None)
                replay = _copy_receipt(prior)
                replay["replayed"] = True
                return replay

            if len(self.__receipts) >= _MAX_JOBS:
                return self._receipt(
                    job_id, "rejected", "capacity_exceeded", cost, None)

            if Decimal(str(cost)) > self.__cap_decimal - self.__used_decimal:
                receipt = self._receipt(
                    job_id, "deferred", "over_cap", cost, None)
                self.__receipts[job_id] = _copy_receipt(receipt)
                return _copy_receipt(receipt)

            # Reserve the charge and a placeholder receipt before
            # fitting: a re-entrant same-id submit from inside ``fit``
            # finds the placeholder and replays it instead of charging
            # and fitting again, and a failing fit is still charged
            # exactly once.
            self.__used_decimal += Decimal(str(cost))
            self.__used_units = float(self.__used_decimal)
            placeholder = self._receipt(
                job_id, "running", "fit_in_progress", cost, None)
            self.__receipts[job_id] = _copy_receipt(placeholder)
            try:
                result = fit()
            except BaseException as exc:
                # Record the failed receipt even for KeyboardInterrupt /
                # SystemExit.  Ordinary exceptions return the typed
                # receipt; BaseExceptions propagate after recording, so
                # a retry replays instead of re-running/re-charging.
                receipt = self._receipt(
                    job_id, "failed", "fit_failed", cost, None)
                self.__receipts[job_id] = _copy_receipt(receipt)
                if isinstance(exc, Exception):
                    return _copy_receipt(receipt)
                raise
            try:
                score = _copy_score(result)
            except ValueError:
                receipt = self._receipt(
                    job_id, "failed", "invalid_score", cost, None)
                self.__receipts[job_id] = _copy_receipt(receipt)
                return _copy_receipt(receipt)
            receipt = self._receipt(
                job_id, "completed", "admitted_within_cap", cost, score)
            self.__receipts[job_id] = _copy_receipt(receipt)
            return _copy_receipt(receipt)

    def snapshot(self) -> dict:
        """Traceable scheduler state: cap, usage, and every receipt."""
        with self.__lock:
            self._check_state()
            return {
                "cap_units": self.__cap_units,
                "used_units": self.__used_units,
                "remaining_units": self.remaining_units,
                "receipts": [_copy_receipt(r)
                             for r in self.__receipts.values()],
                "accuracy_claim": "not_claimed",
            }
