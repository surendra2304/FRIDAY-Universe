"""UTP-261: verify migration diagnostic logging and lifecycle flags.

Independent of the data migration itself: the diagnostic log must
preserve the exact fixture issue, cloud-sync state stays explicit
pending/confirmed and is never auto-flipped by a successful upgrade,
and missing lifecycle information blocks stage acceptance.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping

SYNC_PENDING = "pending"
SYNC_CONFIRMED = "confirmed"
_SYNC_STATES = {SYNC_PENDING, SYNC_CONFIRMED}


@dataclass(frozen=True)
class MigrationDiagnosticsResult:
    accepted: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    sync_states: tuple[tuple[str, str], ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, Any]:
        return {
            "accepted": self.accepted,
            "reasons": list(self.reasons),
            "sync_states": dict(self.sync_states),
        }


def verify_migration_diagnostics(
    rows_before: Iterable[Mapping[str, Any]],
    rows_after: Iterable[Mapping[str, Any]],
    *,
    diagnostic_log_before: Iterable[str],
    diagnostic_log_after: Iterable[str],
    migration_succeeded: bool,
) -> MigrationDiagnosticsResult:
    """Verify diagnostics/lifecycle preservation across a migration."""
    reasons: list[str] = []
    before_log = list(diagnostic_log_before)
    after_log = list(diagnostic_log_after)
    for entry in before_log:
        if entry not in after_log:
            reasons.append(f"diagnostic log lost exact entry: {entry!r}")

    before = {r.get("id"): r for r in rows_before}
    sync_states: list[tuple[str, str]] = []
    for row in rows_after:
        row_id = row.get("id")
        lifecycle = row.get("lifecycle_state")
        sync = row.get("cloud_sync_state")
        if not isinstance(row_id, str) or not row_id:
            reasons.append("row missing id; lifecycle unverifiable")
            continue
        if not lifecycle:
            reasons.append(
                f"{row_id}: missing lifecycle information; "
                "stage acceptance blocked"
            )
        if sync not in _SYNC_STATES:
            reasons.append(
                f"{row_id}: cloud_sync_state {sync!r} is not explicit "
                "pending/confirmed"
            )
            continue
        sync_states.append((row_id, sync))
        prior = before.get(row_id, {}).get("cloud_sync_state")
        if prior in _SYNC_STATES and prior != sync:
            reasons.append(
                f"{row_id}: cloud-sync state auto-flipped "
                f"{prior} -> {sync}"
                + (" by successful upgrade" if migration_succeeded else "")
            )
    return MigrationDiagnosticsResult(
        accepted=not reasons,
        reasons=tuple(reasons),
        sync_states=tuple(sync_states),
    )
