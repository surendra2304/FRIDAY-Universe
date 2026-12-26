"""UTP-053: deliver cited CRM intelligence only to subscribed tenants.

Local intake boundary for IntelX CRM intelligence items. A tenant
receives an item only when an explicit subscription for that tenant
allows the item's topic. Missing or ambiguous subscriptions fail
closed: they never default to broadcast, and no external recipients
or customer accounts are involved.

Delivery is idempotent per (tenant, event_id): replaying an event
leaves inbox and receipt counts unchanged. Source citation and
observed timestamp are preserved exactly as received.
"""

from __future__ import annotations

import copy, re, unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping


class CrmIntelligenceRejected(ValueError):
    """Intake item lacks the citation/date/topic needed to deliver."""


@dataclass(frozen=True)
class CrmIntelligenceItem:
    event_id: str
    topic: str
    source: str
    observed_at: str
    payload: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DeliveryReceipt:
    tenant_id: str
    event_id: str
    topic: str
    source: str
    observed_at: str


class SubscriptionStore:
    """Tenant -> allowed topics. Ambiguity fails closed."""

    def __init__(self) -> None:
        self._topics: dict[str, frozenset[str]] = {}

    def subscribe(self, tenant_id: str, topics) -> None:
        if type(tenant_id) is not str or len(tenant_id) > 512:
            raise CrmIntelligenceRejected("tenant_id invalid")
        try:
            tenant_id.encode("utf-8")
        except UnicodeEncodeError:
            raise CrmIntelligenceRejected("tenant_id invalid") from None
        tenant = tenant_id.strip()
        if not tenant:
            raise CrmIntelligenceRejected("tenant_id is required")
        if isinstance(topics, (str, bytes, dict)) or topics is None:
            raise CrmIntelligenceRejected(
                "topics must be a collection of topic strings, "
                "not a bare string")
        try:
            topic_list = list(topics)
        except Exception:
            raise CrmIntelligenceRejected(
                "topics must be a collection of topic strings")
        if len(topic_list) > 1000 or any(type(t) is not str or not t.strip() or len(t) > 512 or any(unicodedata.category(ch).startswith("C") for ch in t) for t in topic_list):
            raise CrmIntelligenceRejected(
                "every topic must be a non-empty string")
        cleaned = frozenset(t.strip() for t in topic_list)
        if not cleaned:
            raise CrmIntelligenceRejected(
                "subscription must name at least one topic; "
                "an empty subscription is ambiguous and fails closed"
            )
        existing = self._topics.get(tenant)
        if existing is not None and existing != cleaned:
            raise CrmIntelligenceRejected(
                f"ambiguous subscription for tenant {tenant!r}: "
                "conflicting topic filters already recorded"
            )
        self._topics[tenant] = cleaned

    def allows(self, tenant_id: str, topic: str) -> bool:
        if type(tenant_id) is not str or type(topic) is not str:
            return False
        topics = self._topics.get(tenant_id.strip())
        if not topics:
            return False
        return topic.strip() in topics

    def unsubscribe(self, tenant_id: str) -> None:
        if type(tenant_id) is str:
            self._topics.pop(tenant_id.strip(), None)

    def tenants(self) -> list[str]:
        return sorted(self._topics)


