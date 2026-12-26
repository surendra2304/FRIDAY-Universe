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
import unicodedata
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


def _clean_id(value):
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


def _descendants(
    store: Mapping[str, Mapping[str, Any]], selected_id: str
) -> list[str]:
    """All ids reachable from selected_id via parent_id links (cycle-safe)."""
    children: dict[str, list[str]] = {}
    for record_id, record in store.items():
        if _clean_id(record_id) != record_id or not isinstance(record, Mapping):
            continue
        parent_id = _clean_id(record.get("parent_id"))
        if parent_id is not None:
            children.setdefault(parent_id, []).append(record_id)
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
    cleaned = _clean_id(selected_id)
    if cleaned is None:
        raise ValueError("selected_id must be named")
    selected_id = cleaned
    if not isinstance(store, MutableMapping):
        return SyntheticDeleteEvidence(selected_id=selected_id, refused=True,
                                       refusal_reason="malformed store")
    # Never rename keys. Any non-canonical/colliding key, malformed or
    # hostile record refuses the whole delete, leaving store untouched,
    # so no padded/malformed descendant can be orphaned.
    try:
        items = list(store.items())
    except (KeyboardInterrupt, SystemExit, GeneratorExit):
        raise
    except BaseException:
        return SyntheticDeleteEvidence(selected_id=selected_id, refused=True,
                                       refusal_reason="malformed store")
    seen_clean = set()
    for key, record in items:
        if _clean_id(key) != key or key in seen_clean:
            return SyntheticDeleteEvidence(
                selected_id=selected_id, refused=True,
                refusal_reason="malformed or colliding record id")
        seen_clean.add(key)
        try:
            materialized = dict(record.items()) if isinstance(record, Mapping) else None
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException:
            materialized = None
        if materialized is None:
            return SyntheticDeleteEvidence(
                selected_id=selected_id, refused=True,
                refusal_reason="malformed record")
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
        try:
            items = list((records or {}).items())
        except BaseException:
            raise ValueError("records must be a mapping") from None
        for rid, record in items:
            clean = _clean_id(rid)
            if clean is None or not isinstance(record, Mapping):
                raise ValueError("record_id and mapping record required")
            if clean in self._records:
                raise ValueError("colliding record id")
            try:
                materialized = dict(record.items())
            except BaseException:
                raise ValueError("record_id and mapping record required") from None
            self._records[clean] = copy.deepcopy(materialized)

    def put(self, record_id: str, record: Mapping[str, Any]) -> None:
        clean = _clean_id(record_id)
        if clean is None or not isinstance(record, Mapping):
            raise ValueError("record_id and mapping record required")
        try:
            materialized = dict(record.items())
        except BaseException:
            raise ValueError("record_id and mapping record required") from None
        self._records[clean] = copy.deepcopy(materialized)

    def get(self, record_id: str) -> dict[str, Any] | None:
        clean = _clean_id(record_id)
        if clean is None:
            return None
        record = self._records.get(clean)
        return copy.deepcopy(record) if record is not None else None

    def ids(self) -> list[str]:
        return sorted(self._records)

    def snapshot(self) -> dict[str, dict[str, Any]]:
        return copy.deepcopy(self._records)

    def delete_selected(self, selected_id: str) -> SyntheticDeleteEvidence:
        return delete_selected_synthetic(self._records, selected_id)
