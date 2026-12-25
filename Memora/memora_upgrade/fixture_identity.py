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

from typing import Any, Mapping, Optional

_FIELDS = ("service_name", "identity_label", "binding_version")


class FixtureMemoryDispatcher:
    """Stub admission ledger over a disposable in-memory store."""

    def __init__(self, approved_binding: Mapping[str, Any]) -> None:
        self._approved = {f: approved_binding.get(f) for f in _FIELDS}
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
        presented = presented_binding if isinstance(presented_binding,Mapping) else {}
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
