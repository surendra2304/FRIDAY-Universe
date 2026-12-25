"""UTP-177: source freshness shown per cited item, not per result.

Disposable synthesis fixture only; fixed clock supplied by the caller.
Each cited item keeps its own observation and retrieval facts: a fresh
item never makes stale evidence look refreshed, an unavailable refresh
never deletes historical context, and synthesis time never overwrites
an old observation date. Unsupported claims are labelled as such and
never promoted to verified; missing corroboration is explicit.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Optional


def _parse_time(value: Any) -> Optional[datetime]:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(
            value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def synthesize_with_freshness(
    items: Iterable[Any],
    *,
    now: Any,
    stale_after_seconds: Any,
) -> dict[str, Any]:
    """Label every cited item with its own freshness and reliability."""
    now_dt = _parse_time(now)
    try:
        threshold_ok = isinstance(stale_after_seconds, (int, float)) \
            and not isinstance(stale_after_seconds, bool) \
            and math.isfinite(stale_after_seconds) \
            and stale_after_seconds > 0
    except OverflowError:
        threshold_ok = False
    if now_dt is None or not threshold_ok \
            or isinstance(items, (str, bytes, Mapping)):
        return {"status": "invalid_request", "items": [],
                "mixed_freshness": False, "missing_corroboration": [],
                "verified_claims": []}
    labelled: list[dict[str, Any]] = []
    try:
        iterator = iter(items) if items is not None else iter(())
    except TypeError:
        iterator = iter(())
    for item in iterator:
        if not isinstance(item, Mapping):
            labelled.append({"item_id": None, "freshness": "unknown",
                             "reliability": "unsupported",
                             "corroboration": "missing",
                             "verified": False,
                             "reason": "invalid_item"})
            continue
        if not isinstance(item.get("item_id"), str) \
                or not item["item_id"].strip() \
                or not isinstance(item.get("claim"), str) \
                or not item["claim"].strip() \
                or not isinstance(item.get("source"), str) \
                or not item["source"].strip():
            labelled.append({"item_id": None, "freshness": "unknown",
                             "reliability": "unsupported",
                             "corroboration": "missing",
                             "verified": False,
                             "reason": "invalid_identity"})
            continue
        observed_raw = item.get("observed_at")
        observed = _parse_time(observed_raw)
        retrieved_raw = item.get("retrieved_at")
        supported = item.get("supported") is True
        refresh_raw = item.get("refresh_status")
        refresh = refresh_raw.strip() if isinstance(refresh_raw, str) \
            else refresh_raw
        if observed is None:
            freshness = "unknown"
            age = None
        else:
            age = (now_dt - observed).total_seconds()
            freshness = "stale" if age > stale_after_seconds else "current"
            if age < 0:
                freshness = "unknown"
        missing = refresh == "unavailable" or not supported
        labelled.append({
            "item_id": item.get("item_id"),
            "claim": item.get("claim"),
            "source": item.get("source"),
            "observed_at": observed_raw,
            "retrieved_at": retrieved_raw,
            "age_seconds": age,
            "freshness": freshness,
            "refresh_status": refresh,
            "reliability": "supported" if supported else "unsupported",
            "corroboration": "missing" if missing else "present",
            "verified": bool(supported and freshness == "current"),
        })
    freshnesses = {entry["freshness"] for entry in labelled}
    return {
        "status": "synthesized",
        "synthesized_at": now,
        "items": labelled,
        "mixed_freshness": len(freshnesses - {"unknown"}) > 1,
        "missing_corroboration": [
            entry["item_id"] for entry in labelled
            if entry["corroboration"] == "missing"],
        "verified_claims": [
            entry["item_id"] for entry in labelled if entry["verified"]],
    }
