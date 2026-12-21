"""Stage 6: daily FRIDAY update delivery through the in-app notification path.

The builder in ``daily_update.py`` is read-only. This module adds the daily
scheduler gate and a file-backed delivery receipt so the update arrives once
per IST day after quiet hours, through FRIDAY's existing in-app
``NotificationManager.post_notification`` path only.

Honesty rules:
- quiet hours (22:00-07:00 IST) always refuse to send;
- the configured time defaults to 08:00 IST (``FRIDAY_DAILY_UPDATE_TIME_IST``);
- a delivered day is latched on disk, so a restart, second worker or retry
  cannot send it twice;
- a failed send stores status ``not_sent`` with a reason and never claims the
  items were delivered;
- an attempt interrupted by a crash is marked not sent and is NOT retried
  automatically, because the notification may already have been queued.
"""

from __future__ import annotations

import fcntl
import inspect
import json
import logging
import os
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

from friday.core.owner_time import OWNER_TZ, now_owner_tz
from friday.proactive.daily_update import in_quiet_hours

logger = logging.getLogger(__name__)

DEFAULT_TIME_IST = "08:00"
TIME_ENV = "FRIDAY_DAILY_UPDATE_TIME_IST"
STATE_ENV = "FRIDAY_DAILY_UPDATE_STATE_FILE"
POLL_ENV = "FRIDAY_DAILY_UPDATE_POLL_SECONDS"
MAX_ITEMS_ENV = "FRIDAY_DAILY_UPDATE_MAX_ITEMS"
DEFAULT_MAX_ITEMS = 12
CATEGORY = "daily_update"
CHANNEL = "in_app_notification"


