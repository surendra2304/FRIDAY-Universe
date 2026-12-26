"""UTP-110: synthesis prompt budget enforced without losing provenance.

Every accepted prompt is within the declared configured limit and
retains required provenance (source links / citations). Oversized or
missing-policy cases report a typed limited result instead of silently
dropping necessary evidence. No real provider is contacted; the
historical budget number is never treated as unchanged configuration:
the limit must be supplied explicitly by the caller.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Optional


def _limited(reason: str, *, limit: Optional[int], length: int) -> dict[str, Any]:
    return {
        "status": "limited",
        "reason": reason,
        "prompt": None,
        "length": length,
        "limit": limit,
        "provenance": [],
        "supported_claims_linked": False,
    }


def build_synthesis_prompt(
    excerpts: Iterable[Mapping[str, Any]],
    *,
    configured_limit: Optional[int],
    required_citation: Optional[str] = None,
) -> dict[str, Any]:
    """Build a prompt from permitted excerpts under an explicit limit.

    Each excerpt is {"text": str, "source": str}. The serialized
    prompt carries each excerpt with its source link. If the whole
    serialized prompt exceeds the limit, or the required citation is
    absent, a typed limited result is returned and no evidence is
    silently dropped to make it fit.
    """
    if excerpts is None or isinstance(excerpts, (str, bytes, Mapping)):
        return _limited("no_evidence_excerpts",
                        limit=configured_limit, length=0)
    try:
        rows = list(excerpts)
    except TypeError:
        return _limited("malformed_excerpts",
                        limit=configured_limit, length=0)
    if not rows:
        return _limited("no_evidence_excerpts",
                        limit=configured_limit, length=0)
    parts = []
    provenance = []
    for row in rows:
        if not isinstance(row, Mapping):
            return _limited("malformed_excerpt_row",
                            limit=configured_limit, length=0)
        raw_text, raw_source = row.get("text"), row.get("source")
        if not isinstance(raw_text, str) or not isinstance(raw_source, str):
            return _limited("missing_text_or_provenance",
                            limit=configured_limit, length=0)
        text = raw_text.strip()
        source = raw_source.strip()
        if not text or not source:
            return _limited("missing_text_or_provenance",
                            limit=configured_limit, length=0)
        parts.append(f"{text} [{source}]")
        provenance.append(source)
    prompt = "\n".join(parts)
    length = len(prompt)
    if configured_limit is None or not isinstance(configured_limit, int) \
            or isinstance(configured_limit, bool) or configured_limit <= 0:
        return _limited("unknown_or_invalid_limit",
                        limit=None, length=length)
    if required_citation is not None and (
            not isinstance(required_citation, str)
            or not required_citation.strip()
            or required_citation.strip() not in provenance):
        return _limited("required_citation_missing",
                        limit=configured_limit, length=length)
    if length > configured_limit:
        return _limited("oversized_for_limit",
                        limit=configured_limit, length=length)
    return {
        "status": "accepted",
        "reason": "within_limit_provenance_retained",
        "prompt": prompt,
        "length": length,
        "limit": configured_limit,
        "provenance": provenance,
        "supported_claims_linked": bool(provenance) and all(
            f"[{src}]" in prompt for src in provenance),
    }


def synthesis_receipt(result: Mapping[str, Any], *,
                      synthesis_ok: bool) -> dict[str, Any]:
    """Answer receipt: failed synthesis is typed, never a success."""
    if not isinstance(result, Mapping) or result.get("status") != "accepted":
        return {"status": "limited",
                "reason": result.get("reason") if isinstance(result, Mapping) else "malformed_result",
                "provenance": [], "supported_claims_linked": False}
    if type(synthesis_ok) is not bool:
        return {"status": "limited", "reason": "invalid_synthesis_ok",
                "provenance": [], "supported_claims_linked": False}
    if not synthesis_ok:
        return {"status": "synthesis_failed",
                "reason": "synthesis_failed",
                "provenance": list(result.get("provenance") or ()),
                "supported_claims_linked": False}
    return {"status": "complete", "reason": "synthesis_complete",
            "provenance": list(result.get("provenance") or ()),
            "supported_claims_linked": bool(
                result.get("supported_claims_linked"))}
