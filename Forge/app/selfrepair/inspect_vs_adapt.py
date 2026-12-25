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
from typing import Any, Mapping

_PERMITTED_LICENSES = {"MIT", "Apache-2.0", "BSD-3-Clause"}


def inspect_utility(card: Mapping[str, Any]) -> dict[str, Any]:
    """Read-only suitability view from declared metadata only."""
    return {
        "utility_id": card.get("utility_id").strip() if isinstance(card.get("utility_id"), str) else card.get("utility_id"),
        "inputs": list(card.get("inputs") or []),
        "capabilities": list(card.get("capabilities") or []),
        "license": card.get("license") or "unknown",
        "relevance": card.get("relevance"),
        "inspect_authorized": card.get("inspect_authorized") is True,
        "adapt_permitted": _adapt_permitted(card),
        "read_only": True,
    }


def _valid_id(card: Mapping[str, Any]) -> bool:
    uid = card.get("utility_id")
    return isinstance(uid, str) and bool(uid.strip())


def _adapt_permitted(card: Mapping[str, Any]) -> bool:
    return bool(
        _valid_id(card)
        and card.get("owned") is True
        and card.get("adapt_authorized") is True
        and card.get("license") in _PERMITTED_LICENSES
        and card.get("reference_only", False) is False)


def adapt_utility(
    card: Mapping[str, Any], *, artifact_text: str,
) -> dict[str, Any]:
    """Produce the known artifact only for a permitted local utility."""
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
                "utility_id": card.get("utility_id")}
    digest = hashlib.sha256(artifact_text.encode()).hexdigest()
    expected = card.get("expected_digest")
    if not isinstance(expected, str) or not expected.strip():
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "missing_expected_digest"}
    if digest != expected:
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "digest_mismatch", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": card.get("utility_id")}
    return {"adapted": True, "artifact": artifact_text, "digest": digest,
            "reason": "permitted_local_utility", "transferred": False,
            "activated": False, "read_only": False,
            "utility_id": card.get("utility_id")}
