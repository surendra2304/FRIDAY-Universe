"""UTP-195: provenance required; revoke only the derived chain.

Every derived revision points to the exact allowed source version
with its grant ID; a derived record without source is rejected. Each
reader sees only its authorized scope. Revoking a branch removes its
descendants from retrieval without touching unrelated (even
same-title) records, leaving an audit entry with affected IDs.
"""

from __future__ import annotations

from typing import Any


class ProvenanceStore:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}
        self.audit: list[dict[str, Any]] = []

    def add_root(self, record_id: str, *, title: str, version: int,
                 scope: str) -> None:
        self._records[record_id] = {
            "id": record_id, "title": title, "version": version,
            "scope": scope, "source_id": None, "source_version": None,
            "grant_id": None, "revoked": False}

    def derive(self, record_id: str, *, title: str, version: int,
               scope: str, source_id: str, source_version: int,
               grant_id: str) -> None:
        source = self._records.get(source_id)
        if source is None or source["version"] != source_version \
                or not grant_id or source["revoked"]:
            raise ValueError("provenance_required")
        self._records[record_id] = {
            "id": record_id, "title": title, "version": version,
            "scope": scope, "source_id": source_id,
            "source_version": source_version, "grant_id": grant_id,
            "revoked": False}

    def retrieve(self, record_id: str, *, reader_scope: str) -> dict | None:
        record = self._records.get(record_id)
        if record is None or record["revoked"] \
                or record["scope"] != reader_scope:
            return None
        return dict(record)

    def revoke_branch(self, root_id: str) -> dict[str, Any]:
        affected = []
        frontier = [root_id]
        while frontier:
            current = frontier.pop()
            for record in self._records.values():
                if record["source_id"] == current and not record["revoked"]:
                    record["revoked"] = True
                    affected.append(record["id"])
                    frontier.append(record["id"])
        entry = {"action": "revoke_branch", "root_id": root_id,
                 "affected_ids": sorted(affected)}
        self.audit.append(entry)
        return entry
