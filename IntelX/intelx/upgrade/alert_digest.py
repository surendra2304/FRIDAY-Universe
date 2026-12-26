"""UTP-071: route priority alerts and routine digest items."""
from __future__ import annotations
import copy, re, unicodedata
from datetime import datetime, timedelta
from typing import Any, Mapping
from urllib.parse import urlparse

RULES_VERSION = "utp071-v1"
_SECRET = re.compile(r"(secret|token|password|api[_-]?key)", re.I)

def _clean(value, limit):
    if type(value) is not str or len(value) > limit:
        return None
    cleaned = unicodedata.normalize("NFKC", value).strip()
    if not cleaned or len(cleaned) > limit or any(
            unicodedata.category(ch).startswith("C") for ch in cleaned):
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return cleaned

class AlertDigestRouter:
    def __init__(self, *, max_age: timedelta = timedelta(hours=24)) -> None:
        if type(max_age) is not timedelta or max_age <= timedelta(0):
            raise ValueError("max_age invalid")
        self.max_age = max_age
        self._seen: set[str] = set()
        self._digest_queue: list[dict[str, Any]] = []
        self._alerts: list[dict[str, Any]] = []
        self._digests: list[dict[str, Any]] = []
        self._skips: list[dict[str, Any]] = []

    @property
    def alerts(self): return copy.deepcopy(self._alerts)
    @property
    def digests(self): return copy.deepcopy(self._digests)
    @property
    def skips(self): return copy.deepcopy(self._skips)

    def _skip(self, event_id, reason):
        record = {"event_id": event_id, "reason": reason, "rules_version": RULES_VERSION}
        self._skips.append(record)
        return {"action": "skipped", **record}

    def process(self, item, *, now):
        if type(now) is not datetime:
            return self._skip(None, "invalid_now")
        if not isinstance(item, Mapping):
            return self._skip(None, "malformed_item")
        try:
            item = dict(item.items())
        except Exception:
            return self._skip(None, "malformed_item")
        event_id = _clean(item.get("event_id"), 512)
        if event_id is None:
            return self._skip(None, "missing_event_id")
        if event_id in self._seen:
            return self._skip(event_id, "replay_duplicate")
        if len(self._seen) >= 10000:
            return self._skip(event_id, "capacity_exceeded")
        link = _clean(item.get("link") or item.get("url") or item.get("source_url"), 2048)
        if link is None:
            return self._skip(event_id, "missing_source_link")
        parsed = urlparse(link)
        try:
            port = parsed.port
        except ValueError:
            port = -1
        if port == -1 or any(ch.isspace() for ch in link) or "@" in parsed.netloc or parsed.username or parsed.password or parsed.scheme != "https" or not parsed.netloc or _SECRET.search(link):
            self._seen.add(event_id)
            return self._skip(event_id, "invalid_source_link")
        title = _clean(item.get("title"), 512) if item.get("title") is not None else None
        if title is not None and _SECRET.search(title):
            title = None
        if item.get("title") is not None and title is None:
            self._seen.add(event_id)
            return self._skip(event_id, "invalid_title")
        observed = item.get("observed_at") or item.get("timestamp")
        if type(observed) is not datetime:
            self._seen.add(event_id)
            return self._skip(event_id, "missing_observed_at")
        if (observed.tzinfo is None) != (now.tzinfo is None):
            self._seen.add(event_id)
            return self._skip(event_id, "timezone_mismatch")
        if observed > now:
            self._seen.add(event_id)
            return self._skip(event_id, "future_observation")
        if now - observed > self.max_age:
            self._seen.add(event_id)
            return self._skip(event_id, "stale")
        material = item.get("material")
        priority = item.get("priority")
        priority_clean = _clean(priority, 64).casefold() if type(priority) is str else None
        if (material is not None and type(material) is not bool) or (
                priority is not None and priority_clean not in ("material", "routine")) or (
                material is not None and priority_clean is not None and
                (material is True) != (priority_clean == "material")):
            self._seen.add(event_id)
            return self._skip(event_id, "invalid_priority")
        self._seen.add(event_id)
        entry = {"event_id": event_id, "title": title, "link": link,
                 "observed_at": observed, "rules_version": RULES_VERSION}
        if material is True or priority_clean == "material":
            self._alerts.append(entry)
            return {"action": "instant_alert", **copy.deepcopy(entry)}
        self._digest_queue.append(entry)
        return {"action": "queued_for_digest", **copy.deepcopy(entry)}

    def flush_digest(self, *, now):
        if type(now) is not datetime or not self._digest_queue:
            return None
        if any(now < item["observed_at"] for item in self._digest_queue):
            return None
        digest = {"items": copy.deepcopy(self._digest_queue), "sent_at": now,
                  "rules_version": RULES_VERSION}
        self._digest_queue.clear()
        self._digests.append(copy.deepcopy(digest))
        return digest
