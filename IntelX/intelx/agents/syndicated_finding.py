"""UTP-166: deliver one syndicated finding to the right subscriber
without erasing provenance.

Each subscriber copy is distinct and traceable (own copy id + tenant)
while retaining the same upstream and persisted finding ids and
provenance. The outbox holds exactly one ack receipt per distinct
finding per tenant; a non-subscriber tenant gets zero copies and no
ack receipt.
"""

from __future__ import annotations

import copy as _copy
import hashlib
from typing import Any, Iterable, Mapping


def _valid_provenance(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, Mapping):
        return all(isinstance(value.get(k), str) and value[k].strip()
                   for k in ("source", "url"))
    return False


class SyndicatedDelivery:
    def __init__(self, subscribers: Mapping[str, Iterable[str]]) -> None:
        self._subs = {}
        if isinstance(subscribers, Mapping):
            for tenant, topics in subscribers.items():
                if not isinstance(tenant, str) or not tenant.strip():
                    continue
                if topics is None or isinstance(topics, (str, bytes)):
                    cleaned_topics = set()
                else:
                    try:
                        cleaned_topics = {t.strip() for t in topics if isinstance(t, str) and t.strip()}
                    except TypeError:
                        cleaned_topics = set()
                self._subs[tenant.strip()] = cleaned_topics
        self._copies: dict[str, dict[str, Any]] = {}
        self._acks: dict[tuple[str, str], dict[str, Any]] = {}

    def deliver(self, finding: Mapping[str, Any]) -> list[dict[str, Any]]:
        if not isinstance(finding, Mapping) or not isinstance(finding.get("finding_id"),str) or not finding["finding_id"].strip() or not isinstance(finding.get("topic"),str) or not finding["topic"].strip() or not _valid_provenance(finding.get("provenance")) or not isinstance(finding.get("upstream_id"),str) or not finding["upstream_id"].strip() or not isinstance(finding.get("persisted_id"),str) or not finding["persisted_id"].strip():
            return []
        topic = finding["topic"].strip()
        delivered = []
        for tenant in sorted(self._subs):
            if topic not in self._subs[tenant]:
                continue
            copy_id = hashlib.sha256(
                f"{tenant}:{finding['finding_id'].strip()}".encode()
            ).hexdigest()[:16]
            copy = {
                "copy_id": copy_id,
                "tenant": tenant,
                "finding_id": finding["finding_id"].strip(),
                "upstream_id": finding["upstream_id"].strip(),
                "persisted_id": finding["persisted_id"].strip(),
                "topic": topic,
                "provenance": _copy.deepcopy(finding["provenance"].strip() if isinstance(finding["provenance"], str) else finding["provenance"]),
            }
            self._copies.setdefault(copy_id, copy)
            delivered.append(_copy.deepcopy(self._copies[copy_id]))
        return delivered

    def copies_for(self, tenant: str) -> list[dict[str, Any]]:
        return [dict(c) for c in self._copies.values()
                if c["tenant"] == tenant]

    def acknowledge(self, tenant: str, copy_id: str) -> dict[str, Any] | None:
        copy = self._copies.get(copy_id)
        if copy is None or copy["tenant"] != tenant:
            return None  # other tenant: zero ack receipts
        key = (tenant, copy["finding_id"])
        if key not in self._acks:
            self._acks[key] = {
                "tenant": tenant,
                "finding_id": copy["finding_id"],
                "upstream_id": copy["upstream_id"],
                "persisted_id": copy["persisted_id"],
                "copy_id": copy_id,
                "acknowledged": True,
            }
        return dict(self._acks[key])

    def ack_receipts(self, tenant: str) -> list[dict[str, Any]]:
        return [dict(r) for (t, _), r in sorted(self._acks.items())
                if t == tenant]

