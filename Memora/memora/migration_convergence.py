"""UTP-194: event-feed state preserved when migration histories converge.

Local fixture only — never a real store. Two valid predecessor
histories converge to the same head, original event IDs, feed order
and lifecycle fields are preserved, replay produces zero changes, a
mismatched target is rejected before any operation, and unexpected
lineage is never auto-repaired.
"""

from __future__ import annotations

import copy
from typing import Any, Mapping

HEAD = "converged-head-v1"
VALID_PREDECESSORS = {"legacy-a", "legacy-b"}


def converge(snapshot: dict[str, Any], *, target: str,
             expected_target: str) -> dict[str, Any]:
    if not isinstance(target, str) or not target.strip() \
            or not isinstance(expected_target, str) \
            or not expected_target.strip():
        raise ValueError("invalid_target")
    if target.strip() != expected_target.strip():
        raise ValueError("mismatched_target")
    if not isinstance(snapshot, Mapping):
        raise ValueError("invalid_snapshot")
    events = snapshot.get("events", [])
    if not isinstance(events, (list, tuple)):
        raise ValueError("invalid_events")
    seen = set()
    for event in events:
        if not isinstance(event, Mapping):
            raise ValueError("invalid_event")
        event_id = event.get("id")
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("invalid_event_id")
        if event_id.strip() in seen:
            raise ValueError("duplicate_event_id")
        seen.add(event_id.strip())
    history = snapshot.get("history")
    if history not in VALID_PREDECESSORS and history != HEAD:
        raise ValueError("unexpected_lineage")
    result = copy.deepcopy(snapshot)
    if history == HEAD:
        return {"snapshot": result, "changes": 0, "head": HEAD}
    result["history"] = HEAD
    for event in result.get("events", []):
        event.setdefault("lifecycle", "active")
    return {"snapshot": result, "changes": 1, "head": HEAD}
