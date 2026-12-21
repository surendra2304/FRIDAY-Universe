"""Stage 6 delivery tests: once-per-day, restart safety, quiet hours and receipts."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

pytestmark = [pytest.mark.unit]

from friday.observability.notifications import NotificationManager
from friday.proactive import daily_update_delivery as delivery

UTC = timezone.utc


def _sample_update(*, gaps: bool = True) -> dict:
    sources = [
        {"key": "memora", "name": "Memora agent events", "status": "ok", "count": 1, "detail": "1 event"},
    ]
    if gaps:
        sources.append(
            {
                "key": "intelx",
                "name": "IntelX notices",
                "status": "error",
                "count": 0,
                "detail": "Unavailable: HTTP 500",
            }
        )
    return {
        "status": "degraded" if gaps else "ok",
        "generated_at_utc": "2026-12-21T02:30:00Z",
        "generated_at_ist": "2026-12-21T08:00:00+05:30",
        "summary": "2 ranked item(s) shown.",
        "text": "FRIDAY daily update\n- item one\n- item two",
        "items": [{"id": "one"}, {"id": "two"}],
        "sources": sources,
    }


def _notifications(tmp_path) -> NotificationManager:
    manager = NotificationManager()
    manager.enable_persistence(str(tmp_path / "notifications.db"))
    return manager


def _run(coro):
    return asyncio.run(coro)


def test_delivery_receipt_and_once_per_day(tmp_path):
    notifications = _notifications(tmp_path)
    state_path = tmp_path / "state" / "delivery.json"
    calls = []

    def builder(now):
        calls.append(now)
        return _sample_update()

    now = datetime(2026, 12, 21, 2, 30, tzinfo=UTC)  # 08:00 IST
    first = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
            worker_id="test-worker",
        )
    )
    assert first["status"] == "delivered"
    assert first["delivered"] is True
    assert first["executed"] is True
    assert first["reason"] is None
    assert len(calls) == 1

    receipt = first["receipt"]
    assert receipt["day_ist"] == "2026-12-21"
    assert receipt["delivered"] is True
    assert receipt["sent_at_utc"] == "2026-12-21T02:30:00Z"
    assert receipt["item_count"] == 2
    assert receipt["notification_id"] == "daily_update:2026-12-21"
    assert receipt["channel"] == "in_app_notification"
    assert len(receipt["source_gaps"]) == 1
    assert receipt["source_gaps"][0]["name"] == "IntelX notices"
    assert receipt["source_gaps"][0]["status"] == "error"

    pending = notifications.fetch_pending_notifications(mark_delivered=False)
    assert len(pending) == 1
    assert pending[0].notification_id == "daily_update:2026-12-21"
    assert pending[0].category == "daily_update"
    assert pending[0].metadata["item_count"] == 2
    assert pending[0].metadata["source_gaps"][0]["status"] == "error"

    rows = delivery.list_deliveries(state_path)
    assert len(rows) == 1
    assert rows[0]["status"] == "delivered"

    second = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
            worker_id="second-worker",
        )
    )
    assert second["status"] == "not_sent"
    assert second["delivered"] is False
    assert second["already_delivered"] is True
    assert second["reason"] == "already_delivered_today"
    assert second["receipt"]["sent_at_utc"] == "2026-12-21T02:30:00Z"
    assert len(calls) == 1
    assert len(notifications.fetch_pending_notifications(mark_delivered=False)) == 1
    assert delivery.get_delivery("2026-12-21", state_path)["status"] == "delivered"


def test_delivered_state_survives_restart_and_retry_is_refused(tmp_path):
    notifications = _notifications(tmp_path)
    state_path = tmp_path / "state" / "delivery.json"
    calls = []

    def builder(now):
        calls.append(now)
        return _sample_update(gaps=False)

    now = datetime(2026, 12, 21, 8, 15, tzinfo=UTC)  # 13:45 IST
    first = _run(
        delivery.maybe_deliver_daily_update(
            notifications, now=now, trigger="manual", builder=builder, state_path=state_path
        )
    )
    assert first["status"] == "delivered"

    # Simulate a new process: fresh manager object, same state file + notification DB.
    restarted_notifications = _notifications(tmp_path)
    recovery = delivery.recover_interrupted_deliveries("restarted-worker", now=now, state_path=state_path)
    assert recovery["recovered_interrupted"] == 0
    retry = _run(
        delivery.maybe_deliver_daily_update(
            restarted_notifications,
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
            worker_id="restarted-worker",
        )
    )
    assert retry["status"] == "not_sent"
    assert retry["reason"] == "already_delivered_today"
    assert retry["receipt"]["status"] == "delivered"
    assert retry["receipt"]["sent_at_utc"] == "2026-12-21T08:15:00Z"
    assert len(calls) == 1
    rows = delivery.list_deliveries(state_path)
    assert len(rows) == 1
    assert rows[0]["status"] == "delivered"


def test_interrupted_send_after_restart_is_not_retried(tmp_path):
    state_path = tmp_path / "state" / "delivery.json"
    notifications = _notifications(tmp_path)
    # Put a claimed/sending row on disk to represent a crash mid-send.
    now = datetime(2026, 12, 21, 2, 30, tzinfo=UTC)
    with delivery._locked(state_path) as path:
        data = delivery._load(path)
        data["deliveries"]["2026-12-21"] = {
            "day_ist": "2026-12-21",
            "status": "sending",
            "attempt_id": "attempt-stuck",
            "delivered": False,
            "retryable": True,
            "attempted_at_utc": "2026-12-21T02:30:00Z",
            "attempted_at_ist": "2026-12-21T08:00:00+05:30",
            "sent_at_utc": None,
            "sent_at_ist": None,
            "item_count": 0,
            "source_gaps": [],
            "notification_id": None,
            "channel": "in_app_notification",
            "category": "daily_update",
            "trigger": "scheduled",
            "worker_id": "dead-worker",
        }
        delivery._save(path, data)

    recovery = delivery.recover_interrupted_deliveries("new-worker", now=now, state_path=state_path)
    assert recovery["recovered_interrupted"] == 1
    row = delivery.get_delivery("2026-12-21", state_path)
    assert row["status"] == "not_sent"
    assert row["delivered"] is False
    assert row["retryable"] is False
    assert row["reason"] == "interrupted_during_delivery_unknown_not_retried"

    calls = []

    def builder(now_arg):
        calls.append(now_arg)
        return _sample_update()

    outcome = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
            worker_id="new-worker",
        )
    )
    assert outcome["status"] == "not_sent"
    assert outcome["reason"] == "previous_attempt_interrupted_not_retried"
    assert calls == []
    assert notifications.fetch_pending_notifications(mark_delivered=False) == []


def test_quiet_hours_refusal_and_later_manual_delivery(tmp_path):
    notifications = _notifications(tmp_path)
    state_path = tmp_path / "state" / "delivery.json"
    calls = []

    def builder(now):
        calls.append(now)
        return _sample_update()

    quiet_time = datetime(2026, 12, 21, 1, 15, tzinfo=UTC)  # 06:45 IST, inside quiet hours
    refused = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=quiet_time,
            trigger="manual",
            builder=builder,
            state_path=state_path,
        )
    )
    assert refused["status"] == "not_sent"
    assert refused["delivered"] is False
    assert refused["reason"] == "quiet_hours"
    assert refused["receipt"]["status"] == "not_sent"
    assert refused["receipt"]["reason"] == "quiet_hours"
    assert refused["receipt"]["delivered"] is False
    assert refused["receipt"]["item_count"] == 0
    assert calls == []
    assert notifications.fetch_pending_notifications(mark_delivered=False) == []

    after_quiet = datetime(2026, 12, 21, 1, 35, tzinfo=UTC)  # 07:05 IST, quiet hours over
    sent = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=after_quiet,
            trigger="manual",
            builder=builder,
            state_path=state_path,
        )
    )
    assert sent["status"] == "delivered"
    assert sent["receipt"]["sent_at_utc"] == "2026-12-21T01:35:00Z"
    assert len(calls) == 1
    assert len(notifications.fetch_pending_notifications(mark_delivered=False)) == 1


def test_scheduled_trigger_waits_for_configured_time_and_default_is_0800(tmp_path):
    notifications = _notifications(tmp_path)
    state_path = tmp_path / "state" / "delivery.json"
    calls = []

    def builder(now):
        calls.append(now)
        return _sample_update()

    assert delivery.get_daily_update_time_ist(SimpleNamespace(daily_update_time_ist="08:00")) == "08:00"
    assert delivery.get_daily_update_time_ist(SimpleNamespace(daily_update_time_ist="bad")) == "08:00"

    early = datetime(2026, 12, 21, 2, 0, tzinfo=UTC)  # 07:30 IST, before 08:00 IST
    wait = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=early,
            trigger="scheduled",
            builder=builder,
            state_path=state_path,
            schedule_time_ist="08:00",
        )
    )
    assert wait["status"] == "not_sent"
    assert wait["reason"] == "before_scheduled_time"
    assert wait["delivered"] is False
    assert calls == []

    due = datetime(2026, 12, 21, 2, 30, tzinfo=UTC)  # 08:00 IST
    sent = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=due,
            trigger="scheduled",
            builder=builder,
            state_path=state_path,
            schedule_time_ist="08:00",
        )
    )
    assert sent["status"] == "delivered"
    assert sent["scheduled_time_ist"] == "08:00"
    assert len(calls) == 1


def test_send_failure_is_not_sent_with_reason_and_retry_sends_once(tmp_path):
    state_path = tmp_path / "state" / "delivery.json"
    now = datetime(2026, 12, 21, 2, 30, tzinfo=UTC)
    calls = []

    class FailingNotifications:
        def post_notification(self, *args, **kwargs):
            raise RuntimeError("in-app queue unavailable")

        def fetch_pending_notifications(self, mark_delivered=False):
            return []

    def builder(now_arg):
        calls.append(now_arg)
        return _sample_update()

    failed = _run(
        delivery.maybe_deliver_daily_update(
            FailingNotifications(),
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
        )
    )
    assert failed["status"] == "not_sent"
    assert failed["delivered"] is False
    assert failed["sent"] is False
    assert failed["reason"].startswith("send_failed:RuntimeError: in-app queue unavailable")
    receipt = failed["receipt"]
    assert receipt["status"] == "not_sent"
    assert receipt["delivered"] is False
    assert receipt["sent_at_utc"] is None
    assert receipt["sent_at_ist"] is None
    assert receipt["item_count"] == 2
    assert receipt["source_gaps"][0]["name"] == "IntelX notices"
    assert receipt["notification_id"] is None
    assert receipt["reason"].startswith("send_failed:")
    assert len(calls) == 1

    # The failed attempt is not latched as delivered; one retry can deliver once.
    notifications = _notifications(tmp_path)
    retry = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
        )
    )
    assert retry["status"] == "delivered"
    assert retry["receipt"]["sent_at_utc"] == "2026-12-21T02:30:00Z"
    assert len(calls) == 2
    assert len(notifications.fetch_pending_notifications(mark_delivered=False)) == 1

    second_retry = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=builder,
            state_path=state_path,
        )
    )
    assert second_retry["status"] == "not_sent"
    assert second_retry["reason"] == "already_delivered_today"
    assert len(calls) == 2
    assert len(notifications.fetch_pending_notifications(mark_delivered=False)) == 1


def test_build_failure_is_not_sent_and_cleanup_removes_test_rows(tmp_path):
    notifications = _notifications(tmp_path)
    state_path = tmp_path / "state" / "delivery.json"
    now = datetime(2026, 12, 21, 2, 30, tzinfo=UTC)

    def broken_builder(now_arg):
        raise RuntimeError("all sources down")

    failed = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=broken_builder,
            state_path=state_path,
        )
    )
    assert failed["status"] == "not_sent"
    assert failed["reason"].startswith("build_failed:RuntimeError: all sources down")
    assert failed["receipt"]["item_count"] == 0
    assert failed["receipt"]["delivered"] is False
    assert notifications.fetch_pending_notifications(mark_delivered=False) == []

    sent = _run(
        delivery.maybe_deliver_daily_update(
            notifications,
            now=now,
            trigger="manual",
            builder=lambda now_arg: _sample_update(),
            state_path=state_path,
        )
    )
    assert sent["status"] == "delivered"
    counts_before = delivery.notification_counts(notifications, "daily_update:2026-12-21")
    assert counts_before["pending_daily_update"] == 1
    assert counts_before["pending_total"] == 1
    assert delivery.list_deliveries(state_path)[0]["status"] == "delivered"

    cleanup = delivery.delete_delivery_row("2026-12-21", notifications=notifications, state_path=state_path)
    assert cleanup["removed"] is True
    assert cleanup["notification_removed"] is True
    assert cleanup["remaining_delivery_rows"] == 0
    assert cleanup["in_app_notifications"]["pending_total"] == 0
    assert cleanup["in_app_notifications"]["pending_daily_update"] == 0
    assert delivery.list_deliveries(state_path) == []
    assert notifications.fetch_pending_notifications(mark_delivered=False) == []

def test_slow_build_cannot_send_after_quiet_hours_begin(tmp_path, monkeypatch):
    # UTC 16:29 -> 21:59 IST; builder resumes at 22:00 IST.
    wall = [datetime(2026, 12, 21, 16, 29, tzinfo=UTC)]
    original_utc = delivery._utc
    monkeypatch.setattr(delivery, "_utc", lambda value=None: original_utc(wall[0] if value is None else value))
    manager = _notifications(tmp_path)

    async def slow_builder(_snapshot_utc):
        await asyncio.sleep(0)
        wall[0] = datetime(2026, 12, 21, 16, 30, tzinfo=UTC)
        return _sample_update()

    result = _run(delivery.maybe_deliver_daily_update(
        manager, builder=slow_builder, state_path=tmp_path / "delivery.json",
        schedule_time_ist="08:00",
    ))

    assert result["status"] == "not_sent"
    assert result["reason"] == "quiet_hours"
    assert result["receipt"]["retryable"] is True
    assert delivery.notification_counts(manager)["pending_daily_update"] == 0
