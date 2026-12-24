"""UTP-261: migration diagnostics and lifecycle flags."""

from memora_upgrade.migration_diagnostics import inspect_migration

ROWS = [{"event_id": "fixture-event-1", "cloud_synced": "pending"},
        {"event_id": "fixture-event-2", "cloud_synced": "confirmed"}]
LOG = ["diagnostic:fixture-issue-alpha"]


def test_diagnostic_log_preserved_exactly():
    result = inspect_migration(ROWS, diagnostic_log=LOG)
    assert result["accepted"] is True
    assert result["diagnostic_log"] == LOG


def test_cloud_sync_state_retained_not_auto_flipped():
    result = inspect_migration(ROWS, diagnostic_log=LOG)
    states = {r["event_id"]: r["cloud_synced"] for r in result["rows"]}
    assert states == {"fixture-event-1": "pending",
                      "fixture-event-2": "confirmed"}
    assert result["cloud_sync_claimed"] is False


def test_typed_failure_keeps_failure_log():
    result = inspect_migration(
        ROWS, diagnostic_log=LOG, fail_with="fixture_typed_failure")
    assert result["accepted"] is False
    assert result["status"] == "migration_failed"
    assert result["diagnostic_log"] == LOG + [
        "migration_failed:fixture_typed_failure"]


def test_missing_lifecycle_blocks_acceptance():
    rows = [{"event_id": "fixture-event-3"}]
    result = inspect_migration(rows, diagnostic_log=LOG)
    assert result["accepted"] is False
    assert result["status"] == "blocked_missing_lifecycle"
    assert "missing_lifecycle:fixture-event-3" in result["diagnostic_log"]