def _utc(value: datetime | None = None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _iso_utc(value: datetime) -> str:
    return _utc(value).strftime("%Y-%m-%dT%H:%M:%SZ")


def _iso_ist(value: datetime) -> str:
    return _utc(value).astimezone(OWNER_TZ).isoformat(timespec="seconds")


def _raw_setting_time(settings: Any | None = None) -> str:
    raw = (os.getenv(TIME_ENV) or "").strip()
    if raw:
        return raw
    if settings is not None:
        return str(getattr(settings, "daily_update_time_ist", "") or "").strip()
    try:
        from friday.core.config import get_settings

        return str(getattr(get_settings(), "daily_update_time_ist", "") or "").strip()
    except Exception:
        return ""


def parse_schedule_time_ist(value: str | None) -> tuple[int, int]:
    """Return (hour, minute) for HH:MM in IST; invalid values fall back to 08:00."""
    text = (value or "").strip()
    try:
        parts = text.split(":")
        if len(parts) != 2:
            raise ValueError("expected HH:MM")
        hour = int(parts[0])
        minute = int(parts[1])
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError("out of range")
        return hour, minute
    except (TypeError, ValueError):
        if text:
            logger.warning("[DAILY-UPDATE] invalid %s=%r; using %s IST", TIME_ENV, text, DEFAULT_TIME_IST)
        return 8, 0


def get_daily_update_time_ist(settings: Any | None = None) -> str:
    hour, minute = parse_schedule_time_ist(_raw_setting_time(settings))
    return f"{hour:02d}:{minute:02d}"


def get_poll_seconds() -> int:
    try:
        return max(10, int(os.getenv(POLL_ENV) or "60"))
    except (TypeError, ValueError):
        return 60


def get_max_items() -> int:
    try:
        return max(1, min(50, int(os.getenv(MAX_ITEMS_ENV) or DEFAULT_MAX_ITEMS)))
    except (TypeError, ValueError):
        return DEFAULT_MAX_ITEMS


def default_state_path() -> str:
    override = (os.getenv(STATE_ENV) or "").strip()
    if override:
        return override
    cwd = os.getcwd()
    if os.path.basename(cwd) == "FRIDAY" or os.path.isdir(os.path.join(cwd, ".data")):
        return os.path.abspath(os.path.join(cwd, ".data", "daily_update", "delivery_state.json"))
    here = os.path.dirname(__file__)  # FRIDAY/src/friday/proactive
    return os.path.abspath(
        os.path.join(here, "..", "..", "..", ".data", "daily_update", "delivery_state.json")
    )


_THREAD_LOCKS: dict[str, threading.RLock] = {}
_THREAD_LOCKS_GUARD = threading.Lock()


def _thread_lock(path: str) -> threading.RLock:
    with _THREAD_LOCKS_GUARD:
        lock = _THREAD_LOCKS.get(path)
        if lock is None:
            lock = threading.RLock()
            _THREAD_LOCKS[path] = lock
        return lock


@contextmanager
def _locked(state_path: str | Path | None = None):
    path = Path(state_path or default_state_path()).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = Path(str(path) + ".lock")
    with _thread_lock(str(path)):
        with open(lock_path, "a+", encoding="utf-8") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                yield path
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _load(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": 1, "deliveries": {}}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except Exception as exc:
        raise RuntimeError(f"daily update delivery state unreadable ({type(exc).__name__})") from exc
    if not isinstance(data, dict) or not isinstance(data.get("deliveries"), dict):
        raise RuntimeError("daily update delivery state has invalid shape")
    return data


def _save(path: Path, data: dict[str, Any]) -> None:
    tmp = f"{path}.tmp.{os.getpid()}.{uuid.uuid4().hex[:8]}"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True, ensure_ascii=False, default=str)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def _copy(value: Any) -> Any:
    return json.loads(json.dumps(value, ensure_ascii=False, default=str))


def list_deliveries(state_path: str | Path | None = None) -> list[dict[str, Any]]:
    try:
        with _locked(state_path) as path:
            deliveries = _load(path)["deliveries"]
    except RuntimeError as exc:
        logger.warning("[DAILY-UPDATE] %s", exc)
        return []
    rows = [ _copy(row) for row in deliveries.values() if isinstance(row, dict) ]
    rows.sort(key=lambda row: str(row.get("day_ist") or ""), reverse=True)
    return rows


def get_delivery(day_ist: str, state_path: str | Path | None = None) -> dict[str, Any] | None:
    with _locked(state_path) as path:
        row = _load(path)["deliveries"].get(day_ist)
        return _copy(row) if isinstance(row, dict) else None


def _record_not_sent(
    day_ist: str,
    *,
    now_utc: datetime,
    reason: str,
    trigger: str,
    worker_id: str,
    state_path: str | Path | None,
    retryable: bool = True,
    item_count: int = 0,
    source_gaps: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    with _locked(state_path) as path:
        data = _load(path)
        deliveries = data["deliveries"]
        existing = deliveries.get(day_ist)
        if isinstance(existing, dict):
            if existing.get("status") == "delivered":
                return existing
            if existing.get("status") == "sending":
                return existing
            if existing.get("status") == "not_sent" and existing.get("reason") == reason and existing.get("trigger") == trigger:
                return existing
        receipt = {
            "day_ist": day_ist,
            "status": "not_sent",
            "delivered": False,
            "reason": reason,
            "retryable": retryable,
            "attempted_at_utc": _iso_utc(now_utc),
            "attempted_at_ist": _iso_ist(now_utc),
            "sent_at_utc": None,
            "sent_at_ist": None,
            "item_count": int(item_count),
            "source_gaps": _copy(source_gaps or []),
            "notification_id": None,
            "channel": CHANNEL,
            "category": CATEGORY,
            "trigger": trigger,
            "worker_id": worker_id,
        }
        deliveries[day_ist] = receipt
        _save(path, data)
        return _copy(receipt)


def _claim_delivery(
    day_ist: str,
    *,
    now_utc: datetime,
    trigger: str,
    worker_id: str,
    state_path: str | Path | None,
) -> dict[str, Any]:
    attempt_id = f"daily_{uuid.uuid4().hex[:12]}"
    with _locked(state_path) as path:
        data = _load(path)
        deliveries = data["deliveries"]
        existing = deliveries.get(day_ist)
        if isinstance(existing, dict):
            status = str(existing.get("status") or "")
            if status == "delivered":
                return {"claimed": False, "reason": "already_delivered_today", "receipt": _copy(existing)}
            if status == "sending":
                return {"claimed": False, "reason": "delivery_in_progress", "receipt": _copy(existing)}
            if status == "not_sent" and existing.get("retryable") is False:
                return {
                    "claimed": False,
                    "reason": "previous_attempt_interrupted_not_retried",
                    "receipt": _copy(existing),
                }
        claim = {
            "day_ist": day_ist,
            "status": "sending",
            "attempt_id": attempt_id,
            "delivered": False,
            "reason": None,
            "retryable": True,
            "attempted_at_utc": _iso_utc(now_utc),
            "attempted_at_ist": _iso_ist(now_utc),
            "sent_at_utc": None,
            "sent_at_ist": None,
            "item_count": 0,
            "source_gaps": [],
            "notification_id": None,
            "channel": CHANNEL,
            "category": CATEGORY,
            "trigger": trigger,
            "worker_id": worker_id,
        }
        deliveries[day_ist] = claim
        _save(path, data)
        return {"claimed": True, "reason": None, "receipt": _copy(claim), "attempt_id": attempt_id}


def _finalize_delivery(
    day_ist: str,
    attempt_id: str,
    *,
    status: str,
    now_utc: datetime,
    state_path: str | Path | None,
    reason: str | None = None,
    notification_id: str | None = None,
    item_count: int = 0,
    source_gaps: list[dict[str, Any]] | None = None,
    summary: str | None = None,
) -> dict[str, Any] | None:
    with _locked(state_path) as path:
        data = _load(path)
        deliveries = data["deliveries"]
        current = deliveries.get(day_ist)
        if not isinstance(current, dict) or current.get("status") != "sending" or current.get("attempt_id") != attempt_id:
            return _copy(current) if isinstance(current, dict) else None
        receipt = dict(current)
        receipt["status"] = status
        receipt["delivered"] = status == "delivered"
        receipt["reason"] = reason
        receipt["retryable"] = status != "delivered"
        receipt["item_count"] = int(item_count)
        receipt["source_gaps"] = _copy(source_gaps or [])
        receipt["notification_id"] = notification_id
        receipt["summary"] = summary
        if status == "delivered":
            receipt["sent_at_utc"] = _iso_utc(now_utc)
            receipt["sent_at_ist"] = _iso_ist(now_utc)
        deliveries[day_ist] = receipt
        _save(path, data)
        return _copy(receipt)


def recover_interrupted_deliveries(
    worker_id: str,
    *,
    now: datetime | None = None,
    state_path: str | Path | None = None,
) -> dict[str, Any]:
    """Mark in-flight rows from a dead worker not sent; never auto-retry them."""
    now_utc = _utc(now)
    recovered = 0
    try:
        with _locked(state_path) as path:
            data = _load(path)
            changed = False
            for day_ist, row in data["deliveries"].items():
                if not isinstance(row, dict) or row.get("status") != "sending":
                    continue
                updated = dict(row)
                updated["status"] = "not_sent"
                updated["delivered"] = False
                updated["retryable"] = False
                updated["reason"] = "interrupted_during_delivery_unknown_not_retried"
                updated["recovered_at_utc"] = _iso_utc(now_utc)
                updated["recovered_by"] = worker_id
                data["deliveries"][day_ist] = updated
                recovered += 1
                changed = True
            if changed:
                _save(path, data)
    except RuntimeError as exc:
        logger.warning("[DAILY-UPDATE] recovery skipped: %s", exc)
    return {"worker_id": worker_id, "recovered_interrupted": recovered, "recovered_at_utc": _iso_utc(now_utc)}


def source_gaps_from_update(update: dict[str, Any]) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []
    for source in update.get("sources") or []:
        if not isinstance(source, dict):
            continue
        status = str(source.get("status") or "")
        if status != "ok":
            gaps.append(
                {
                    "name": source.get("name") or source.get("key") or "unknown",
                    "status": status or "unknown",
                    "detail": str(source.get("detail") or ""),
                }
            )
    return gaps


def item_count_from_update(update: dict[str, Any]) -> int:
    items = update.get("items")
    if isinstance(items, list):
        return len(items)
    collected = update.get("collected")
    if isinstance(collected, dict):
        try:
            return int(collected.get("shown_items") or 0)
        except (TypeError, ValueError):
            return 0
    return 0


def _outcome(
    *,
    status: str,
    reason: str | None,
    day_ist: str,
    receipt: dict[str, Any] | None,
    already_delivered: bool = False,
    scheduled_time_ist: str | None = None,
    executed: bool = False,
) -> dict[str, Any]:
    return {
        "status": status,
        "delivered": status == "delivered",
        "sent": status == "delivered",
        "executed": executed,
        "already_delivered": already_delivered,
        "reason": reason,
        "day_ist": day_ist,
        "channel": CHANNEL,
        "scheduled_time_ist": scheduled_time_ist,
        "receipt": receipt,
    }


async def _default_builder(now_utc: datetime, max_items: int) -> dict[str, Any]:
    from friday.proactive.daily_update import collect_daily_update

    return await collect_daily_update(now=now_utc, max_items=max_items)


async def maybe_deliver_daily_update(
    notifications: Any,
    *,
    now: datetime | None = None,
    trigger: str = "scheduled",
    builder: Callable[[datetime], Any] | None = None,
    state_path: str | Path | None = None,
    schedule_time_ist: str | None = None,
    worker_id: str | None = None,
    max_items: int | None = None,
) -> dict[str, Any]:
    """Run the daily delivery gate once. Never raises; returns the outcome."""
    now_utc = _utc(now)
    now_ist = now_utc.astimezone(OWNER_TZ)
    day_ist = now_ist.strftime("%Y-%m-%d")
    trigger = "manual" if str(trigger).lower() == "manual" else "scheduled"
    schedule_text = schedule_time_ist or get_daily_update_time_ist()
    schedule_hour, schedule_minute = parse_schedule_time_ist(schedule_text)
    schedule_text = f"{schedule_hour:02d}:{schedule_minute:02d}"
    worker_id = worker_id or f"friday-daily-update:{os.getpid()}"

    # 1. Existing delivered receipt always wins: never send or overwrite it.
    try:
        existing = get_delivery(day_ist, state_path)
    except RuntimeError as exc:
        logger.warning("[DAILY-UPDATE] state unreadable: %s", exc)
        return _outcome(
            status="not_sent",
            reason=f"state_unreadable:{type(exc).__name__}",
            day_ist=day_ist,
            receipt=None,
            scheduled_time_ist=schedule_text,
        )
    if existing and existing.get("status") == "delivered":
        return _outcome(
            status="not_sent",
            reason="already_delivered_today",
            day_ist=day_ist,
            receipt=existing,
            already_delivered=True,
            scheduled_time_ist=schedule_text,
        )

    # 2. Quiet hours always refuse to send or build.
    if in_quiet_hours(now_utc):
        try:
            receipt = _record_not_sent(
                day_ist,
                now_utc=now_utc,
                reason="quiet_hours",
                trigger=trigger,
                worker_id=worker_id,
                state_path=state_path,
            )
        except RuntimeError as exc:
            return _outcome(
                status="not_sent",
                reason=f"state_unreadable:{type(exc).__name__}",
                day_ist=day_ist,
                receipt=None,
                scheduled_time_ist=schedule_text,
            )
        return _outcome(
            status="not_sent",
            reason="quiet_hours",
            day_ist=day_ist,
            receipt=receipt,
            scheduled_time_ist=schedule_text,
        )

    # 3. Scheduled runs wait for the configured IST time; manual runs do not.
    if trigger == "scheduled" and (now_ist.hour, now_ist.minute) < (schedule_hour, schedule_minute):
        return _outcome(
            status="not_sent",
            reason="before_scheduled_time",
            day_ist=day_ist,
            receipt=existing,
            scheduled_time_ist=schedule_text,
        )

    # 4. Atomically claim the day so overlapping workers cannot both send.
    try:
        claim = _claim_delivery(
            day_ist,
            now_utc=now_utc,
            trigger=trigger,
            worker_id=worker_id,
            state_path=state_path,
        )
    except RuntimeError as exc:
        logger.warning("[DAILY-UPDATE] claim refused by state error: %s", exc)
        return _outcome(
            status="not_sent",
            reason=f"state_unreadable:{type(exc).__name__}",
            day_ist=day_ist,
            receipt=None,
            scheduled_time_ist=schedule_text,
        )
    if not claim.get("claimed"):
        return _outcome(
            status="not_sent",
            reason=str(claim.get("reason") or "claim_refused"),
            day_ist=day_ist,
            receipt=claim.get("receipt"),
            already_delivered=claim.get("reason") == "already_delivered_today",
            scheduled_time_ist=schedule_text,
        )
    attempt_id = str(claim["attempt_id"])

    # 5. Build the update. A build error is not sent and is recorded honestly.
    build_fn = builder or _default_builder
    try:
        if builder is None:
            update = await build_fn(now_utc, max_items or get_max_items())
        else:
            update = build_fn(now_utc)
            if inspect.isawaitable(update):
                update = await update
        if not isinstance(update, dict):
            raise ValueError("daily update builder returned a non-object")
        if str(update.get("status") or "") == "error":
            raise RuntimeError(str(update.get("error") or "daily update builder returned status=error"))
    except Exception as exc:  # noqa: BLE001 - build failure must be stored honestly
        reason = f"build_failed:{type(exc).__name__}: {str(exc)[:200]}"
        receipt = _finalize_delivery(
            day_ist,
            attempt_id,
            status="not_sent",
            now_utc=now_utc,
            state_path=state_path,
            reason=reason,
            item_count=0,
            source_gaps=[],
        )
        return _outcome(
            status="not_sent",
            reason=reason,
            day_ist=day_ist,
            receipt=receipt,
            scheduled_time_ist=schedule_text,
            executed=False,
        )

    items = item_count_from_update(update)
    gaps = source_gaps_from_update(update)
    text = str(update.get("text") or "").strip()
    if not text:
        reason = "build_failed:empty_update_text"
        receipt = _finalize_delivery(
            day_ist,
            attempt_id,
            status="not_sent",
            now_utc=now_utc,
            state_path=state_path,
            reason=reason,
            item_count=items,
            source_gaps=gaps,
        )
        return _outcome(
            status="not_sent",
            reason=reason,
            day_ist=day_ist,
            receipt=receipt,
            scheduled_time_ist=schedule_text,
            executed=False,
        )

    # A slow build may finish after quiet hours start or after the day changes.
    send_time_utc = _utc(now)
    quiet_now = in_quiet_hours(send_time_utc)
    if quiet_now or send_time_utc.astimezone(OWNER_TZ).strftime("%Y-%m-%d") != day_ist:
        reason = "quiet_hours" if quiet_now else "day_changed_before_send"
        receipt = _finalize_delivery(
            day_ist,
            attempt_id,
            status="not_sent",
            now_utc=send_time_utc,
            state_path=state_path,
            reason=reason,
            item_count=items,
            source_gaps=gaps,
        )
        return _outcome(
            status="not_sent",
            reason=reason,
            day_ist=day_ist,
            receipt=receipt,
            scheduled_time_ist=schedule_text,
        )

    # 6. Send through the existing in-app NotificationManager only.
    notification_id = f"daily_update:{day_ist}"
    metadata = {
        "kind": CATEGORY,
        "day_ist": day_ist,
        "item_count": items,
        "source_gaps": gaps,
        "generated_at_utc": update.get("generated_at_utc"),
        "delivery_channel": CHANNEL,
    }
    try:
        if notifications is None or not hasattr(notifications, "post_notification"):
            raise RuntimeError("in-app notification manager unavailable")
        returned_id = notifications.post_notification(
            text,
            category=CATEGORY,
            severity="info",
            metadata=metadata,
            notification_id=notification_id,
        )
        if not returned_id:
            raise RuntimeError("in-app notification manager returned no notification id")
        notification_id = str(returned_id)
    except Exception as exc:  # noqa: BLE001 - send failure must never look delivered
        reason = f"send_failed:{type(exc).__name__}: {str(exc)[:200]}"
        receipt = _finalize_delivery(
            day_ist,
            attempt_id,
            status="not_sent",
            now_utc=now_utc,
            state_path=state_path,
            reason=reason,
            notification_id=None,
            item_count=items,
            source_gaps=gaps,
            summary=str(update.get("summary") or ""),
        )
        return _outcome(
            status="not_sent",
            reason=reason,
            day_ist=day_ist,
            receipt=receipt,
            scheduled_time_ist=schedule_text,
            executed=False,
        )

    # 7. Only now record the delivered receipt.
    receipt = _finalize_delivery(
        day_ist,
        attempt_id,
        status="delivered",
        now_utc=send_time_utc,
        state_path=state_path,
        reason=None,
        notification_id=notification_id,
        item_count=items,
        source_gaps=gaps,
        summary=str(update.get("summary") or ""),
    )
    return _outcome(
        status="delivered",
        reason=None,
        day_ist=day_ist,
        receipt=receipt,
        scheduled_time_ist=schedule_text,
        executed=True,
    )


def notification_counts(notifications: Any, notification_id: str | None = None) -> dict[str, Any]:
    """Read-only in-app notification counts for receipts/cleanup proof."""
    try:
        pending = notifications.fetch_pending_notifications(mark_delivered=False) or []
        ids = {str(getattr(item, "notification_id", "")) for item in pending}
        daily_count = sum(1 for item in pending if getattr(item, "category", None) == CATEGORY)
        return {
            "pending_total": len(pending),
            "pending_daily_update": daily_count,
            "latest_receipt_notification_pending": bool(notification_id and notification_id in ids),
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001 - report the read failure honestly
        return {
            "pending_total": None,
            "pending_daily_update": None,
            "latest_receipt_notification_pending": False,
            "error": f"{type(exc).__name__}: {str(exc)[:160]}",
        }


def delete_delivery_row(
    day_ist: str,
    *,
    notifications: Any | None = None,
    state_path: str | Path | None = None,
) -> dict[str, Any]:
    """Remove one test delivery receipt row and its own notification only."""
    receipt: dict[str, Any] | None = None
    remaining = 0
    with _locked(state_path) as path:
        data = _load(path)
        existing = data["deliveries"].pop(day_ist, None)
        if isinstance(existing, dict):
            receipt = _copy(existing)
        remaining = len(data["deliveries"])
        _save(path, data)
    notification_id = str(receipt.get("notification_id") or "") if receipt else ""
    notification_removed = False
    if notifications is not None and notification_id:
        try:
            if hasattr(notifications, "delete_notification"):
                notification_removed = bool(notifications.delete_notification(notification_id))
        except Exception as exc:  # noqa: BLE001 - cleanup reports the failure
            logger.warning("[DAILY-UPDATE] notification cleanup failed: %s", type(exc).__name__)
    counts = notification_counts(notifications, notification_id) if notifications is not None else {
        "pending_total": None,
        "pending_daily_update": None,
        "latest_receipt_notification_pending": False,
        "error": None,
    }
    return {
        "status": "ok" if receipt is not None else "not_found",
        "day_ist": day_ist,
        "removed": receipt is not None,
        "receipt": receipt,
        "removed_notification_id": notification_id or None,
        "notification_removed": notification_removed,
        "remaining_delivery_rows": remaining,
        "in_app_notifications": counts,
    }
