"""UTP-127: delete only the selected synthetic memory and its owned
descendants.

Scope is deliberately synthetic-only.  This module operates on an
in-memory synthetic store and refuses to delete any record that is not
marked synthetic; it does not validate any real data deletion.

Guarantees:
- the selected synthetic record and every descendant reachable through
  ``parent_id`` links from it are removed, so no selected content or
  orphan descendant remains;
- every other record (parent, siblings, unrelated context, records
  that merely reference the selected id) is left byte-for-byte
  unchanged;
- repeating the delete is idempotent: the second call deletes nothing
  and reports the same scope;
- the returned evidence identifies the scope: selected id, deleted
  ids, descendant ids, and that real-data deletion was not validated.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any, Mapping, MutableMapping


@dataclass(frozen=True)
class SyntheticDeleteEvidence:
    selected_id: str
    scope: str = "synthetic-only"
    deleted_ids: tuple[str, ...] = field(default_factory=tuple)
    descendant_ids: tuple[str, ...] = field(default_factory=tuple)
    already_absent: bool = False
    refused: bool = False
    refusal_reason: str | None = None
    real_data_deletion_validated: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "selected_id": self.selected_id,
            "scope": self.scope,
            "deleted_ids": list(self.deleted_ids),
            "descendant_ids": list(self.descendant_ids),
            "already_absent": self.already_absent,
            "refused": self.refused,
            "refusal_reason": self.refusal_reason,
            "real_data_deletion_validated": self.real_data_deletion_validated,
        }


def _descendants(
    store: Mapping[str, Mapping[str, Any]], selected_id: str
) -> list[str]:
    """All ids reachable from selected_id via parent_id links (cycle-safe)."""
    children: dict[str, list[str]] = {}
    for record_id, record in store.items():
        if not isinstance(record_id, str) or not record_id.strip() or not isinstance(record, Mapping):
            continue
        parent_id = record.get("parent_id")
        if isinstance(parent_id, str) and parent_id.strip():
            children.setdefault(parent_id.strip(), []).append(record_id.strip())
    found: list[str] = []
    seen = {selected_id}
    queue = list(children.get(selected_id, []))
    while queue:
        record_id = queue.pop(0)
        if record_id in seen:
            continue
        seen.add(record_id)
        found.append(record_id)
        queue.extend(children.get(record_id, []))
    return found


def delete_selected_synthetic(
    store: MutableMapping[str, Mapping[str, Any]],
    selected_id: str,
) -> SyntheticDeleteEvidence:
    """Delete the selected synthetic record and its owned descendants.

    Idempotent: deleting an absent id is a no-op reporting the same
    scope.  Refuses, deleting nothing, when the selected record is not
    marked synthetic.
    """
    if not isinstance(selected_id, str) or not selected_id.strip():
        raise ValueError("selected_id must be named")
    selected_id = selected_id.strip()
    if not isinstance(store, MutableMapping):
        return SyntheticDeleteEvidence(selected_id=selected_id, refused=True,
                                       refusal_reason="malformed store")

    # normalize padded keys
    for k in list(store.keys()):
        if isinstance(k, str) and k.strip() != k and k.strip() not in store:
            store[k.strip()] = store.pop(k)
    selected = store.get(selected_id)
    if selected is not None and not isinstance(selected, Mapping):
        return SyntheticDeleteEvidence(selected_id=selected_id, refused=True, refusal_reason="malformed record")
    if selected is None:
        return SyntheticDeleteEvidence(
            selected_id=selected_id, already_absent=True
        )
    if selected.get("synthetic") is not True:
        return SyntheticDeleteEvidence(
            selected_id=selected_id,
            refused=True,
            refusal_reason=(
                "selected record is not marked synthetic; synthetic-only "
                "scope refuses real data deletion"
            ),
        )

    descendant_ids = _descendants(store, selected_id)
    # A non-synthetic descendant blocks the whole delete: removing the
    # selected record would orphan it, and this scope may not delete it.
    non_synthetic = [
        rid for rid in descendant_ids if store[rid].get("synthetic") is not True
    ]
    if non_synthetic:
        return SyntheticDeleteEvidence(
            selected_id=selected_id,
            descendant_ids=tuple(sorted(descendant_ids)),
            refused=True,
            refusal_reason=(
                "owned descendant(s) not marked synthetic: "
                + ", ".join(sorted(non_synthetic))
            ),
        )

    deleted_ids = tuple(sorted([selected_id, *descendant_ids]))
    for record_id in deleted_ids:
        del store[record_id]
    return SyntheticDeleteEvidence(
        selected_id=selected_id,
        deleted_ids=deleted_ids,
        descendant_ids=tuple(sorted(descendant_ids)),
    )


class SyntheticMemoryStore:
    """Minimal in-memory synthetic store for scoped-delete evidence."""

    def __init__(self, records: Mapping[str, Mapping[str, Any]] | None = None):
        if records is not None and not isinstance(records, Mapping):
            raise ValueError("records must be a mapping")
        self._records = {}
        for rid, record in (records or {}).items():
            if not isinstance(rid, str) or not rid.strip() or not isinstance(record, Mapping):
                raise ValueError("record_id and mapping record required")
            self._records[rid.strip()] = copy.deepcopy(dict(record))

    def put(self, record_id: str, record: Mapping[str, Any]) -> None:
        if not isinstance(record_id, str) or not record_id.strip() or not isinstance(record, Mapping):
            raise ValueError("record_id and mapping record required")
        self._records[record_id.strip()] = copy.deepcopy(dict(record))

    def get(self, record_id: str) -> dict[str, Any] | None:
        if not isinstance(record_id, str) or not record_id.strip():
            return None
        record = self._records.get(record_id.strip())
        return copy.deepcopy(record) if record is not None else None

    def ids(self) -> list[str]:
        return sorted(self._records)

    def snapshot(self) -> dict[str, dict[str, Any]]:
        return copy.deepcopy(self._records)

    def delete_selected(self, selected_id: str) -> SyntheticDeleteEvidence:
        return delete_selected_synthetic(self._records, selected_id)