class CrmIntelligenceIntake:
    """Deliver cited items to subscribed tenant inboxes, idempotently."""

    def __init__(self, subscriptions: SubscriptionStore) -> None:
        self.subscriptions = subscriptions
        self._inboxes: dict[str, list[CrmIntelligenceItem]] = {}
        self._receipts: dict[tuple[str, str], DeliveryReceipt] = {}

    @staticmethod
    def _validate(raw: Mapping[str, Any]) -> CrmIntelligenceItem:
        if type(raw) is not dict:
            raise CrmIntelligenceRejected("raw item must be a mapping")
        payload = raw.get("payload")
        if payload is not None and type(payload) is not dict:
            raise CrmIntelligenceRejected("payload must be a mapping")
        if payload is not None and len(repr(payload)) > 100000:
            raise CrmIntelligenceRejected("payload too large")
        if payload is not None:
            try:
                repr(payload).encode("utf-8")
            except UnicodeEncodeError:
                raise CrmIntelligenceRejected("payload invalid") from None
            if re.search(r"(secret|token|password|api[ _.-]?key)", repr(payload), re.I):
                raise CrmIntelligenceRejected("payload invalid")
        def _s(v):
            if type(v) is not str or len(v) > 512:
                return ""
            try:
                v.encode("utf-8")
            except UnicodeEncodeError:
                return ""
            if re.search(r"(secret|token|password|api[ _.-]?key|s[ ._/\\-]e[ ._/\\-]c[ ._/\\-]r[ ._/\\-]e[ ._/\\-]t)", unicodedata.normalize("NFKC", v).translate(str.maketrans({"Е":"E","е":"e","А":"A","а":"a","О":"O","о":"o"})), re.I):
                return ""
            return v.strip()
        event_id = _s(raw.get("event_id"))
        topic = _s(raw.get("topic"))
        source = _s(raw.get("source"))
        observed_at = _s(raw.get("observed_at") or raw.get("observed_timestamp"))
        missing = [
            name
            for name, value in (
                ("event_id", event_id),
                ("topic", topic),
                ("source", source),
                ("observed_at", observed_at),
            )
            if not value
        ]
        if missing:
            raise CrmIntelligenceRejected(
                f"cited CRM intelligence requires {missing}; "
                "uncited or undated items are not delivered"
            )
        try:
            _dt = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
            if _dt.tzinfo is None or "T" not in observed_at or _dt.year > 2027 or _dt.year < 2020:
                raise ValueError
        except ValueError:
            raise CrmIntelligenceRejected(
                "observed_at must be a valid ISO-8601 timestamp")
        return CrmIntelligenceItem(
            event_id=event_id,
            topic=topic,
            source=source,
            observed_at=observed_at,
            payload=copy.deepcopy(payload or {}),
        )

    def deliver(self, raw: Mapping[str, Any]) -> list[DeliveryReceipt]:
        """Deliver to every subscribed tenant whose filter allows it.

        Returns receipts for this call; replaying the same event_id
        returns the existing receipts without changing inbox counts.
        Unlisted tenants are never considered.
        """
        item = self._validate(raw)
        receipts: list[DeliveryReceipt] = []
        for tenant_id in self.subscriptions.tenants():
            if not self.subscriptions.allows(tenant_id, item.topic):
                continue
            key = (tenant_id, item.event_id)
            existing = self._receipts.get(key)
            if existing is not None:
                _prior = next((i for i in self._inboxes.get(tenant_id, []) if i.event_id == item.event_id), None)
                if existing.topic != item.topic or existing.source != item.source or existing.observed_at != item.observed_at or (_prior is not None and dict(_prior.payload) != dict(item.payload)):
                    raise CrmIntelligenceRejected("conflicting replay")
                receipts.append(existing)
                continue
            receipt = DeliveryReceipt(
                tenant_id=tenant_id,
                event_id=item.event_id,
                topic=item.topic,
                source=item.source,
                observed_at=item.observed_at,
            )
            self._receipts[key] = receipt
            self._inboxes.setdefault(tenant_id, []).append(item)
            receipts.append(receipt)
        return receipts

    def inbox(self, tenant_id: str) -> list[CrmIntelligenceItem]:
        if type(tenant_id) is not str:
            return []
        return copy.deepcopy(list(self._inboxes.get(tenant_id.strip(), [])))

    def receipt_count(self, tenant_id: str) -> int:
        if type(tenant_id) is not str or len(tenant_id) > 512:
            raise CrmIntelligenceRejected("tenant_id invalid")
        try:
            tenant_id.encode("utf-8")
        except UnicodeEncodeError:
            raise CrmIntelligenceRejected("tenant_id invalid") from None
        tenant = tenant_id.strip()
        return sum(1 for (t, _event) in self._receipts if t == tenant)
