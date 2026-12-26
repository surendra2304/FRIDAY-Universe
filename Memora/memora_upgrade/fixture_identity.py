"""UTP-234: inconsistent fixture service identity, detected pre-dispatch.

Disposable dispatcher fixture with dummy identities only. A stored-
memory request is dispatched only when the presented fixture binding
exactly matches the approved binding (service name, fixture identity
label and binding version). A missing or mismatched binding is denied
before dispatch, the denial names which binding field is missing or
inconsistent without any secret value, and a denial never changes
memory. No real credential path is recovered, shown, probed or
changed, and no external service is contacted.

Identity disposition (stated, enforced):
- Bindings are exact ``dict`` objects with exactly the three binding
  fields; extra presented or approved fields are refused whole and
  the extra field name is never echoed.
- Approved binding values are exact ``str``, lowercase, unpadded,
  NFC/NFKC-canonical, bounded, free of control/format characters and
  free of credential-shaped content -- including split markers such
  as "sec ret" and fullwidth/homoglyph marker shadows. A refused
  approved binding raises a fixed ``ValueError`` with no caller text.
- Presented binding values are exact ``str`` only (subclasses are
  never invoked, so a hostile ``strip()`` cannot raise or echo);
  surrounding whitespace is stripped once before comparison, so a
  padded presented value matches the unpadded approved value.
- ``memory_key`` is an exact, unpadded, NFC/NFKC-canonical,
  bounded, credential-free ``str``; padded, fullwidth, NFD, control
  or credential-shaped keys are refused typed and never echoed, so
  no shadow key can silently collide with or overwrite another key.
  Re-dispatching the same canonical key overwrites its value.
- ``memory_value`` is stored as a bounded exact-type safe copy
  (None/bool/bounded int/finite float/credential-free str/list/
  tuple/dict with credential-free str keys); caller mutation after
  dispatch cannot rewrite stored memory, and credential-shaped,
  hostile-subclass, oversized or over-deep values are refused typed
  with no memory change. The store holds at most 1000 keys.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Optional

_FIELDS = ("service_name", "identity_label", "binding_version")
_MAX_IDENTITY = 256
_MAX_KEY = 128
_MAX_VALUE_STR = 4096
_MAX_VALUE_NODES = 1000
_MAX_VALUE_DEPTH = 8
_MAX_KEYS = 1000
_MAX_INT = 10 ** 18

# Cyrillic/Greek lookalikes folded before credential screening so a
# homoglyph marker shadow cannot evade the screen.
_HOMOGLYPHS = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d",
    "α": "a", "β": "b", "ε": "e", "ι": "i", "κ": "k", "ο": "o",
    "ρ": "p", "τ": "t", "υ": "u", "χ": "x",
}
_CREDENTIAL_WORDS = (
    "secret", "token", "password", "passwd", "apikey", "privatekey",
    "bearer", "credential", "authkey", "accesstoken",
)
_CREDENTIAL_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]"),
    re.compile(r"github_pat_"),
    re.compile(r"AKIA[0-9A-Z]"),
    re.compile(r"xox[baprs]-"),
    re.compile(r"-----BEGIN"),
    re.compile(r"://[^/\s:@]+:[^/\s:@]+@"),
    re.compile(r"eyJ[A-Za-z0-9_-]{8,}"),
    re.compile(r"(?i)(?:sk|ghp|github[\s_./:+%-]*pat|akia|xox[baprs])"
               r"[\s_./:+%-]*[A-Za-z0-9]{4,}"),
)


def _folded(text: str) -> str:
    folded = unicodedata.normalize("NFKC", text).casefold()
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


def _credential_shaped(text: str) -> bool:
    folded = _folded(text)
    if any(p.search(text) or p.search(folded) for p in _CREDENTIAL_PATTERNS):
        return True
    # Compact alphanumeric form catches split markers ("sec ret",
    # "s-e-c-r-e-t", "api key") that a plain substring screen misses.
    compact = "".join(ch for ch in folded if ch.isalnum())
    if any(word in compact for word in _CREDENTIAL_WORDS):
        return True
    if any(marker in compact for marker in ("sklive", "sktest", "skproj", "ghp", "githubpat", "eyj")):
        return True
    return bool(text) and not any(ch.isalnum() for ch in text)


def _canonical_identity(value: Any, *, max_len: int, lowercase: bool) -> bool:
    if type(value) is not str or not value or len(value) > max_len:
        return False
    if value.strip() != value:
        return False
    if not any(c.isalnum() for c in value):
        return False
    if lowercase and value != value.lower():
        return False
    if unicodedata.normalize("NFC", value) != value:
        return False
    if unicodedata.normalize("NFKC", value) != value:
        return False
    if any(unicodedata.category(ch).startswith("C") for ch in value):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return not _credential_shaped(value)


def _safe_copy(value: Any, depth: int, budget: list) -> Any:
    """Bounded exact-type copy; raises ValueError on anything unsafe."""
    budget[0] -= 1
    if budget[0] < 0 or depth > _MAX_VALUE_DEPTH:
        raise ValueError("invalid_memory_value")
    if value is None or type(value) is bool:
        return value
    if type(value) is int:
        if abs(value) > _MAX_INT:
            raise ValueError("invalid_memory_value")
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError("invalid_memory_value")
        return value
    if type(value) is str:
        if len(value) > _MAX_VALUE_STR or _credential_shaped(value):
            raise ValueError("invalid_memory_value")
        if any(unicodedata.category(ch).startswith("C") and ch not in "\n\t"
               for ch in value):
            raise ValueError("invalid_memory_value")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("invalid_memory_value") from None
        return value
    if type(value) is list:
        return [_safe_copy(item, depth + 1, budget) for item in value]
    if type(value) is tuple:
        return tuple(_safe_copy(item, depth + 1, budget) for item in value)
    if type(value) is dict:
        copied = {}
        for key, item in value.items():
            if type(key) is not str or len(key) > _MAX_KEY \
                    or _credential_shaped(key):
                raise ValueError("invalid_memory_value")
            copied[key] = _safe_copy(item, depth + 1, budget)
        return copied
    raise ValueError("invalid_memory_value")


class FixtureMemoryDispatcher:
    """Stub admission ledger over a disposable in-memory store."""

    def __init__(self, approved_binding: Any) -> None:
        if type(approved_binding) is not dict \
                or len(approved_binding) != len(_FIELDS) \
                or any(type(k) is not str or k not in _FIELDS
                       for k in approved_binding):
            raise ValueError("approved_binding invalid")
        self._approved = {}
        for field in _FIELDS:
            value = approved_binding[field]
            if not _canonical_identity(
                    value, max_len=_MAX_IDENTITY, lowercase=True):
                raise ValueError("approved_binding invalid")
            self._approved[field] = value
        self.memory: dict[str, Any] = {}
        self._seq = 0

    def reopen(self) -> "FixtureMemoryDispatcher":
        """Reopen on the same named fixture: same binding, same memory."""
        clone = FixtureMemoryDispatcher(self._approved)
        clone.memory = self.memory
        clone._seq = self._seq
        return clone

    @staticmethod
    def _denied(reason: str) -> dict[str, Any]:
        return {"dispatched": False, "receipt": None,
                "reason": reason, "memory_changed": False}

    def dispatch(
        self,
        *,
        presented_binding: Optional[Any],
        memory_key: str,
        memory_value: Any,
    ) -> dict[str, Any]:
        if not _canonical_identity(
                memory_key, max_len=_MAX_KEY, lowercase=False):
            return self._denied("invalid_memory_key")
        if presented_binding is None:
            return self._denied(f"missing_binding:{_FIELDS[0]}")
        if type(presented_binding) is not dict:
            return self._denied("invalid_presented_binding")
        if any(type(k) is not str or k not in _FIELDS
               for k in presented_binding):
            return self._denied("unexpected_binding_fields")
        for field in _FIELDS:
            presented_value = presented_binding.get(field)
            if presented_value is None:
                return self._denied(f"missing_binding:{field}")
            # Exact str only: a subclass is never invoked, so hostile
            # strip()/__eq__ cannot raise raw or echo caller text.
            if type(presented_value) is str and presented_value == "":
                return self._denied(f"missing_binding:{field}")
            if type(presented_value) is not str \
                    or len(presented_value) > _MAX_IDENTITY + 64 \
                    or presented_value.strip() != self._approved[field]:
                return self._denied(f"mismatched_binding:{field}")
        try:
            stored_value = _safe_copy(
                memory_value, 0, [_MAX_VALUE_NODES])
        except (ValueError, RecursionError):
            return self._denied("invalid_memory_value")
        if memory_key not in self.memory and len(self.memory) >= _MAX_KEYS:
            return self._denied("memory_capacity_exceeded")
        self._seq += 1
        self.memory[memory_key] = stored_value
        receipt = {
            "receipt_id": f"fixture-receipt-{self._seq:04d}",
            "service_name": self._approved["service_name"],
            "identity_label": self._approved["identity_label"],
            "binding_version": self._approved["binding_version"],
            "memory_key": memory_key,
        }
        return {"dispatched": True, "receipt": receipt,
                "reason": "accepted_binding", "memory_changed": True}
