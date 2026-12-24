"""UTP-176: corrected facts must not survive in a stale search cache.

Disposable synthetic fixture only. Search results are cached as
snapshots carrying record ID, text, revision and scope. Correcting a
record increments its revision and purges every cached result that
references it; cache reads also revalidate snapshots against current
records, so a stale rank/cache entry can never present the prior
version as current. Legitimate near-matches are untouched.
"""

from __future__ import annotations

import re
from typing import Any

_TOKEN = re.compile(r"[a-z0-9]+")


def _tokens(text: Any) -> set[str]:
    if not isinstance(text, str):
        return set()
    return set(_TOKEN.findall(text.lower()))


def _valid_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


class StaleSearchCacheFixture:
    """Deterministic token-overlap search over synthetic memories."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}
        self._cache: dict[tuple[str, str], list[dict[str, Any]]] = {}

    def reopen(self) -> "StaleSearchCacheFixture":
        """Reopen the reader on the same records and cache state."""
        clone = StaleSearchCacheFixture()
        clone._records = self._records
        clone._cache = self._cache
        return clone

    def add(self, *, record_id: Any, text: Any,
            scope: Any = "fixture", revision: Any = 1) -> dict[str, Any]:
        if not _valid_text(record_id) or not _valid_text(text) \
                or not _valid_text(scope) \
                or isinstance(revision, bool) \
                or not isinstance(revision, int) \
                or not 1 <= revision <= 1_000_000_000:
            return {"accepted": False, "reason": "invalid_record"}
        record_id = record_id.strip()
        scope = scope.strip()
        if record_id in self._records:
            return {"accepted": False, "reason": "duplicate_record"}
        self._records[record_id] = {
            "record_id": record_id, "text": text,
            "scope": scope, "revision": revision,
        }
        # A new record can match queries whose cached result was empty
        # (or partial); never let a pre-add snapshot survive the add.
        self._cache.clear()
        return {"accepted": True, "record_id": record_id,
                "revision": revision, "scope": scope}

    def correct(self, *, record_id: Any,
                new_text: Any) -> dict[str, Any]:
        if isinstance(record_id, str):
            record_id = record_id.strip()
        record = self._records.get(record_id) \
            if isinstance(record_id, str) else None
        if record is None:
            return {"accepted": False, "reason": "unknown_record"}
        if not _valid_text(new_text):
            return {"accepted": False, "reason": "invalid_correction",
                    "record_id": record_id,
                    "revision": record["revision"]}
        old_revision = record["revision"]
        record["text"] = new_text
        record["revision"] = old_revision + 1
        # Whole-key invalidation: dropping only the corrected entry
        # would serve a partial result as a hit (the corrected record
        # may still match the query at its new revision). Any cached
        # result referencing the record is deleted entirely so the
        # next search recomputes completeness from current records.
        purged = 0
        for key in list(self._cache):
            if any(r["record_id"] == record_id
                   for r in self._cache[key]):
                purged += sum(1 for r in self._cache[key]
                              if r["record_id"] == record_id)
                del self._cache[key]
        return {"accepted": True, "record_id": record_id,
                "old_revision": old_revision,
                "revision": record["revision"],
                "scope": record["scope"],
                "purged_cache_entries": purged}

    def _compute(self, query: str, scope: str) -> list[dict[str, Any]]:
        query_tokens = _tokens(query)
        scored = []
        for record in self._records.values():
            if record["scope"] != scope:
                continue
            overlap = len(query_tokens & _tokens(record["text"]))
            if overlap:
                scored.append((-overlap, record["record_id"], {
                    "record_id": record["record_id"],
                    "text": record["text"],
                    "revision": record["revision"],
                    "scope": record["scope"],
                    "rank_score": overlap,
                    "current": True,
                }))
        scored.sort(key=lambda item: (item[0], item[1]))
        return [item[2] for item in scored]

    def search(self, query: Any, *,
               scope: Any = "fixture") -> dict[str, Any]:
        if not _valid_text(query) or not _valid_text(scope) \
                or not _tokens(query):
            return {"status": "invalid_query", "results": [],
                    "scope": scope if isinstance(scope, str) else None}
        scope = scope.strip()
        key = (" ".join(sorted(_tokens(query))), scope)
        cached = self._cache.get(key)
        if cached is not None:
            fresh = all(
                (current := self._records.get(r["record_id"])) is not None
                and current["revision"] == r["revision"]
                and current["text"] == r["text"]
                and current["scope"] == r["scope"] == scope
                for r in cached
            )
            if fresh:
                return {"status": "ok", "cache": "hit",
                        "results": [dict(r) for r in cached],
                        "scope": scope}
            del self._cache[key]
        results = self._compute(query, scope)
        if results:
            # Empty results are never cached: all([]) is True, so a
            # cached [] would read as fresh forever after an add.
            self._cache[key] = [dict(r) for r in results]
        return {"status": "ok", "cache": "miss",
                "results": results, "scope": scope}
