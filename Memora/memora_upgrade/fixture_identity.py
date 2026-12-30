"""UTP-234: inconsistent fixture service identity, detected pre-dispatch.

Disposable dispatcher fixture with dummy identities only. A stored-
memory request is dispatched only when the presented fixture binding
exactly matches the approved binding (service name, fixture identity
label and binding version). A missing or mismatched binding is denied
before dispatch, the denial names which binding field is missing or
inconsistent without any secret value, and a denial never changes
memory. No real credential path is recovered, shown, probed or
changed, and no external service is contacted.
"""

from __future__ import annotations

import re, unicodedata, urllib.parse as _up
from typing import Any, Mapping, Optional

_FIELDS = ("service_name", "identity_label", "binding_version")

def _credential_shaped(v):
    if type(v) is not str: return False
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")): return True
    if skeleton in ("key","auth","pwd") and v.casefold() == skeleton: return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)


class FixtureMemoryDispatcher:
    """Stub admission ledger over a disposable in-memory store."""

    def __init__(self, approved_binding: Mapping[str, Any]) -> None:
        try:
            approved = dict(approved_binding.items())
        except Exception:
            raise ValueError("approved_binding invalid") from None
        self._approved = {}
        for f in _FIELDS:
            v = approved.get(f)
            if type(v) is not str or not v.strip() or v != v.lower() or len(v) > 512 or _credential_shaped(v) or any(unicodedata.category(ch).startswith("C") for ch in v):
                raise ValueError("approved_binding invalid")
            try:
                v.encode("utf-8")
            except UnicodeEncodeError:
                raise ValueError("approved_binding invalid") from None
            self._approved[f] = v
        self.memory: dict[str, Any] = {}
        self._seq = 0

    def reopen(self) -> "FixtureMemoryDispatcher":
        """Reopen on the same named fixture: same binding, same memory."""
        clone = FixtureMemoryDispatcher(self._approved)
        clone.memory = self.memory
        clone._seq = self._seq
        return clone

    def dispatch(
        self,
        *,
        presented_binding: Optional[Mapping[str, Any]],
        memory_key: str,
        memory_value: Any,
    ) -> dict[str, Any]:
        if type(memory_key) is not str or not memory_key.strip() or len(memory_key) > 512 or _credential_shaped(memory_key) or any(unicodedata.category(ch).startswith("C") for ch in memory_key):
            return {"dispatched": False, "receipt": None,
                    "reason": "invalid_memory_key", "memory_changed": False}
        pass  # memory_key exact, no strip-normalization
        try:
            presented = dict(presented_binding.items()) if isinstance(presented_binding, Mapping) else {}
        except Exception:
            presented = {}
        for field in _FIELDS:
            if not presented.get(field):
                return {"dispatched": False, "receipt": None,
                        "reason": f"missing_binding:{field}",
                        "memory_changed": False}
            pv=presented[field].strip() if isinstance(presented[field],str) else presented[field]
            av=self._approved[field].strip() if isinstance(self._approved[field],str) else self._approved[field]
            if pv != av:
                return {"dispatched": False, "receipt": None,
                        "reason": f"mismatched_binding:{field}",
                        "memory_changed": False}
        self._seq += 1
        self.memory[memory_key] = memory_value
        receipt = {
            "receipt_id": f"fixture-receipt-{self._seq:04d}",
            "service_name": self._approved["service_name"],
            "identity_label": self._approved["identity_label"],
            "binding_version": self._approved["binding_version"],
            "memory_key": memory_key,
        }
        return {"dispatched": True, "receipt": receipt,
                "reason": "accepted_binding", "memory_changed": True}
