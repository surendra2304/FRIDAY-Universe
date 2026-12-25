"""UTP-261: verify migration diagnostic logging and lifecycle flags.

Pass: diagnostic log preserves the exact fixture issue; cloud-sync
state is retained as explicit pending or confirmed rather than
auto-flipped. Missing lifecycle information blocks stage acceptance.
"""

from core.memory.migration_diagnostics import verify_migration_diagnostics

ISSUE = "fixture issue: event feed row evt-1 missing optional tag"
ROWS = [
    {"id": "evt-1", "lifecycle_state": "active", "cloud_sync_state": "pending"},
    {
        "id": "evt-2",
        "lifecycle_state": "archived",
        "cloud_sync_state": "confirmed",
    },
]


def test_log_preserved_and_sync_states_retained():
    result = verify_migration_diagnostics(
        ROWS,
        [dict(r) for r in ROWS],
        diagnostic_log_before=[ISSUE],
        diagnostic_log_after=[ISSUE, "migration completed"],
        migration_succeeded=True,
    )
    assert result.accepted is True
    assert dict(result.sync_states) == {
        "evt-1": "pending",
        "evt-2": "confirmed",
    }


def test_successful_upgrade_must_not_auto_flip_sync_or_lose_log():
    flipped = [dict(r) for r in ROWS]
    flipped[0]["cloud_sync_state"] = "confirmed"
    result = verify_migration_diagnostics(
        ROWS,
        flipped,
        diagnostic_log_before=[ISSUE],
        diagnostic_log_after=["migration completed"],
        migration_succeeded=True,
    )
    assert result.accepted is False
    joined = "\n".join(result.reasons)
    assert "diagnostic log lost exact entry" in joined
    assert "auto-flipped pending -> confirmed" in joined


def test_missing_lifecycle_blocks_stage_acceptance():
    rows = [dict(r) for r in ROWS]
    rows[1]["lifecycle_state"] = None
    result = verify_migration_diagnostics(
        ROWS,
        rows,
        diagnostic_log_before=[ISSUE],
        diagnostic_log_after=[ISSUE],
        migration_succeeded=False,
    )
    assert result.accepted is False
    assert "missing lifecycle information" in "\n".join(result.reasons)

    rows = [dict(r) for r in ROWS]
    rows[0]["cloud_sync_state"] = True
    result = verify_migration_diagnostics(
        ROWS,
        rows,
        diagnostic_log_before=[],
        diagnostic_log_after=[],
        migration_succeeded=True,
    )
    assert result.accepted is False
    assert "not explicit pending/confirmed" in "\n".join(result.reasons)
