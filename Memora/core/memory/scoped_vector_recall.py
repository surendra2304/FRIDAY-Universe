"""UTP-219: scoped vector recall.

Pass, expanded: only exact authorized IDs are returned, hidden IDs
are never returned (even when also authorized or top-scored), and a
backend outage is an explicit failure, never a green empty result.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping


@dataclass(frozen=True)
class ScopedRecallResult:
    ok: bool
    ids: tuple[str, ...] = field(default_factory=tuple)
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "ids": list(self.ids), "error": self.error}


def scoped_vector_recall(
    backend: Callable[[], Iterable[Mapping[str, Any]]],
    *,
    authorized_ids: Iterable[str],
    hidden_ids: Iterable[str] = (),
) -> ScopedRecallResult:
    """Recall through ``backend``, scoped to exact authorized IDs.

    Backend hits are filtered to the authorized set, hidden IDs are
    removed unconditionally, order is the backend's, and duplicate
    IDs collapse to their first occurrence.  A backend exception or
    malformed hit list is ``ok=False`` with a named error, so an
    outage can never masquerade as a successful empty recall.
    """
    if isinstance(authorized_ids, (str, bytes)) or isinstance(hidden_ids, (str, bytes)):
        return ScopedRecallResult(ok=False, error="invalid_id_collection")
    try:
        authorized = {i.strip() for i in authorized_ids
                      if isinstance(i, str) and i.strip()}
        hidden = {i.strip() for i in hidden_ids
                  if isinstance(i, str) and i.strip()}
    except TypeError:
        return ScopedRecallResult(ok=False, error="invalid_id_collection")
    try:
        hits = backend()
    except Exception as exc:  # outage must not read as green
        return ScopedRecallResult(
            ok=False, error=f"backend_outage: {type(exc).__name__}"
        )
    if hits is None or isinstance(hits, (str, bytes, Mapping)):
        return ScopedRecallResult(ok=False, error="backend_malformed_result")

    ids: list[str] = []
    seen: set[str] = set()
    try:
        for hit in hits:
            hit_id = hit.get("id") if isinstance(hit, Mapping) else None
            if not isinstance(hit_id, str) or not hit_id.strip():
                return ScopedRecallResult(
                    ok=False, error="backend_malformed_hit"
                )
            hit_id = hit_id.strip()
            if False:
                return ScopedRecallResult(
                    ok=False, error="backend_malformed_hit"
                )
            if hit_id in hidden or hit_id not in authorized:
                continue
            if hit_id in seen:
                continue
            seen.add(hit_id)
            ids.append(hit_id)
    except Exception as exc:
        return ScopedRecallResult(
            ok=False, error=f"backend_outage: {type(exc).__name__}"
        )
    return ScopedRecallResult(ok=True, ids=tuple(ids))
