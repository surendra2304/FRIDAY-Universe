"""Stage 6 notification durability tests.

These tests prove that the existing in-app notification queue can survive a
process restart through its SQLite/Oracle persistence, and that a store outage
is reported honestly instead of hiding queued messages.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.unit]

from friday.observability.notifications import NotificationManager

pytest.importorskip("friday.core.oracle")


def test_notification_survives_sqlite_restart_and_can_be_deleted(tmp_path):
    db_path = tmp_path / "notifications.db"
    notification_id = "stage6-restart-probe"

    first = NotificationManager()
    first.enable_persistence(str(db_path))
    returned_id = first.post_notification(
        "Stage 6 restart-safe in-app notification test",
        category="stage6_restart_probe",
        severity="info",
        metadata={"test": True},
        notification_id=notification_id,
    )
    assert returned_id == notification_id

    before = first.fetch_pending_notifications(mark_delivered=False)
    assert len(before) == 1
    assert before[0].notification_id == notification_id
    assert before[0].message == "Stage 6 restart-safe in-app notification test"

    # A new manager over the same store represents a restarted FRIDAY process.
    restarted = NotificationManager()
    restarted.enable_persistence(str(db_path))
    after = restarted.fetch_pending_notifications(mark_delivered=False)
    assert len(after) == 1
    assert after[0].notification_id == notification_id
    assert after[0].category == "stage6_restart_probe"
    assert after[0].metadata.get("test") is True

    status = restarted.persistence_status()
    assert status["mode"] == "sqlite"
    assert status["durable"] is False
    assert status["fallback_active"] is False

    removed = restarted.delete_notification(notification_id)
    assert removed is True
    assert restarted.fetch_pending_notifications(mark_delivered=False) == []
    assert restarted.delete_notification(notification_id) is False


def test_oracle_startup_failure_falls_back_to_memory_honestly():
    manager = NotificationManager()

    # Force the Oracle path to fail during startup without touching production.
    import friday.observability.notifications as module

    original = module.oracle.ensure_schema
    module.oracle.ensure_schema = lambda: (_ for _ in ()).throw(RuntimeError("oracle unavailable"))
    try:
        result = manager.enable_persistence_safely()
    finally:
        module.oracle.ensure_schema = original

    assert result["mode"] == "memory_fallback"
    assert result["durable"] is False
    assert result["fallback_active"] is True
    assert "oracle unavailable" in (result["last_storage_error"] or "")
    assert result["backend"] == "memory"

    notification_id = "stage6-fallback-probe"
    returned = manager.post_notification(
        "fallback message",
        category="stage6_restart_probe",
        notification_id=notification_id,
    )
    assert returned == notification_id
    pending = manager.fetch_pending_notifications(mark_delivered=False)
    assert len(pending) == 1
    assert pending[0].notification_id == notification_id
    assert manager.persistence_status()["pending_in_memory"] == 1


def test_oracle_operation_failure_keeps_message_and_reports_fallback(monkeypatch):
    import friday.observability.notifications as module

    manager = NotificationManager()
    # Pretend Oracle persistence is active, then make every Oracle call fail.
    manager._storage = "oracle"
    manager._persistence_attempted = True
    manager._persistence_error = None
    manager._fallback_active = False

    monkeypatch.setattr(module.oracle, "execute", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("write failed")))
    monkeypatch.setattr(module.oracle, "query_all", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("read failed")))

    notification_id = "stage6-op-fallback-probe"
    returned = manager.post_notification(
        "operation fallback message",
        category="stage6_restart_probe",
        notification_id=notification_id,
    )
    assert returned == notification_id

    status = manager.persistence_status()
    assert status["mode"] == "memory_fallback"
    assert status["fallback_active"] is True
    assert "post:" in (status["last_storage_error"] or "")
    assert status["pending_in_memory"] == 1

    pending = manager.fetch_pending_notifications(mark_delivered=False)
    assert len(pending) == 1
    assert pending[0].notification_id == notification_id
    assert pending[0].message == "operation fallback message"

    # The failed read must not pretend the message was delivered.
    assert pending[0].delivered is False
    assert manager.persistence_status()["pending_in_memory"] == 1

    removed = manager.delete_notification(notification_id)
    assert removed is True
    assert manager.fetch_pending_notifications(mark_delivered=False) == []


def test_notification_manager_does_not_claim_durable_when_memory_only():
    manager = NotificationManager()
    status = manager.persistence_status()
    assert status["mode"] == "memory"
    assert status["durable"] is False
    assert status["fallback_active"] is False
    assert status["pending_in_memory"] == 0
