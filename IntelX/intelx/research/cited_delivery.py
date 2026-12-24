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
from dataclasses import dataclass, field


@dataclass
class CitedResearchRouter:
    subscriptions: dict = field(default_factory=dict)  # consumer -> set(topics)
    _seen: set = field(default_factory=set)
    _sinks: dict = field(default_factory=dict)  # consumer -> [deliveries]
    _unverified: list = field(default_factory=list)

    def subscribe(self, consumer, topics):
        if not isinstance(consumer, str) or not consumer.strip():
            return {"accepted": False, "reason": "invalid_consumer"}
        if not isinstance(topics, (list, tuple, set)) or not all(
            isinstance(t, str) and t.strip() for t in topics
        ):
            return {"accepted": False, "reason": "invalid_topics"}
        consumer = consumer.strip()
        topics = [t.strip() for t in topics]
        self.subscriptions.setdefault(consumer, set()).update(topics)
        self._sinks.setdefault(consumer, [])
        return {"accepted": True, "consumer": consumer,
                "topics": sorted(self.subscriptions[consumer])}

    def ingest(self, event):
        if not isinstance(event, dict):
            return {"accepted": False, "reason": "invalid_event"}
        event_id = event.get("event_id")
        topic = event.get("topic")
        source = event.get("source")
        observed = event.get("observed_at")
        correlation = event.get("correlation_id")
        if not isinstance(event_id, str) or not event_id.strip():
            return {"accepted": False, "reason": "invalid_event_id"}
        event_id, topic, source, correlation = (event_id.strip(),
            topic.strip() if isinstance(topic, str) else topic,
            source.strip() if isinstance(source, str) else source,
            correlation.strip() if isinstance(correlation, str) else correlation)
        if event_id in self._seen:
            return {"accepted": True, "duplicate": True, "delivered_to": []}
        if not isinstance(topic, str) or not topic.strip():
            return {"accepted": False, "reason": "invalid_topic"}
        if not isinstance(source, str) or not source.strip():
            return {"accepted": False, "reason": "invalid_source"}
        if isinstance(observed, bool) or not isinstance(observed, (int, float)) \
                or (isinstance(observed, float) and not math.isfinite(observed)) \
                or (isinstance(observed, int) and abs(observed) > 10**15):
            return {"accepted": False, "reason": "invalid_observed_at"}
        if observed < 0 or observed > time.time() + 300:
            return {"accepted": False, "reason": "invalid_observed_at"}
        if not isinstance(correlation, str) or not correlation.strip():
            return {"accepted": False, "reason": "invalid_correlation_id"}
        supported = event.get("source_supported") is True
        available = event.get("source_available") is True
        self._seen.add(event_id)
        if not (supported and available):
            record = {"event_id": event_id, "topic": topic, "source": source,
                      "observed_at": observed, "correlation_id": correlation,
                      "verified": False, "label": "unverified"}
            self._unverified.append(record)
            return {"accepted": True, "duplicate": False, "verified": False,
                    "label": "unverified", "delivered_to": []}
        delivery = {"event_id": event_id, "topic": topic, "source": source,
                    "observed_at": observed, "correlation_id": correlation,
                    "verified": True,
                    "payload": copy.deepcopy(event.get("payload"))}
        delivered = []
        for consumer, topics in self.subscriptions.items():
            if topic in topics:
                self._sinks.setdefault(consumer, []).append(copy.deepcopy(delivery))
                delivered.append(consumer)
        return {"accepted": True, "duplicate": False, "verified": True,
                "delivered_to": sorted(delivered)}

    def retrieve(self, consumer, topic=None):
        if not isinstance(consumer, str) or not consumer.strip():
            return []
        consumer = consumer.strip()
        if isinstance(topic, str):
            topic = topic.strip()
        items = self._sinks.get(consumer, [])
        if topic is not None:
            items = [i for i in items if i["topic"] == topic]
        return copy.deepcopy(items)

    def trace(self, consumer):
        """All subscribed observations for a consumer, in delivery order."""
        return self.retrieve(consumer)

    def unverified(self):
        return copy.deepcopy(self._unverified)
