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
        self._audit: list[dict[str, Any]] = []

    @property
    def audit(self) -> list[dict[str, Any]]:
        return [dict(e, affected_ids=list(e["affected_ids"]))
                for e in self._audit]

    @staticmethod
    def _valid_text(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    def _check_new(self, record_id, title, scope) -> None:
        if not self._valid_text(record_id) or not self._valid_text(title) \
                or not self._valid_text(scope):
            raise ValueError("blank_field")
        if record_id in self._records:
            raise ValueError("duplicate_id")

    def add_root(self, record_id: str, *, title: str, version: int,
                 scope: str) -> None:
        self._check_new(record_id, title, scope)
        self._records[record_id] = {
            "id": record_id, "title": title, "version": version,
            "scope": scope, "source_id": None, "source_version": None,
            "grant_id": None, "revoked": False}

    def derive(self, record_id: str, *, title: str, version: int,
               scope: str, source_id: str, source_version: int,
               grant_id: str) -> None:
        self._check_new(record_id, title, scope)
        if not self._valid_text(grant_id) or not self._valid_text(source_id):
            raise ValueError("provenance_required")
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
        self._audit.append(entry)
        return dict(entry, affected_ids=list(entry["affected_ids"]))
