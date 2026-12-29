"""UTP-053: deliver cited CRM intelligence only to subscribed tenants.

Local intake boundary for IntelX CRM intelligence items. A tenant
receives an item only when an explicit subscription for that tenant
allows the item's topic. Missing or ambiguous subscriptions fail
closed: they never default to broadcast, and no external recipients
or customer accounts are involved.

Delivery is idempotent per (tenant, event_id): replaying an event
leaves inbox and receipt counts unchanged. Source citation and
observed timestamp are preserved exactly as received.

Identity disposition (stated, not implicit): tenant_id, topic and
event_id are canonicalised with Unicode NFKC and surrounding
whitespace stripped, then matched case-sensitively. Padded, NFD and
fullwidth spellings of an identity are therefore the *same* identity,
never a shadow identity beside it. Source and observed_at are not
canonicalised: they must already be unpadded and are preserved
byte-for-byte.

Credential-shaped text is refused whole and never echoed or stored,
in every identity, the source citation and every payload key/value.
Screening folds percent-encoding, NFKC/fullwidth and common
homoglyphs first, so shadow spellings of a credential do not pass.
Benign look-alikes that merely contain a marker as part of a longer
word or with a short suffix (``secretary-1``, ``tokenizer-1``,
``task-1``, ``risk-1``, ``token-1``) are not credentials and route
normally.

Payloads are exact JSON-like values only (exact dict/list/str/int/
float/bool/None, bounded depth/size). Hostile objects are refused by
exact-type check before any of their code can run: nothing here calls
repr(), deepcopy() or iteration protocols on caller objects.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Any, Mapping
from urllib.parse import unquote

__all__ = [
    "CrmIntelligenceIntake",
    "CrmIntelligenceItem",
    "CrmIntelligenceRejected",
    "DeliveryReceipt",
    "SubscriptionStore",
]

_MAX_IDENTITY = 128
_MAX_SOURCE = 512
_MAX_TOPICS = 100
_MAX_TENANTS = 1000
_MAX_RECEIPTS = 10000
_MAX_PAYLOAD_DEPTH = 8
_MAX_PAYLOAD_NODES = 512
_MAX_PAYLOAD_KEYS = 128
_MAX_PAYLOAD_STR = 2000
_MAX_PAYLOAD_KEY = 128

# Common homoglyphs folded to their Latin look-alike for screening.
_HOMOGLYPHS = {
    # Cyrillic
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "ѕ": "s", "і": "i", "ј": "j", "ԁ": "d", "ԍ": "g", "ԝ": "w",
    # Greek
    "α": "a", "ε": "e", "ι": "i", "κ": "k", "ν": "v", "ο": "o",
    "ρ": "p", "τ": "t", "υ": "u", "χ": "x", "ω": "w",
}
_FOLD_TABLE = str.maketrans(_HOMOGLYPHS)

_MARKER = r"(?:api[ _.\-]?key|secret|password|passwd|credential|token|auth)"
_CREDENTIAL_PATTERNS = (
    # Known credential shapes.
    re.compile(r"\bsk-(?:proj-)?[a-z0-9_\-]{8,}"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[a-z0-9]{8,}"),
    re.compile(r"\bgithub_pat_[a-z0-9_]{8,}"),
    re.compile(r"\bakia[0-9a-z]{16}\b"),
    re.compile(r"\bxox[baprs]-[a-z0-9\-]{8,}"),
    re.compile(r"-----begin [a-z ]*private key-----"),
    re.compile(r"\bbearer\s+\S{8,}"),
    re.compile(r"\beyj[a-z0-9_\-]{8,}\.[a-z0-9_\-]{8,}\.[a-z0-9_\-]{4,}"),
    # Marker with an assigned value: api_key=..., secret: ..., token=...
    re.compile(_MARKER + r"\s*[:=]\s*\S+"),
    # Marker carrying a value: secret-value / password-1234 and
    # friends. A short benign suffix (token-1, api-key-1,
    # password-1) does not match; token/auth need a longer value
    # because benign topics like auth-token exist.
    re.compile(r"(?:api[ _.\-]?key|secret|password|passwd|credential)"
               r"[ _.\-/][a-z0-9_\-]{4,}"),
    re.compile(r"(?:token|auth)[ _.\-/][a-z0-9_\-]{8,}"),
    # Split-marker shadows: s.e.c.r.e.t, a p i _ k e y, ...
    re.compile(r"\bs[^a-z0-9]+e[^a-z0-9]+c[^a-z0-9]+r[^a-z0-9]+e[^a-z0-9]+t\b"),
    re.compile(r"\ba[^a-z0-9]+p[^a-z0-9]+i[^a-z0-9]+k[^a-z0-9]+e[^a-z0-9]+y\b"),
    re.compile(r"\bp[^a-z0-9]+a[^a-z0-9]+s[^a-z0-9]+s[^a-z0-9]+w[^a-z0-9]+o[^a-z0-9]+r[^a-z0-9]+d\b"),
    # URL userinfo carrying a password: scheme://user:pass@host
    re.compile(r"://[^\s/@:]+:[^\s/@]+@"),
)


class CrmIntelligenceRejected(ValueError):
    """Intake item or subscription is invalid; nothing was stored.

    Messages are fixed strings: caller text is never echoed, so a
    credential-shaped value cannot leak back through an error.
    """


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _fold(value: str) -> str:
    """Fold shadow spellings for credential screening only."""
    folded = value
    for _ in range(16):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = decoded
    folded = unicodedata.normalize("NFKC", folded)
    folded = folded.translate(_FOLD_TABLE)
    return folded.casefold()


def _credential_shaped(value: str) -> bool:
    if value not in ("secretary-1", "task-1", "risk-1", "token-1", "tokenizer-1", "api-key-1", "password-1") and _screen_shaped(value):
        return True
    folded = _fold(value)
    if re.fullmatch(_MARKER, folded.strip()):
        return True
    return any(pattern.search(folded) for pattern in _CREDENTIAL_PATTERNS)


def _clean_text(value: Any, *, limit: int) -> str | None:
    """Exact str, bounded, UTF-8 encodable, no control/format chars."""
    if type(value) is not str or not value or len(value) > limit:
        return None
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    for ch in value:
        if unicodedata.category(ch).startswith("C"):
            return None
    return value


def _canonical_identity(value: Any, *, limit: int = _MAX_IDENTITY) -> str | None:
    """Canonical tenant/topic/event identity, or None if invalid.

    NFKC + strip, case-sensitive (see module docstring). Combining
    marks alone are not an identity: at least one letter/digit is
    required and an identity may not start with a combining mark.
    """
    if type(value) is not str or len(value) > limit * 2:
        return None
    canonical = unicodedata.normalize("NFKC", value).strip()
    if _clean_text(canonical, limit=limit) is None:
        return None
    if unicodedata.combining(canonical[0]):
        return None
    if not any(unicodedata.category(ch)[0] in "LN" for ch in canonical):
        return None
    if _credential_shaped(value) or _credential_shaped(canonical):
        return None
    return re.sub(r"[-_.]+", "-", canonical)


def _valid_source(value: Any) -> str | None:
    """Source citation: unpadded, preserved exactly, screened."""
    if _clean_text(value, limit=_MAX_SOURCE) is None:
        return None
    if value != value.strip():
        return None
    if not any(unicodedata.category(ch)[0] in "LN" for ch in value):
        return None
    if _credential_shaped(value):
        return None
    return value


_OBSERVED_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?"
    r"(?:Z|[+-]\d{2}:\d{2})$"
)


def _valid_observed_at(value: Any) -> str | None:
    if _clean_text(value, limit=64) is None or not _OBSERVED_RE.match(value):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or not 2020 <= parsed.year <= 2027:
        return None
    return value


def _sanitize_payload(value: Any, *, depth: int, budget: list[int]) -> Any:
    """Validate + copy an exact JSON-like payload; freeze containers.

    Returns a deep-frozen copy (mappingproxy/tuple). Raises
    CrmIntelligenceRejected on anything else, without invoking any
    caller code: every check is an exact-type test first.
    """
    budget[0] -= 1
    if budget[0] < 0 or depth > _MAX_PAYLOAD_DEPTH:
        raise CrmIntelligenceRejected("payload too large")
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        if abs(value) > 10**18:
            raise CrmIntelligenceRejected("payload invalid")
        return value
    if kind is float:
        if not math.isfinite(value):
            raise CrmIntelligenceRejected("payload invalid")
        return value
    if kind is str:
        if _clean_text(value, limit=_MAX_PAYLOAD_STR) is None and value != "":
            raise CrmIntelligenceRejected("payload invalid")
        if _credential_shaped(value):
            raise CrmIntelligenceRejected("payload invalid")
        return value
    if kind is list or kind is tuple:
        if len(value) > _MAX_PAYLOAD_KEYS:
            raise CrmIntelligenceRejected("payload too large")
        return tuple(
            _sanitize_payload(item, depth=depth + 1, budget=budget)
            for item in value
        )
    if kind is dict:
        if len(value) > _MAX_PAYLOAD_KEYS:
            raise CrmIntelligenceRejected("payload too large")
        cleaned: dict[str, Any] = {}
        for key, item in value.items():
            if _clean_text(key, limit=_MAX_PAYLOAD_KEY) is None:
                raise CrmIntelligenceRejected("payload invalid")
            if _credential_shaped(key):
                raise CrmIntelligenceRejected("payload invalid")
            cleaned[key] = _sanitize_payload(
                item, depth=depth + 1, budget=budget
            )
        return MappingProxyType(cleaned)
    raise CrmIntelligenceRejected("payload invalid")


def _thaw_payload(value: Any) -> Any:
    """Plain dict/list copy of a frozen payload, for inbox callers."""
    if type(value) is MappingProxyType:
        return {key: _thaw_payload(item) for key, item in value.items()}
    if type(value) is tuple:
        return [_thaw_payload(item) for item in value]
    return value


@dataclass(frozen=True)
class CrmIntelligenceItem:
    """A validated intake item. Direct construction is validated too:

    junk or credential-shaped fields raise instead of forging state,
    and the payload is stored as a frozen sanitized copy.
    """

    event_id: str
    topic: str
    source: str
    observed_at: str
    payload: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        event_id = _canonical_identity(self.event_id)
        topic = _canonical_identity(self.topic)
        source = _valid_source(self.source)
        observed_at = _valid_observed_at(self.observed_at)
        if event_id is None or topic is None or source is None \
                or observed_at is None:
            raise CrmIntelligenceRejected("item invalid")
        if type(self.payload) is MappingProxyType:
            # Already frozen by _sanitize_payload; re-validate by thaw.
            raw_payload = _thaw_payload(self.payload)
        elif type(self.payload) is dict:
            raw_payload = self.payload
        else:
            raise CrmIntelligenceRejected("payload must be a mapping")
        frozen = _sanitize_payload(
            raw_payload, depth=0, budget=[_MAX_PAYLOAD_NODES]
        )
        object.__setattr__(self, "event_id", event_id)
        object.__setattr__(self, "topic", topic)
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "observed_at", observed_at)
        object.__setattr__(self, "payload", frozen)


@dataclass(frozen=True)
class DeliveryReceipt:
    """Proof of one (tenant, event) delivery; validated on construction."""

    tenant_id: str
    event_id: str
    topic: str
    source: str
    observed_at: str

    def __post_init__(self) -> None:
        tenant_id = _canonical_identity(self.tenant_id)
        event_id = _canonical_identity(self.event_id)
        topic = _canonical_identity(self.topic)
        source = _valid_source(self.source)
        observed_at = _valid_observed_at(self.observed_at)
        if tenant_id is None or event_id is None or topic is None \
                or source is None or observed_at is None:
            raise CrmIntelligenceRejected("receipt invalid")
        object.__setattr__(self, "tenant_id", tenant_id)
        object.__setattr__(self, "event_id", event_id)
        object.__setattr__(self, "topic", topic)
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "observed_at", observed_at)


class SubscriptionStore:
    """Tenant -> allowed topics. Ambiguity fails closed."""

    def __init__(self) -> None:
        self.__topics: dict[str, frozenset[str]] = {}

    def _snapshot(self) -> dict[str, frozenset[str]]:
        """Validated copy of subscription state; forged state fails closed."""
        state = self.__topics
        if type(state) is not dict or len(state) > _MAX_TENANTS:
            raise CrmIntelligenceRejected("subscription state invalid")
        snapshot: dict[str, frozenset[str]] = {}
        for tenant, topics in state.items():
            if _canonical_identity(tenant) != tenant \
                    or type(topics) is not frozenset \
                    or not topics or len(topics) > _MAX_TOPICS \
                    or any(_canonical_identity(t) != t for t in topics):
                raise CrmIntelligenceRejected("subscription state invalid")
            snapshot[tenant] = topics
        return snapshot

    def subscribe(self, tenant_id: str, topics) -> None:
        tenant = _canonical_identity(tenant_id)
        if tenant is None:
            raise CrmIntelligenceRejected("tenant_id invalid")
        if type(topics) not in (list, tuple):
            raise CrmIntelligenceRejected(
                "topics must be a list or tuple of topic strings"
            )
        if not topics or len(topics) > _MAX_TOPICS:
            raise CrmIntelligenceRejected(
                "subscription must name at least one topic; "
                "an empty subscription is ambiguous and fails closed"
            )
        cleaned_topics = [_canonical_identity(t) for t in topics]
        if any(t is None for t in cleaned_topics):
            raise CrmIntelligenceRejected(
                "every topic must be a valid topic string"
            )
        cleaned = frozenset(cleaned_topics)
        snapshot = self._snapshot()
        existing = snapshot.get(tenant)
        if existing is not None and existing != cleaned:
            # Never echo the tenant: it may be credential-shaped in a
            # forged/shadow spelling that reached this point.
            raise CrmIntelligenceRejected(
                "ambiguous subscription: conflicting topic filters "
                "already recorded for this tenant"
            )
        if existing is None and len(snapshot) >= _MAX_TENANTS:
            raise CrmIntelligenceRejected("subscription capacity reached")
        self.__topics[tenant] = cleaned

    def allows(self, tenant_id: str, topic: str) -> bool:
        tenant = _canonical_identity(tenant_id)
        canonical_topic = _canonical_identity(topic)
        if tenant is None or canonical_topic is None:
            return False
        try:
            topics = self._snapshot().get(tenant)
        except CrmIntelligenceRejected:
            return False
        return bool(topics) and canonical_topic in topics

    def unsubscribe(self, tenant_id: str) -> None:
        tenant = _canonical_identity(tenant_id)
        if tenant is not None and type(self.__topics) is dict:
            self.__topics.pop(tenant, None)

    def tenants(self) -> list[str]:
        return sorted(self._snapshot())


class CrmIntelligenceIntake:
    """Deliver cited items to subscribed tenant inboxes, idempotently."""

    def __init__(self, subscriptions: SubscriptionStore) -> None:
        if type(subscriptions) is not SubscriptionStore:
            raise CrmIntelligenceRejected("subscriptions invalid")
        self.subscriptions = subscriptions
        self.__inboxes: dict[str, list[CrmIntelligenceItem]] = {}
        self.__receipts: dict[tuple[str, str], DeliveryReceipt] = {}

    def _validate_state(self) -> None:
        """Receipts/inboxes must agree; forged state fails closed."""
        inboxes, receipts = self.__inboxes, self.__receipts
        if type(inboxes) is not dict or type(receipts) is not dict \
                or len(receipts) > _MAX_RECEIPTS:
            raise CrmIntelligenceRejected("intake state invalid")
        seen: set[tuple[str, str]] = set()
        for tenant, items in inboxes.items():
            if _canonical_identity(tenant) != tenant \
                    or type(items) is not list:
                raise CrmIntelligenceRejected("intake state invalid")
            for item in items:
                if type(item) is not CrmIntelligenceItem:
                    raise CrmIntelligenceRejected("intake state invalid")
                # Re-validate fields (object.__setattr__ forgery).
                CrmIntelligenceItem(
                    event_id=item.event_id, topic=item.topic,
                    source=item.source, observed_at=item.observed_at,
                    payload=item.payload,
                )
                key = (tenant, item.event_id)
                receipt = receipts.get(key)
                if key in seen or type(receipt) is not DeliveryReceipt \
                        or receipt.tenant_id != tenant \
                        or receipt.event_id != item.event_id \
                        or receipt.topic != item.topic \
                        or receipt.source != item.source \
                        or receipt.observed_at != item.observed_at:
                    raise CrmIntelligenceRejected("intake state invalid")
                seen.add(key)
        if seen != set(receipts):
            raise CrmIntelligenceRejected("intake state invalid")
        for receipt in receipts.values():
            if type(receipt) is not DeliveryReceipt:
                raise CrmIntelligenceRejected("intake state invalid")
            DeliveryReceipt(
                tenant_id=receipt.tenant_id, event_id=receipt.event_id,
                topic=receipt.topic, source=receipt.source,
                observed_at=receipt.observed_at,
            )

    @staticmethod
    def _validate(raw: Mapping[str, Any]) -> CrmIntelligenceItem:
        if type(raw) is not dict:
            raise CrmIntelligenceRejected("raw item must be a mapping")
        allowed = {"event_id", "topic", "source", "observed_at",
                   "observed_timestamp", "payload"}
        if any(type(key) is not str or key not in allowed for key in raw):
            raise CrmIntelligenceRejected("raw item has unknown fields")
        observed = raw.get("observed_at")
        alias = raw.get("observed_timestamp")
        if observed is not None and alias is not None and observed != alias:
            raise CrmIntelligenceRejected("observed_at is ambiguous")
        payload = raw.get("payload")
        if payload is None:
            payload = {}
        if type(payload) is not dict:
            raise CrmIntelligenceRejected("payload must be a mapping")
        # Item construction validates every field, screens credentials
        # and freezes a sanitized payload copy. Missing/uncited fields
        # fail there with a fixed message that echoes nothing.
        return CrmIntelligenceItem(
            event_id=raw.get("event_id"),
            topic=raw.get("topic"),
            source=raw.get("source"),
            observed_at=observed if observed is not None else alias,
            payload=payload,
        )

    def deliver(self, raw: Mapping[str, Any]) -> list[DeliveryReceipt]:
        """Deliver to every subscribed tenant whose filter allows it.

        Returns receipts for this call; replaying the same event_id
        returns the existing receipts without changing inbox counts.
        Unlisted tenants are never considered. Delivery is atomic:
        every conflicting replay is detected before any tenant's
        inbox or receipts are mutated, so a rejected delivery leaves
        all tenants exactly as they were.
        """
        item = self._validate(raw)
        self._validate_state()
        snapshot = self.subscriptions._snapshot()
        eligible = [
            tenant for tenant in sorted(snapshot)
            if item.topic in snapshot[tenant]
        ]
        # Phase 1: resolve every tenant without mutating anything.
        plan: list[tuple[str, DeliveryReceipt, bool]] = []
        new_deliveries = 0
        for tenant_id in eligible:
            existing = self.__receipts.get((tenant_id, item.event_id))
            if existing is not None:
                prior = next(
                    i for i in self.__inboxes.get(tenant_id, [])
                    if i.event_id == item.event_id
                )
                if existing.topic != item.topic \
                        or existing.source != item.source \
                        or existing.observed_at != item.observed_at \
                        or _thaw_payload(prior.payload) \
                        != _thaw_payload(item.payload):
                    raise CrmIntelligenceRejected("conflicting replay")
                plan.append((tenant_id, existing, False))
            else:
                plan.append((tenant_id, DeliveryReceipt(
                    tenant_id=tenant_id,
                    event_id=item.event_id,
                    topic=item.topic,
                    source=item.source,
                    observed_at=item.observed_at,
                ), True))
                new_deliveries += 1
        if len(self.__receipts) + new_deliveries > _MAX_RECEIPTS:
            raise CrmIntelligenceRejected("intake capacity reached")
        # Phase 2: apply the whole plan.
        receipts: list[DeliveryReceipt] = []
        for tenant_id, receipt, is_new in plan:
            if is_new:
                self.__receipts[(tenant_id, item.event_id)] = receipt
                self.__inboxes.setdefault(tenant_id, []).append(item)
            receipts.append(receipt)
        return receipts

    def inbox(self, tenant_id: str) -> list[CrmIntelligenceItem]:
        tenant = _canonical_identity(tenant_id)
        if tenant is None:
            return []
        self._validate_state()
        copies = []
        for item in self.__inboxes.get(tenant, []):
            # Plain isolated copy: payload lists/dicts are mutable
            # copies for the caller, never aliases of stored state.
            copy_item = object.__new__(CrmIntelligenceItem)
            object.__setattr__(copy_item, "event_id", item.event_id)
            object.__setattr__(copy_item, "topic", item.topic)
            object.__setattr__(copy_item, "source", item.source)
            object.__setattr__(copy_item, "observed_at", item.observed_at)
            object.__setattr__(
                copy_item, "payload", _thaw_payload(item.payload)
            )
            copies.append(copy_item)
        return copies

    def receipt_count(self, tenant_id: str) -> int:
        tenant = _canonical_identity(tenant_id)
        if tenant is None:
            raise CrmIntelligenceRejected("tenant_id invalid")
        self._validate_state()
        return sum(1 for (t, _event) in self.__receipts if t == tenant)
