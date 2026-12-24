"""UTP-261: migration diagnostic logging and lifecycle flags, independently.

Disposable fixture feed rows only; no production schema is touched
and there is no backend connectivity. The local migration inspect
flow preserves the exact diagnostic log entries before and after,
round-trips each event's cloud-sync lifecycle flag as the explicit
``pending`` or ``confirmed`` state it already had -- a successful
local upgrade never auto-flips a row to cloud-synced -- and a typed
migration failure keeps its failure log instead of disappearing.
Missing lifecycle information blocks stage acceptance outright.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

_SYNC_STATES = {"pending", "confirmed"}


def inspect_migration(
    rows: Sequence[Mapping[str, Any]],
    *,
    diagnostic_log: Sequence[str],
    fail_with: Optional[str] = None,
) -> dict[str, Any]:
    log = list(diagnostic_log)
    if fail_with:
        log.append(f"migration_failed:{fail_with}")
        return {"accepted": False, "status": "migration_failed",
                "rows": [dict(r) for r in rows],
                "diagnostic_log": log,
                "cloud_sync_claimed": False}
    for row in rows:
        if row.get("cloud_synced") not in _SYNC_STATES:
            log.append(
                f"missing_lifecycle:{row.get('event_id')}")
            return {"accepted": False,
                    "status": "blocked_missing_lifecycle",
                    "rows": [dict(r) for r in rows],
                    "diagnostic_log": log,
                    "cloud_sync_claimed": False}
    migrated = [dict(r) for r in rows]
    return {"accepted": True, "status": "inspected",
            "rows": migrated,
            "diagnostic_log": log,
            "cloud_sync_claimed": False}
