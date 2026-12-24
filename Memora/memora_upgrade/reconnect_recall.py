"""UTP-002: recall the right context after a voice reconnect.

Offline synthetic fixture only. A preference stated and corrected in
the same turn is durable only in its corrected form, only for the
owner: after reconnect the owner hears only the corrected value and
a guest cannot retrieve it. Provisional text from a turn that
disconnects before completion never creates a durable fact.
Transcript, memory receipt and spoken answer are built from one
record so they always agree. Fixture deletion removes the fact.
Whitespace-only identifiers/values and non-finite or huge-integer
turn stamps are rejected typed.
"""

from __future__ import annotations

import math
from typing import Any


def _clean(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _valid_stamp(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value)) and value >= 0
    except OverflowError:
        return False


class ReconnectRecall:
    """Owner-scoped synthetic preference with correction semantics."""

    def __init__(self) -> None:
        self._facts: dict[tuple[str, str], dict] = {}
        self._provisional: dict[tuple[str, str], dict] = {}

    def state_preference(self, *, owner_id: Any, key: Any, value: Any,
                         corrected_value: Any = None, turn_stamp: Any,
                         completed: bool = True) -> dict:
        owner, key, value = _clean(owner_id), _clean(key), _clean(value)
        corrected = _clean(corrected_value)
        if not (owner and key and value) or not _valid_stamp(turn_stamp) \
                or (corrected_value is not None and not corrected):
            return {"status": "invalid_request", "complete": False}
        final = corrected or value
        record = {"owner_id": owner, "key": key, "value": final,
                  "turn_stamp": turn_stamp}
        if not completed:
            # Disconnect before completion: provisional only.
            self._provisional[(owner, key)] = record
            return {"status": "provisional", "complete": False,
                    "receipt": None}
        self._provisional.pop((owner, key), None)
        self._facts[(owner, key)] = record
        return {"status": "stored", "complete": True,
                "receipt": {"owner_id": owner, "key": key,
                            "value": final}}

    def recall(self, *, requester_id: Any, owner_id: Any,
               key: Any) -> dict:
        requester, owner, key = _clean(requester_id), _clean(owner_id), \
            _clean(key)
        if not (requester and owner and key):
            return {"status": "invalid_request", "complete": False,
                    "spoken_answer": None, "transcript": None,
                    "receipt": None}
        if requester != owner:
            return {"status": "not_available", "complete": False,
                    "spoken_answer": None, "transcript": None,
                    "receipt": None}
        record = self._facts.get((owner, key))
        if record is None:
            return {"status": "not_found", "complete": False,
                    "spoken_answer": None, "transcript": None,
                    "receipt": None}
        answer = record["value"]
        return {"status": "recalled", "complete": True,
                "spoken_answer": answer, "transcript": answer,
                "receipt": {"owner_id": owner, "key": key,
                            "value": answer}}

    def delete_fixture(self, *, owner_id: Any, key: Any) -> dict:
        owner, key = _clean(owner_id), _clean(key)
        if not (owner and key):
            return {"status": "invalid_request", "complete": False}
        existed = self._facts.pop((owner, key), None) is not None
        self._provisional.pop((owner, key), None)
        return {"status": "deleted" if existed else "not_found",
                "complete": existed}
