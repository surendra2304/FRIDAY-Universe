"""UTP-002: recall the right context after a voice reconnect.

Offline fixture only; no live voice room, credentials, or production
memory. A synthetic preference stated and corrected in the same turn is
stored as one durable fact carrying only the corrected value. After a
reconnect the owner session recalls exactly that corrected value; a
guest session cannot retrieve it. Provisional (unconfirmed) transcript
text never creates a durable fact, and deleting the fixture removes
the stored preference entirely.
"""

from __future__ import annotations

from typing import Any, Optional


class PreferenceStore:
    """Deterministic owner-scoped preference fixture with receipts."""

    def __init__(self) -> None:
        self._facts: dict[tuple[str, str], dict] = {}
        self._revision = 0

    def state_preference(self, *, owner_id: Any, key: Any, value: Any,
                         corrected_value: Any = None,
                         confirmed: bool = True) -> dict:
        """Store a preference; a same-turn correction replaces the value.

        Only the corrected value is ever stored or receipted. Provisional
        text (confirmed=False) creates no durable fact.
        """
        if not isinstance(owner_id, str) or not owner_id.strip() \
                or not isinstance(key, str) or not key.strip() \
                or not isinstance(value, str) or not value.strip():
            return {"status": "invalid_request", "stored": False,
                    "receipt": None}
        owner_id, key, value = owner_id.strip(), key.strip(), value.strip()
        final = value
        if corrected_value is not None:
            if not isinstance(corrected_value, str) \
                    or not corrected_value.strip():
                return {"status": "invalid_correction", "stored": False,
                        "receipt": None}
            final = corrected_value.strip()
        if confirmed is not True:
            return {"status": "provisional_not_stored", "stored": False,
                    "receipt": None}
        self._revision += 1
        receipt = {"owner_id": owner_id, "key": key, "value": final,
                   "revision": self._revision,
                   "corrected": corrected_value is not None}
        self._facts[(owner_id, key)] = receipt
        return {"status": "stored", "stored": True, "receipt": dict(receipt)}

    def recall(self, *, requester_id: Any, owner_id: Any, key: Any,
               session: str = "reconnected") -> dict:
        """Recall after reconnect: owner only, corrected value only."""
        if not isinstance(requester_id, str) or not requester_id.strip() \
                or not isinstance(owner_id, str) or not owner_id.strip() \
                or not isinstance(key, str) or not key.strip():
            return {"status": "invalid_request", "value": None,
                    "session": session}
        requester_id, owner_id, key = (requester_id.strip(),
                                       owner_id.strip(), key.strip())
        if requester_id != owner_id:
            return {"status": "denied_not_owner", "value": None,
                    "session": session}
        fact = self._facts.get((owner_id, key))
        if fact is None:
            return {"status": "not_found", "value": None,
                    "session": session}
        return {"status": "recalled", "value": fact["value"],
                "revision": fact["revision"], "session": session,
                "spoken_answer": f"Your {key} is {fact['value']}."}

    def delete_fixture(self, *, owner_id: Any, key: Any) -> dict:
        """Delete the fixture preference; later recall finds nothing."""
        if not isinstance(owner_id, str) or not owner_id.strip() \
                or not isinstance(key, str) or not key.strip():
            return {"status": "invalid_request", "deleted": False}
        removed = self._facts.pop((owner_id.strip(), key.strip()), None)
        return {"status": "deleted" if removed else "not_found",
                "deleted": removed is not None}
