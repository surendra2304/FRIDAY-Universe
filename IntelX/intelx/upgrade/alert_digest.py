"""UTP-071: route priority alerts and routine digest items.

Versioned fixture rules classify each item: material items produce one
instant alert, routine items queue for a digest flushed at the digest
boundary. Replays (seen event IDs) and stale items are suppressed with
a recorded reason and produce no additional sends. The sink is a mock
list only — no real messages are sent and no production switch exists
here. Urgency and source links are never invented: an item without a
source link is skipped with a reason.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Mapping

RULES_VERSION = "utp071-v1"


class AlertDigestRouter:
    def __init__(self, *, max_age: timedelta = timedelta(hours=24)) -> None:
        self.max_age = max_age
        self._seen: set[str] = set()
        self._digest_queue: list[dict[str, Any]] = []
        self.alerts: list[dict[str, Any]] = []      # mock sink
        self.digests: list[dict[str, Any]] = []     # mock sink
        self.skips: list[dict[str, Any]] = []

    def _skip(self, item: Mapping[str, Any], reason: str) -> dict[str, Any]:
        record = {"event_id": item.get("event_id"), "reason": reason,
                  "rules_version": RULES_VERSION}
        self.skips.append(record)
        return {"action": "skipped", **record}

    def process(self, item: Mapping[str, Any], *, now: datetime) -> dict[str, Any]:
        if not isinstance(item, Mapping):
            return {"action": "skipped", "event_id": None,
                    "reason": "malformed_item", "rules_version": RULES_VERSION}
        event_id = item.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            return self._skip(item, "missing_event_id")
        event_id = event_id.strip()
        if event_id in self._seen:
            return self._skip(item, "replay_duplicate")
        link = item.get("link") or item.get("url") or item.get("source_url")
        if not isinstance(link, str) or not link.strip():
            return self._skip(item, "missing_source_link")
        link = link.strip()
        observed = item.get("observed_at") or item.get("timestamp")
        if not isinstance(observed, datetime):
            self._seen.add(event_id)
            return self._skip(item, "missing_observed_at")
        if (observed.tzinfo is None) != (now.tzinfo is None):
            self._seen.add(event_id)
            return self._skip(item, "timezone_mismatch")
        if observed > now:
            self._seen.add(event_id)
            return self._skip(item, "future_observation")
        if now - observed > self.max_age:
            self._seen.add(event_id)
            return self._skip(item, "stale")
        self._seen.add(event_id)
        entry = {"event_id": event_id, "title": item.get("title"),
                 "link": link, "observed_at": observed,
                 "rules_version": RULES_VERSION}
        if item.get("material") is True or item.get("priority") == "material":
            self.alerts.append(entry)
            return {"action": "instant_alert", **entry}
        self._digest_queue.append(entry)
        return {"action": "queued_for_digest", **entry}

    def flush_digest(self, *, now: datetime) -> dict[str, Any] | None:
        if not self._digest_queue:
            return None
        digest = {"items": list(self._digest_queue), "sent_at": now,
                  "rules_version": RULES_VERSION}
        self._digest_queue.clear()
        self.digests.append(digest)
        return digest
