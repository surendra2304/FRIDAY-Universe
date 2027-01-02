"""UTP-275: malformed decision scores refused before mutation.

Local fixture matrix only. A score write is accepted only for a
known choice and criterion with a real finite numeric value (bool
and numeric strings are malformed). Malformed, non-finite and
unknown-criterion writes are refused before any mutation, so an
existing good measurement is never overwritten; a missing cell stays
missing. A complete finite matrix still returns the expected
recommendation (highest total, deterministic tiebreak).

Identities (choices/criteria) must be exact ``str`` values, bounded,
UTF-8 encodable, and free of control or credential-shaped text;
surrogate, oversized or credential-shaped identities are refused and
never echoed. Hostile collections, string subclasses and numeric
subclasses yield typed refusals, never raw exceptions carrying
caller text.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Optional, Sequence

_MAX_IDENTITY = 256
_MAX_ITEMS = 1000
_CREDENTIAL = re.compile(
    r"((?:s[\s_./:+%-]*k|g[\s_./:+%-]*h[\s_./:+%-]*p|github[\s_./:+%-]*pat|akia|xox[baprs])"
    r"[\s_./:+%-]*[A-Za-z0-9]{4,}|-----BEGIN"
    r"|bearer[\s_./:+%-]+\S|api[\s_./:+%-]*key\s*[:=]"
    r"|pass[\s_./:+%-]*word\s*[:=])",
    re.IGNORECASE,
)


def _clean_identity(value: Any) -> Optional[str]:
    """Return the stripped identity, or None if it is not acceptable.

    Only exact ``str`` is accepted, so a hostile subclass ``strip()``
    is never invoked. The raw and stripped forms are bounded, must
    encode as UTF-8 (lone surrogates refused), and must not carry
    control characters or credential-shaped text.
    """
    if type(value) is not str or len(value) > _MAX_IDENTITY:
        return None
    cleaned = unicodedata.normalize("NFKC", value).strip()
    if not any(ch.isalnum() for ch in cleaned):
        return None
    if not cleaned or len(cleaned) > _MAX_IDENTITY:
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in cleaned):
        return None
    if _CREDENTIAL.search(cleaned):
        return None
    return cleaned


class DecisionMatrix:
    def __init__(self, *, choices: Sequence[str],
                 criteria: Sequence[str]) -> None:
        self.choices = self._validated(choices, "choices")
        self.criteria = self._validated(criteria, "criteria")
        self.cells: dict[tuple[str, str], float] = {}

    @staticmethod
    def _validated(values, name):
        if values is None or isinstance(values, (str, bytes, dict)):
            raise ValueError(f"{name} must be a collection of non-blank strings")
        try:
            items = list(values)
        except Exception:
            raise ValueError(
                f"{name} must be a collection of non-blank strings") from None
        if len(items) > _MAX_ITEMS:
            raise ValueError(f"{name} must not exceed {_MAX_ITEMS} entries")
        result = []
        for item in items:
            cleaned = _clean_identity(item)
            if cleaned is None:
                raise ValueError(f"{name} must be non-blank strings")
            if cleaned not in result:
                result.append(cleaned)
        if not result:
            raise ValueError(f"{name} must not be empty")
        return result

    def set_score(self, *, choice: str, criterion: str,
                  value: Any) -> dict[str, Any]:
        clean_choice = _clean_identity(choice)
        if clean_choice is None or clean_choice not in self.choices:
            return {"accepted": False, "reason": "unknown_choice"}
        clean_criterion = _clean_identity(criterion)
        if clean_criterion is None or clean_criterion not in self.criteria:
            return {"accepted": False, "reason": "unknown_criterion"}
        # Exact int/float only: bool and numeric subclasses (whose
        # __float__ may raise raw caller text) are malformed.
        if type(value) not in (int, float):
            return {"accepted": False, "reason": "malformed_score"}
        try:
            numeric = float(value)
        except OverflowError:
            return {"accepted": False, "reason": "non_finite_score"}
        if not math.isfinite(numeric):
            return {"accepted": False, "reason": "non_finite_score"}
        self.cells[(clean_choice, clean_criterion)] = numeric
        return {"accepted": True, "reason": "stored",
                "choice": clean_choice, "criterion": clean_criterion,
                "value": numeric}

    def get_score(self, choice: str, criterion: str) -> Optional[float]:
        clean_choice = _clean_identity(choice)
        clean_criterion = _clean_identity(criterion)
        if clean_choice is None or clean_criterion is None:
            return None
        return self.cells.get((clean_choice, clean_criterion))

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
