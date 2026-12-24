"""UTP-068: show an authorized agent actually adopts a shared memory.

Adoption means downstream use with a consumer receipt referencing the
exact retrieved item — a search hit alone is not adoption. Private
records and records not shared with the requesting agent are invisible
(decoys never surface); a removed/absent fact yields missing_evidence,
never an invented value.
"""
from __future__ import annotations

from typing import Any


class MemoryAdoptionStore:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}

    def put(self, memory_id: str, *, owner: str, scope: str, key: str,
            value: Any, allowed_agents: set[str] | None = None) -> None:
        self._records[memory_id] = {
            "memory_id": memory_id, "owner": owner, "scope": scope,
            "key": key, "value": value,
            "allowed_agents": set(allowed_agents or set())}

    def remove(self, memory_id: str) -> None:
        self._records.pop(memory_id, None)

    def adopt(self, *, agent_id: str, key: str) -> dict[str, Any]:
        for record in self._records.values():
            if record["key"] != key:
                continue
            permitted = (
                record["owner"] == agent_id
                or record["scope"] == "UNIVERSAL"
                or (record["scope"] == "SHARED"
                    and agent_id in record["allowed_agents"]))
            if not permitted:
                continue
            return {
                "status": "adopted",
                "value": record["value"],
                "receipt": {"memory_id": record["memory_id"],
                            "consumer": agent_id, "key": key,
                            "scope": record["scope"]},
            }
        return {"status": "missing_evidence", "value": None,
                "receipt": {"consumer": agent_id, "key": key,
                            "memory_id": None}}
