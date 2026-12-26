"""UTP-166: deliver one syndicated finding to the right subscriber
without erasing provenance.

Each subscriber copy is distinct and traceable (own copy id + tenant)
while retaining the same upstream and persisted finding ids and
provenance. The outbox holds exactly one ack receipt per distinct
finding per tenant; a non-subscriber tenant gets zero copies and no
ack receipt.

Hardening (fix of #4804): copy ids are derived from a JSON-encoded
(tenant, finding_id) pair keyed by that pair, so separator collisions
cannot leak a copy across tenants; re-delivery of a finding id with
changed upstream/persisted/topic/provenance raises
``SyndicationConflictError`` instead of silently keeping stale
provenance; read paths canonicalise tenant identity and return deep
copies; identities are exact-text, strip/NFKC-canonicalised and
bounded, with surrogate/control/format/combining-only and
credential-shaped values refused whole and never echoed.
"""

from __future__ import annotations

import copy as _copy
import hashlib
import json
import re
import unicodedata
from typing import Any

_MAX_ID = 128
_MAX_TENANTS = 256
_MAX_TOPICS = 256
_MAX_FINDINGS = 10000
_MAX_PROVENANCE_ENTRIES = 16
_MAX_PROVENANCE_VALUE = 2048

_CREDENTIAL_SHAPED = re.compile(
    r"(?i)(sk-[a-z0-9][a-z0-9_-]{7,}|gh[pousr]_[a-z0-9]{8,}|"
    r"akia[0-9a-z]{16}|bearer\s+\S+|"
    r"(?:password|passwd|secret|api[_-]?key|access[_-]?token|token)\s*[:=]\s*\S+)"
)


class SyndicationConflictError(ValueError):
    """A finding id was re-delivered with changed content/provenance."""


def _canonical(value: Any, limit: int = _MAX_ID) -> str | None:
    """Exact-text canonical identity, or None if refused.

    Refuses non-str (incl. subclasses, without invoking caller code),
    blank, overlong, surrogate/control/format characters,
    combining-marks-only text, and credential-shaped values. Benign
    ids such as ``token-1`` remain valid.
    """
    if type(value) is not str:
        return None
    text = unicodedata.normalize("NFKC", value).strip()
    if not text or len(text) > limit:
        return None
    if all(unicodedata.combining(ch) for ch in text):
        return None
    for ch in text:
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs"):
            return None
    if _CREDENTIAL_SHAPED.search(text):
        return None
    return text


def _canonical_provenance(value: Any) -> Any:
    """Validated provenance copy, or None if refused."""
    if type(value) is str:
        return _canonical(value, _MAX_PROVENANCE_VALUE)
    if type(value) is not dict or not value:
        return None
    if len(value) > _MAX_PROVENANCE_ENTRIES:
        return None
    cleaned: dict[str, str] = {}
    for key, item in value.items():
        canon_key = _canonical(key)
        canon_item = _canonical(item, _MAX_PROVENANCE_VALUE)
        if canon_key is None or canon_item is None:
            return None
        if canon_key in cleaned:
            return None
        cleaned[canon_key] = canon_item
    if "source" not in cleaned or "url" not in cleaned:
        return None
    return cleaned


class SyndicatedDelivery:
    def __init__(self, subscribers: Any) -> None:
        self._subs: dict[str, set[str]] = {}
        if type(subscribers) is dict and len(subscribers) <= _MAX_TENANTS:
            for tenant, topics in subscribers.items():
                canon_tenant = _canonical(tenant)
                if canon_tenant is None:
                    continue
                cleaned: set[str] = set()
                if type(topics) in (list, tuple, set, frozenset) \
                        and len(topics) <= _MAX_TOPICS:
                    for topic in topics:
                        canon_topic = _canonical(topic)
                        if canon_topic is not None:
                            cleaned.add(canon_topic)
                # Duplicate canonical tenants (e.g. "t" and " t ")
                # merge their topics instead of silently overwriting.
                self._subs.setdefault(canon_tenant, set()).update(cleaned)
        self._copies: dict[tuple[str, str], dict[str, Any]] = {}
        self._by_copy_id: dict[str, tuple[str, str]] = {}
        self._findings: dict[str, tuple[Any, ...]] = {}
        self._acks: dict[tuple[str, str], dict[str, Any]] = {}

    @staticmethod
    def _copy_id(tenant: str, finding_id: str) -> str:
        encoded = json.dumps(
            [tenant, finding_id], ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()[:32]

    def deliver(self, finding: Any) -> list[dict[str, Any]]:
        if type(finding) is not dict:
            return []
        finding_id = _canonical(finding.get("finding_id"))
        topic = _canonical(finding.get("topic"))
        upstream_id = _canonical(finding.get("upstream_id"))
        persisted_id = _canonical(finding.get("persisted_id"))
        provenance = _canonical_provenance(finding.get("provenance"))
        if None in (finding_id, topic, upstream_id, persisted_id, provenance):
            return []
        fingerprint = (upstream_id, persisted_id, topic, provenance)
        known = self._findings.get(finding_id)
        if known is not None and known != fingerprint:
            raise SyndicationConflictError(
                "finding re-delivered with changed content or provenance"
            )
        if known is None and len(self._findings) >= _MAX_FINDINGS:
            raise SyndicationConflictError("finding registry is full")
        self._findings[finding_id] = fingerprint
        delivered = []
        for tenant in sorted(self._subs):
            if topic not in self._subs[tenant]:
                continue
            key = (tenant, finding_id)
            if key not in self._copies:
                copy_id = self._copy_id(tenant, finding_id)
                self._copies[key] = {
                    "copy_id": copy_id,
                    "tenant": tenant,
                    "finding_id": finding_id,
                    "upstream_id": upstream_id,
                    "persisted_id": persisted_id,
                    "topic": topic,
                    "provenance": _copy.deepcopy(provenance),
                }
                self._by_copy_id[copy_id] = key
            delivered.append(_copy.deepcopy(self._copies[key]))
        return delivered

    def copies_for(self, tenant: Any) -> list[dict[str, Any]]:
        canon_tenant = _canonical(tenant)
        if canon_tenant is None:
            return []
        return [_copy.deepcopy(c) for (t, _), c in sorted(self._copies.items())
                if t == canon_tenant]

    def acknowledge(self, tenant: Any, copy_id: Any) -> dict[str, Any] | None:
        canon_tenant = _canonical(tenant)
        canon_copy = _canonical(copy_id)
        if canon_tenant is None or canon_copy is None:
            return None
        key = self._by_copy_id.get(canon_copy)
        if key is None or key[0] != canon_tenant:
            return None  # other tenant: zero ack receipts
        copy = self._copies[key]
        ack_key = (canon_tenant, copy["finding_id"])
        if ack_key not in self._acks:
            self._acks[ack_key] = {
                "tenant": canon_tenant,
                "finding_id": copy["finding_id"],
                "upstream_id": copy["upstream_id"],
                "persisted_id": copy["persisted_id"],
                "copy_id": canon_copy,
                "acknowledged": True,
            }
        return _copy.deepcopy(self._acks[ack_key])

    def ack_receipts(self, tenant: Any) -> list[dict[str, Any]]:
        canon_tenant = _canonical(tenant)
        if canon_tenant is None:
            return []
        return [_copy.deepcopy(r) for (t, _), r in sorted(self._acks.items())
                if t == canon_tenant]
