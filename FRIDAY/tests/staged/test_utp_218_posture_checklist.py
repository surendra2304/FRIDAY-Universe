"""UTP-218 checklist fixtures; read-only and synthetic."""
from datetime import datetime, timezone

from friday.proactive.posture_checklist import build_posture_checklist

NOW = datetime(2026, 12, 11, 10, 0, tzinfo=timezone.utc)


def test_only_fresh_supplied_concerns_can_show_optional_owner_review():
    items = build_posture_checklist(
        [
            {"category": "updates", "status": "concern", "observed_at": "2026-12-11T09:00:00Z",
             "source_ref": "fixture:updates-1", "owner_action_eligible": True,
             "private_detail": "must not leak"},
            {"category": "backup", "status": "concern", "observed_at": "2026-12-11T09:00:00Z",
             "source_ref": "fixture:backup-1", "owner_action_eligible": False},
        ],
        now=NOW,
    )
    assert [item.state for item in items] == ["observed_concern", "observed_concern"]
    assert items[0].optional_owner_action is True
    assert items[1].optional_owner_action is False
    assert all("must not leak" not in item.message for item in items)
    assert all("No setting was changed" in item.message for item in items)


def test_stale_missing_unknown_and_future_records_are_not_checked():
    items = build_posture_checklist(
        [
            {"category": "stale", "status": "clear", "observed_at": "2026-11-01T09:00:00Z", "source_ref": "fixture:s"},
            {"category": "missing time", "status": "clear", "source_ref": "fixture:m"},
            {"category": "unknown", "status": "safe", "observed_at": "2026-12-11T09:00:00Z", "source_ref": "fixture:u"},
            {"category": "future", "status": "concern", "observed_at": "2026-12-12T09:00:00Z", "source_ref": "fixture:f", "owner_action_eligible": True},
            {"category": "malformed status", "status": ["clear"], "observed_at": "2026-12-11T09:00:00Z", "source_ref": "fixture:x"},
        ],
        now=NOW,
    )
    assert [item.state for item in items] == ["not_checked"] * 5
    assert all(not item.optional_owner_action for item in items)


def test_clear_facts_are_attributed_without_claiming_unchecked_categories_safe():
    (item,) = build_posture_checklist(
        [{"category": "screen lock", "status": "clear", "observed_at": "2026-12-11T09:00:00Z", "source_ref": "fixture:lock"}],
        now=NOW,
    )
    assert item.state == "observed_clear"
    assert item.source_ref == "fixture:lock"
    assert not item.optional_owner_action
