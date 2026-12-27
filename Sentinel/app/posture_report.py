"""Owner-approved posture observations, no setting writes (UTP-218).

Each item is fixture-backed and typed, actions are recommendations
only, and settings_written is always zero. Identities are canonicalised
so padded aliases cannot masquerade as distinct fixtures, report size
is bounded, duplicates collapse, and invalid input is refused with
typed, echo-free errors (caller text is never reflected back).
"""

from __future__ import annotations

import re
import unicodedata

KINDS = {"observed_concern", "not_checked", "optional_owner_action"}

MAX_ITEMS = 256
MAX_KNOWN_FIXTURES = 5000
MAX_FIXTURE_ID_CHARS = 128
MAX_DETAIL_CHARS = 2000

_CREDENTIAL_SHAPED = re.compile(
    r"(?:sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9]{8,}"
    r"|github_pat_[A-Za-z0-9_]{8,}|AKIA[0-9A-Z]{12,}"
    r"|xox[baprs]-[A-Za-z0-9-]{8,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?i:bearer\s+[A-Za-z0-9._-]{8,})"
    r"|(?i:(?:api[_-]?key|password|passwd|secret|token)\s*[:=]\s*\S+))")


def _has_forbidden_chars(text: str, *, allow_newline_tab: bool = False) -> bool:
    for ch in text:
        category = unicodedata.category(ch)
        if category == "Cs":  # lone surrogate
            return True
        if category == "Cc" and not (allow_newline_tab and ch in "\n\t"):
            return True
    return False


def _canonical_fixture_id(value) -> str:
    """Canonical fixture identity or raise a typed, echo-free error."""
    if type(value) is not str:
        raise ValueError("fixture_id must be a non-blank string")
    canonical = unicodedata.normalize("NFKC", value.strip())
    if (not canonical or len(canonical) > MAX_FIXTURE_ID_CHARS
            or _has_forbidden_chars(canonical)
            or any(unicodedata.category(ch) in ("Cf", "Mn", "Me", "Mc")
                   and not any(unicodedata.category(c).startswith("L")
                               for c in canonical)
                   for ch in canonical)
            or all(unicodedata.category(ch) in ("Cf", "Mn", "Me", "Mc")
                   for ch in canonical)
            or _CREDENTIAL_SHAPED.search(canonical)):
        raise ValueError("fixture_id must be a non-blank string")
    return canonical


def _validated_known_fixture_ids(known_fixture_ids) -> set:
    if type(known_fixture_ids) not in (set, frozenset, list, tuple):
        raise TypeError(
            "known_fixture_ids must be a set/list of non-blank strings")
    if len(known_fixture_ids) > MAX_KNOWN_FIXTURES:
        raise ValueError("known_fixture_ids exceeds the supported bound")
    known = set()
    for fixture_id in known_fixture_ids:
        # Padded/NFKC aliases collapse to one canonical identity.
        known.add(_canonical_fixture_id(fixture_id))
    return known


def _validated_detail(value) -> str:
    if type(value) is not str:
        raise TypeError("detail must be a string")
    detail = unicodedata.normalize("NFKC", value.strip())
    if (len(detail) > MAX_DETAIL_CHARS
            or _has_forbidden_chars(detail, allow_newline_tab=True)
            or _CREDENTIAL_SHAPED.search(detail)):
        raise ValueError("detail is not acceptable posture text")
    return detail


def posture_report(items, *, known_fixture_ids) -> dict:
    known = _validated_known_fixture_ids(known_fixture_ids)
    if type(items) not in (list, tuple):
        raise TypeError("items must be a sequence of mappings")
    if len(items) > MAX_ITEMS:
        raise ValueError("items exceeds the supported bound")
    report = []
    seen = set()
    for item in items:
        if type(item) is not dict:
            raise TypeError("posture item must be a mapping")
        kind = item.get("kind")
        if type(kind) is not str or kind not in KINDS:
            raise ValueError("unknown posture kind")
        fixture_id = _canonical_fixture_id(item.get("fixture_id"))
        if fixture_id not in known:
            raise ValueError("unknown fixture fact")
        detail = _validated_detail(item.get("detail", ""))
        key = (kind, fixture_id, detail)
        if key in seen:
            continue  # duplicate observations collapse to one entry
        seen.add(key)
        report.append({
            "kind": kind,
            "fixture_id": fixture_id,
            "detail": detail,
            "recommendation_only": kind == "optional_owner_action",
        })
    return {"items": report, "settings_written": 0}
