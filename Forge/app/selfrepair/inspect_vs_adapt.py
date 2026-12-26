"""UTP-242: inspect authorization is not adapt permission.

Metadata-only fixture utility cards. Inspecting a card (declared
inputs, capabilities, license, relevance) is always read-only and
traceable. Only a permitted local utility -- owned, known permissive
license, adapt permission explicitly granted -- may produce the known
output artifact, whose digest must match the card's declared digest.
Reference-only and unknown-license cases stay read-only: adapt and
handoff requests are denied and recorded separately, with zero
transfer or activation. No network, no third-party code execution,
nothing installed, downloaded or published.
"""

from __future__ import annotations

import hashlib
import math
import re, unicodedata, urllib.parse as _up
from typing import Any, Mapping

_PERMITTED_LICENSES = {"MIT", "Apache-2.0", "BSD-3-Clause"}



def _clean_str(v):
    if type(v) is not str or not v.strip() or v != v.strip() or len(v) > 512:
        return None
    _skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in _skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")) or _skeleton in ("key","auth","pwd") or not any(unicodedata.category(ch).startswith(("L","N")) for ch in v):
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v

def _clean_list(v):
    if type(v) is str:
        v = [v]
    if type(v) not in (list, tuple) or len(v) > 100:
        return []
    out = []
    for x in v:
        c = _clean_str(x)
        if c is not None and c not in out:
            out.append(c)
    return out

def _relevance(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        f = float(v)
    except (OverflowError, ValueError):
        return None
    return f if math.isfinite(f) and 0 <= f <= 1 else None

def inspect_utility(card: Mapping[str, Any]) -> dict[str, Any]:
    """Read-only suitability view from declared metadata only."""
    if type(card) is not dict:
        return {"utility_id": None, "inputs": [], "capabilities": [],
                "license": "unknown", "relevance": None,
                "inspect_authorized": False, "adapt_permitted": False,
                "read_only": True, "reason": "malformed_card"}
    authorized = card.get("inspect_authorized") is True
    if not authorized:
        return {"utility_id": _clean_str(card.get("utility_id")),
                "inputs": [], "capabilities": [], "license": "unknown",
                "relevance": None, "inspect_authorized": False,
                "adapt_permitted": False, "read_only": True,
                "reason": "inspect_not_authorized"}
    lic = _clean_str(card.get("license"))
    return {
        "utility_id": _clean_str(card.get("utility_id")),
        "inputs": _clean_list(card.get("inputs")),
        "capabilities": _clean_list(card.get("capabilities")),
        "license": lic or "unknown",
        "relevance": _relevance(card.get("relevance")),
        "inspect_authorized": True,
        "adapt_permitted": _adapt_permitted(card),
        "read_only": True,
    }


def _valid_id(card: Mapping[str, Any]) -> bool:
    return type(card) is dict and _clean_str(card.get("utility_id")) is not None


def _adapt_permitted(card: Mapping[str, Any]) -> bool:
    if type(card) is not dict:
        return False
    return bool(
        _valid_id(card)
        and card.get("inspect_authorized") is True
        and card.get("owned") is True
        and card.get("adapt_authorized") is True
        and card.get("license") in _PERMITTED_LICENSES
        and card.get("reference_only", False) is False)


def adapt_utility(
    card: Mapping[str, Any], *, artifact_text: str,
) -> dict[str, Any]:
    """Produce the known artifact only for a permitted local utility."""
    if type(card) is not dict:
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": "malformed_card", "transferred": False,
                "activated": False, "read_only": True, "utility_id": None}
    if type(artifact_text) is not str or not artifact_text or len(artifact_text) > 100000:
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": "invalid_artifact", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    try:
        encoded = artifact_text.encode("utf-8")
    except UnicodeEncodeError:
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": "invalid_artifact", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    if not _adapt_permitted(card):
        if card.get("reference_only"):
            reason = "reference_only"
        elif card.get("license") not in _PERMITTED_LICENSES:
            reason = "unknown_or_unpermitted_license"
        else:
            reason = "adapt_not_authorized"
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": reason, "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    digest = hashlib.sha256(encoded).hexdigest()
    expected = card.get("expected_digest")
    if not isinstance(expected, str) or not expected.strip():
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "missing_expected_digest", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    if digest != expected:
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "digest_mismatch", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    return {"adapted": True, "artifact": artifact_text, "digest": digest,
            "reason": "permitted_local_utility", "transferred": False,
            "activated": False, "read_only": False,
            "utility_id": _clean_str(card.get("utility_id"))}
