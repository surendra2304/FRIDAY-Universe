"""UTP-004: deliver cited research once to the correct consumers.

Fixture-scoped router: subscribed sinks each see exactly one relevant
event carrying source, observation time and correlation ID. Replay of
the same event ID is a no-op. Unsupported/unavailable sources are
labelled unverified and can never produce a verified finding.
Malformed input is rejected with a typed result, never a crash
(unhashable / non-mapping / non-finite guards).
"""
from __future__ import annotations

import copy
import math
import time
import re, unicodedata, urllib.parse as _up
from dataclasses import dataclass, field



def _credential_shaped(v):
    if type(v) is not str: return False
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")): return True
    if skeleton in ("key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def _safe_payload(v, depth=0):
    if depth > 4:
        return None
    if v is None or type(v) in (bool, int, float):
        return v
    if type(v) is str:
        return None if any(k in v.lower() for k in ("token", "secret", "password", "api_key", "apikey", "credential", "sk_live_", "eyj")) else (v[:4096] if _encodable(v) else None)
    if type(v) is list:
        return [_safe_payload(x, depth+1) for x in v[:100]]
    if type(v) is dict:
        return {k[:512]: _safe_payload(val, depth+1) for k, val in list(v.items())[:100] if type(k) is str and _encodable(k) and not any(x in k.lower() for x in ("token", "secret", "password", "api_key", "apikey", "credential", "sk_live_", "eyj"))}
    return None

def _encodable(v):
    try:
        v.encode("utf-8"); return True
    except UnicodeEncodeError:
        return False

def _safe_copy(v):
    return _safe_payload(v)

@dataclass
class CitedResearchRouter:
    subscriptions: dict = field(default_factory=dict)  # consumer -> set(topics)
    _seen: set = field(default_factory=set)
    _sinks: dict = field(default_factory=dict)  # consumer -> [deliveries]
    _unverified: list = field(default_factory=list)

    def subscribe(self, consumer, topics):
        if type(consumer) is not str or not consumer.strip() or len(consumer) > 512 or consumer != consumer.strip() or not consumer.isascii():
            return {"accepted": False, "reason": "invalid_consumer"}
        if not isinstance(topics, (list, tuple, set)) or len(topics) > 100 or not all(
            type(t) is str and t.strip() and len(t) <= 512 and t == t.strip() and t.isascii() for t in topics
        ):
            return {"accepted": False, "reason": "invalid_topics"}
        consumer = consumer.strip()
        topics = [t.strip() for t in topics]
        self.subscriptions.setdefault(consumer, set()).update(topics)
        self._sinks.setdefault(consumer, [])
        return {"accepted": True, "consumer": consumer,
                "topics": sorted(self.subscriptions[consumer])}

    def ingest(self, event):
        if type(event) is not dict:
            return {"accepted": False, "reason": "invalid_event"}
        event_id = event.get("event_id")
        topic = event.get("topic")
        source = event.get("source")
        observed = event.get("observed_at")
        correlation = event.get("correlation_id")
        if type(event_id) is not str or not event_id.strip() or len(event_id) > 512 or event_id != event_id.strip() or not event_id.isascii():
            return {"accepted": False, "reason": "invalid_event_id"}
        try:
            event_id.encode("utf-8")
        except UnicodeEncodeError:
            return {"accepted": False, "reason": "invalid_event_id"}
        event_id, topic, source, correlation = (event_id.strip(),
            topic.strip() if type(topic) is str else topic,
            source.strip() if type(source) is str else source,
            correlation.strip() if type(correlation) is str else correlation)
        if any(_credential_shaped(v) for v in (event_id, source, correlation) if type(v) is str):
            return {"accepted": False, "reason": "invalid_event_id"}
        if event_id in self._seen:
            return {"accepted": True, "duplicate": True, "delivered_to": []}
        if type(topic) is not str or not topic.strip() or len(topic) > 512 or topic != topic.strip():
            return {"accepted": False, "reason": "invalid_topic"}
        if type(source) is not str or not source.strip() or len(source) > 512 or source != source.strip():
            return {"accepted": False, "reason": "invalid_source"}
        try:
            source.encode("utf-8"); topic.encode("utf-8")
        except UnicodeEncodeError:
            return {"accepted": False, "reason": "invalid_source"}
        if type(observed) not in (int, float) or type(observed) is bool \
                or (type(observed) is float and not math.isfinite(observed)) \
                or abs(observed) > 4102444800:
            return {"accepted": False, "reason": "invalid_observed_at"}
        if observed < 0 or observed > time.time() + 300:
            return {"accepted": False, "reason": "invalid_observed_at"}
        if type(correlation) is not str or not correlation.strip() or len(correlation) > 512 or correlation != correlation.strip():
            return {"accepted": False, "reason": "invalid_correlation_id"}
        supported = event.get("source_supported") is True
        available = event.get("source_available") is True
        if not (supported and available):
            record = {"event_id": event_id, "topic": topic, "source": source,
                      "observed_at": observed, "correlation_id": correlation,
                      "verified": False, "label": "unverified"}
            self._unverified.append(record)
            return {"accepted": True, "duplicate": False, "verified": False,
                    "label": "unverified", "delivered_to": []}
        self._seen.add(event_id)
        delivery = {"event_id": event_id, "topic": topic, "source": source,
                    "observed_at": observed, "correlation_id": correlation,
                    "verified": True,
                    "payload": _safe_payload(event.get("payload"))}
        delivered = []
        for consumer, topics in self.subscriptions.items():
            if topic in topics:
                self._sinks.setdefault(consumer, []).append(_safe_copy(delivery))
                delivered.append(consumer)
        return {"accepted": True, "duplicate": False, "verified": True,
                "delivered_to": sorted(delivered)}

    def retrieve(self, consumer, topic=None):
        if type(consumer) is not str or not consumer.strip() or consumer != consumer.strip():
            return []
        if topic is not None and (type(topic) is not str or topic != topic.strip()):
            return []
        items = self._sinks.get(consumer, [])
        if topic is not None:
            items = [i for i in items if i["topic"] == topic]
        return _safe_copy(items)

    def trace(self, consumer):
        """All subscribed observations for a consumer, in delivery order."""
        return self.retrieve(consumer)

    def unverified(self):
        return _safe_copy(self._unverified)
