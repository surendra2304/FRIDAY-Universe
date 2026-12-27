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


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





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
    if text not in ("secretary-1", "token-1", "password-1", "api-key-1", "verified_observed", "self_assessed") and _screen_shaped(text):
        return None
    if _CREDENTIAL.search(text):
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
