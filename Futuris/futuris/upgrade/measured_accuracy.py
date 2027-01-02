"""UTP-199: self-graded forecasts stay out of measured accuracy.

Only an independently measured outcome contributes to reported
measured accuracy. A row claiming ``verified_observed`` is measured
only when its ``source_id`` is bound to a caller-supplied verified
source record (``verified_sources``); the bare provenance string
alone never earns measured status. Synthetic self-assessment,
missing outcome, claimed-without-source, malformed rows and
conflicting resubmissions remain visible with reasons and no
made-up scores -- malformed input is counted, never silently
dropped. Zero measured rows is insufficient data, never a good
result. Offline fixture only; no real outcome table.

Trust boundary: ``verified_sources`` is the caller's explicit
disposition of which independent source records it has verified;
this module binds rows to that set and refuses everything else.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

REASONS = {
    "self_assessed": "synthetic_self_assessment_not_measured",
    "missing": "outcome_missing",
    "unsourced": "claimed_outcome_no_source",
}
_PROVENANCE = frozenset(REASONS) | {"verified_observed"}
_KEYS = frozenset({"id", "provenance", "correct", "source_id"})
_MAX_ROWS = 10000
_MAX_ID = 128
_CREDENTIAL = re.compile(
    r"(?i)(sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{12,}"
    r"|xox[baprs]-[A-Za-z0-9-]{8,}|bearer\s+\S+|-----BEGIN"
    r"|(?:password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S+"
    r"|[A-Za-z0-9+/=_-]{40,})"
)

# Whole-token credential synonyms: refused as a token anywhere in an
# id/source_id, so "session-1" and "my_cookie" never bind or echo,
# while benign lookalikes (secretary, tokenizer, monkey, keyboard,
# author, task, risk) pass because matching is per-token, not substring.
_MARKER_TOKENS = frozenset({
    "session", "cookie", "private", "recovery", "signing", "master",
    "mnemonic", "seedphrase", "passphrase", "otp", "pin", "auth",
    "pwd", "credential", "credentials", "passcode", "passkey",
    "keypair", "privatekey", "refreshtoken", "seed", "passwd",
})
# Bare markers refused only as the whole id, so benign "token-1" works.
_BARE_MARKERS = frozenset({"apikey", "token", "secret", "password"})
_MARKER_PAIRS = frozenset({
    ("api", "key"), ("private", "key"), ("seed", "phrase"),
    ("pass", "phrase"), ("master", "key"), ("refresh", "token"),
})
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a",
                       "5": "s", "7": "t", "@": "a", "$": "s"})
_LEET_ALT = str.maketrans({"1": "l"})


def _credential_shaped(text: str) -> bool:
    if _CREDENTIAL.search(text):
        return True
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)
    tokens = [t.lower() for t in re.findall(r"[A-Za-z0-9@$]+", spaced)]
    variants = []
    for token in tokens:
        variants.append({token, token.translate(_LEET),
                         token.translate(_LEET).translate(_LEET_ALT),
                         token.translate(_LEET_ALT)})
    if any(v & _MARKER_TOKENS for v in variants):
        return True
    compact = "".join(tokens).translate(_LEET)
    if compact in _BARE_MARKERS or compact in _MARKER_TOKENS:
        return True
    plain = [t.translate(_LEET) for t in tokens]
    return any(pair in _MARKER_PAIRS
               for pair in zip(plain, plain[1:]))


def _clean(value: Any, limit: int = _MAX_ID) -> str | None:
    """Canonical exact text or None; never invokes caller code."""
    if type(value) is not str:
        return None
    text = unicodedata.normalize("NFKC", value).strip()
    if not text or len(text) > limit:
        return None
    if any(unicodedata.category(ch) in ("Cs", "Cc", "Cf") for ch in text):
        return None
    if all(unicodedata.combining(ch) for ch in text):
        return None
    if _credential_shaped(text):
        return None
    return text


def _excluded(row_id: Any, category: Any, reason: str, index: int) -> dict[str, Any]:
    return {"id": row_id, "category": category, "reason": reason,
            "score": None, "index": index}


def _invalid(reason: str) -> dict[str, Any]:
    return {"status": "invalid_input", "measured_accuracy": None,
            "measured_count": 0, "correct_count": 0, "total_rows": 0,
            "invalid_count": 1, "duplicate_count": 0, "conflict_count": 0,
            "excluded": [_excluded(None, None, reason, -1)]}


def census(rows: Any, verified_sources: Any = ()) -> dict[str, Any]:
    """Census forecast rows; only source-bound verified rows score."""
    if type(verified_sources) not in (list, tuple) or len(verified_sources) > _MAX_ROWS:
        return _invalid("invalid_verified_sources")
    sources: set[str] = set()
    for entry in verified_sources:
        cleaned = _clean(entry)
        if cleaned is None:
            return _invalid("invalid_verified_sources")
        sources.add(cleaned)
    if type(rows) not in (list, tuple):
        return _invalid("invalid_rows")
    if len(rows) > _MAX_ROWS:
        return _invalid("too_many_rows")

    seen: dict[str, tuple] = {}
    order: list[str] = []
    excluded: list[dict[str, Any]] = []
    invalid = duplicates = conflicts = 0
    conflicted: set[str] = set()

    for index, row in enumerate(rows):
        if type(row) is not dict or any(type(k) is not str for k in row):
            invalid += 1
            excluded.append(_excluded(None, None, "malformed_row", index))
            continue
        if not set(row) <= _KEYS:
            invalid += 1
            excluded.append(_excluded(_clean(row.get("id")), None,
                                      "unknown_fields", index))
            continue
        row_id = _clean(row.get("id"))
        if row_id is None:
            invalid += 1
            excluded.append(_excluded(None, None, "invalid_id", index))
            continue
        provenance = _clean(row.get("provenance"), 64)
        if provenance is None or provenance not in _PROVENANCE:
            invalid += 1
            excluded.append(_excluded(row_id, None,
                                      "invalid_provenance", index))
            continue
        correct = row.get("correct")
        if correct is not None and type(correct) is not bool:
            invalid += 1
            excluded.append(_excluded(row_id, provenance,
                                      "invalid_correct", index))
            continue
        source_id = None
        if "source_id" in row:
            source_id = _clean(row.get("source_id"))
            if source_id is None:
                invalid += 1
                excluded.append(_excluded(row_id, provenance,
                                          "invalid_source_id", index))
                continue
        record = (provenance, correct, source_id)
        if row_id in seen:
            if seen[row_id] == record:
                duplicates += 1
            elif row_id not in conflicted:
                conflicted.add(row_id)
                conflicts += 1
            continue
        seen[row_id] = record
        order.append(row_id)

    measured_correct = measured = 0
    for index, row_id in enumerate(order):
        provenance, correct, source_id = seen[row_id]
        if row_id in conflicted:
            excluded.append(_excluded(row_id, provenance,
                                      "conflicting_duplicate", index))
        elif provenance != "verified_observed":
            excluded.append(_excluded(row_id, provenance,
                                      REASONS[provenance], index))
        elif source_id is None or source_id not in sources:
            excluded.append(_excluded(
                row_id, provenance,
                "verified_observed_without_trusted_source", index))
        elif type(correct) is not bool:
            invalid += 1
            excluded.append(_excluded(row_id, provenance,
                                      "invalid_correct", index))
        else:
            measured += 1
            measured_correct += 1 if correct else 0

    if not measured:
        return {"status": "insufficient_data", "measured_accuracy": None,
                "measured_count": 0, "correct_count": 0,
                "total_rows": len(rows), "invalid_count": invalid,
                "duplicate_count": duplicates, "conflict_count": conflicts,
                "excluded": excluded}
    return {"status": "measured",
            "measured_accuracy": measured_correct / measured,
            "measured_count": measured, "correct_count": measured_correct,
            "total_rows": len(rows), "invalid_count": invalid,
            "duplicate_count": duplicates, "conflict_count": conflicts,
            "excluded": excluded}
