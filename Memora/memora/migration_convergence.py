"""UTP-194: event-feed state preserved when migration histories converge.

Local fixture only — never a real store. Two valid predecessor
histories converge to the same head, original event IDs, feed order
and lifecycle fields are preserved, replay produces zero changes, a
mismatched target is rejected before any operation, and unexpected
lineage is never auto-repaired.
"""

from __future__ import annotations

import copy
from typing import Any

HEAD = "converged-head-v1"
VALID_PREDECESSORS = {"legacy-a", "legacy-b"}


def converge(snapshot: dict[str, Any], *, target: str,
             expected_target: str) -> dict[str, Any]:
    if target != expected_target:
        raise ValueError("mismatched_target")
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
