"""Notification Queue for FRIDAY Proactive Background Monitoring Proactive System.

Buffers proactive discoveries and alerts so FRIDAY can surface them during
conversation turns. Durable notifications live in the ``FRIDAY`` Oracle schema
(``notifications``); the in-memory queue remains the default for short-lived
agent instances. Tests may opt into a throwaway SQLite file by passing an
explicit path.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from friday.core import oracle
from friday.core.exceptions import PersistenceConfigError
from friday.core.logging import get_logger
from friday.core.oracle import ephemeral_backend_allowed

logger = get_logger("observability.notifications")


@dataclass
class ProactiveNotification:
    """Represents a proactive insight or event notification."""

    notification_id: str
    message: str
    category: str = "monitoring"  # e.g., 'monitoring', 'health', 'workflow', 'system'
    severity: str = "info"       # 'info', 'warning', 'critical'
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    delivered: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


class NotificationManager:
    """Thread-safe queue managing proactive notifications."""

    def __init__(self, storage_path: str | None = None) -> None:
        self._queue: list[ProactiveNotification] = []
        self._lock = threading.RLock()
        self._storage: str | None = None
        self._storage_path: str | None = None
        self._persistence_attempted = False
        self._persistence_error: str | None = None
        self._fallback_active = False
        if storage_path:
            self.enable_persistence(storage_path)

    def enable_persistence(self, storage_path: str | None = None) -> None:
        """Enable durable storage and migrate any notifications already queued.

        With no ``storage_path`` the production Oracle table is used. A path is
        accepted only inside a pytest run and selects a throwaway SQLite file.
        """
        with self._lock:
            if storage_path:
                if not ephemeral_backend_allowed():
                    raise PersistenceConfigError(
                        "NotificationManager(storage_path=...) is test-only; call "
                        "enable_persistence() without a path to use Oracle."
                    )
                path = str(storage_path).strip()
                if not path:
                    raise ValueError("storage_path must not be empty")
                if path != ":memory:":
                    Path(path).expanduser().parent.mkdir(parents=True, exist_ok=True)
                self._storage_path = str(Path(path).expanduser()) if path != ":memory:" else path
                self._storage = "sqlite"
                with self._connect() as connection:
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS notifications (
                            notification_id TEXT PRIMARY KEY, message TEXT NOT NULL,
                            category TEXT NOT NULL, severity TEXT NOT NULL,
                            timestamp TEXT NOT NULL, delivered INTEGER NOT NULL DEFAULT 0,
                            metadata_json TEXT NOT NULL DEFAULT '{}'
                        )"""
                    )
                    for item in self._queue:
                        self._insert_sqlite(connection, item)
                    connection.commit()
            else:
                oracle.ensure_schema()
                self._storage = "oracle"
                for item in self._queue:
                    self._insert_oracle(item)
            self._queue.clear()
            self._persistence_attempted = True
            self._persistence_error = None
            self._fallback_active = False

    def enable_persistence_safely(self) -> dict[str, Any]:
        """Try Oracle persistence; if the store is down, keep using memory."""
        with self._lock:
            self._persistence_attempted = True
            try:
                self.enable_persistence()
            except Exception as exc:  # noqa: BLE001 - startup must not die on a store outage
                self._storage = None
                self._storage_path = None
                self._persistence_error = f"{type(exc).__name__}: {str(exc)[:240]}"
                self._fallback_active = True
                logger.warning(
                    "[NOTIFICATIONS] Oracle persistence unavailable; keeping messages in memory (%s)",
                    self._persistence_error,
                )
            return self.persistence_status()

    def persistence_status(self) -> dict[str, Any]:
        """Honest storage state for health, receipts and fallback visibility."""
        with self._lock:
            fallback = bool(self._fallback_active)
            if fallback:
                mode = "memory_fallback"
            elif self._storage == "oracle":
                mode = "oracle"
            elif self._storage == "sqlite":
                mode = "sqlite"
            else:
                mode = "memory"
            return {
                "mode": mode,
                "backend": self._storage or "memory",
                "durable": self._storage == "oracle" and not fallback,
                "fallback_active": fallback,
                "last_storage_error": self._persistence_error,
                "pending_in_memory": len([n for n in self._queue if not n.delivered]),
                "persistence_attempted": self._persistence_attempted,
            }

    def _note_storage_error(self, operation: str, exc: BaseException) -> None:
        self._persistence_error = f"{operation}: {type(exc).__name__}: {str(exc)[:200]}"
        self._fallback_active = True
        logger.warning(
            "[NOTIFICATIONS] Oracle %s failed; notification kept in memory fallback (%s)",
            operation,
            self._persistence_error,
        )

    def _append_memory(self, notif: ProactiveNotification, *, apply_cap: bool = True) -> None:
        self._queue.append(notif)
        if apply_cap and len(self._queue) > 12:
            # drop the OLDEST undelivered items, keep the freshest 12
            delivered = [n for n in self._queue if n.delivered]
            undelivered = [n for n in self._queue if not n.delivered][-12:]
            self._queue = delivered[-12:] + undelivered

    def _connect(self) -> sqlite3.Connection:
        if self._storage_path is None:
            raise RuntimeError("SQLite notification persistence is not enabled")
        return sqlite3.connect(self._storage_path, timeout=5.0)

    @staticmethod
    def _insert_sqlite(connection: sqlite3.Connection, item: ProactiveNotification) -> None:
        connection.execute(
            """INSERT OR IGNORE INTO notifications
               (notification_id, message, category, severity, timestamp, delivered, metadata_json)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (item.notification_id, item.message, item.category, item.severity,
             item.timestamp.isoformat(), int(item.delivered),
             json.dumps(item.metadata, sort_keys=True, default=str)),
        )

    @staticmethod
    def _insert_oracle(item: ProactiveNotification) -> None:
        oracle.execute(
            "MERGE INTO notifications t "
            "USING (SELECT :notification_id AS notification_id FROM DUAL) s "
            "ON (t.notification_id = s.notification_id) "
            "WHEN NOT MATCHED THEN INSERT "
            "(notification_id, message, category, severity, timestamp, delivered, metadata_json) "
            "VALUES (:notification_id, :message, :category, :severity, :timestamp, :delivered, "
            ":metadata_json)",
            {
                "notification_id": item.notification_id,
                "message": item.message,
                "category": item.category,
                "severity": item.severity,
                "timestamp": item.timestamp.isoformat(),
                "delivered": int(item.delivered),
                "metadata_json": json.dumps(item.metadata, sort_keys=True, default=str),
            },
        )

    def post_notification(
        self,
        message: str,
        category: str = "monitoring",
        severity: str = "info",
        metadata: dict[str, Any] | None = None,
        notification_id: str | None = None,
    ) -> str:
        """Enqueue a new proactive notification.

        Queue-storm guard (2026-11-13): same-condition alerts (a CPU pinned
        at ~100% for hours) may legally pass the engine cooldown on restarts;
        the in-memory queue is capped so the backlog can never outgrow the
        summary that presents it.
        """
        notif_id = notification_id or str(uuid.uuid4())
        notif = ProactiveNotification(
            notification_id=notif_id,
            message=message,
            category=category,
            severity=severity,
            metadata=metadata or {},
        )
        with self._lock:
            if self._storage == "oracle":
                try:
                    self._insert_oracle(notif)
                except Exception as exc:  # noqa: BLE001 - never lose a queued message silently
                    self._note_storage_error("post", exc)
                    self._append_memory(notif, apply_cap=False)
            elif self._storage == "sqlite":
                with self._connect() as connection:
                    self._insert_sqlite(connection, notif)
                    connection.commit()
            else:
                self._append_memory(notif)
        logger.info(f"Queued proactive notification [{category}/{severity}]: {message}")
        return notif_id

    def fetch_pending_notifications(self, mark_delivered: bool = True) -> list[ProactiveNotification]:
        """Retrieve all unread proactive notifications, optionally marking them delivered."""
        with self._lock:
            if self._storage == "oracle":
                pending: list[ProactiveNotification] = []
                try:
                    rows = oracle.query_all(
                        "SELECT notification_id, message, category, severity, timestamp, delivered, "
                        "metadata_json FROM notifications WHERE delivered = 0 "
                        "ORDER BY timestamp, notification_id"
                    )
                    pending = [
                        ProactiveNotification(
                            notification_id=row["notification_id"],
                            message=row["message"],
                            category=row["category"],
                            severity=row["severity"],
                            timestamp=datetime.fromisoformat(row["timestamp"]),
                            delivered=bool(row["delivered"]),
                            metadata=json.loads(row["metadata_json"] or "{}"),
                        )
                        for row in rows
                    ]
                    if mark_delivered and pending:
                        for item in pending:
                            oracle.execute(
                                "UPDATE notifications SET delivered = 1 "
                                "WHERE notification_id = :id",
                                {"id": item.notification_id},
                            )
                except Exception as exc:  # noqa: BLE001 - return memory fallback instead
                    self._note_storage_error("fetch", exc)
                    pending = []
                memory_pending = [n for n in self._queue if not n.delivered]
                if memory_pending:
                    seen = {item.notification_id for item in pending}
                    for item in memory_pending:
                        if item.notification_id not in seen:
                            pending.append(item)
                    if mark_delivered:
                        for item in memory_pending:
                            item.delivered = True
                pending.sort(key=lambda item: (item.timestamp, item.notification_id))
                return pending

            if self._storage == "sqlite":
                with self._connect() as connection:
                    rows = connection.execute(
                        "SELECT notification_id, message, category, severity, timestamp, delivered, metadata_json "
                        "FROM notifications WHERE delivered = 0 ORDER BY timestamp, notification_id"
                    ).fetchall()
                    pending = [ProactiveNotification(
                        notification_id=row[0], message=row[1], category=row[2], severity=row[3],
                        timestamp=datetime.fromisoformat(row[4]), delivered=bool(row[5]),
                        metadata=json.loads(row[6] or "{}"),
                    ) for row in rows]
                    if mark_delivered and pending:
                        connection.executemany(
                            "UPDATE notifications SET delivered = 1 WHERE notification_id = ?",
                            [(item.notification_id,) for item in pending],
                        )
                        connection.commit()
                    return pending

            pending = [n for n in self._queue if not n.delivered]
            if mark_delivered:
                for n in pending:
                    n.delivered = True
        return pending

    def pop_notifications_summary(self) -> str | None:
        """Fetch unread notifications and format as conversational lead-in.

        Summary-storm fix (2026-11-13, ZAI Agent 2): a live server measured
        17 near-identical CPU lines burst into one reply (and from there
        straight into long-term memory). The summary is now capped at the
        three most recent pending items; the rest are marked delivered so
        they stop haunting every future answer.
        """
        pending = self.fetch_pending_notifications(mark_delivered=True)
        if not pending:
            return None

        newest_first = list(reversed(pending))
        shown = newest_first[:3]
        if len(shown) == 1:
            return f"I noticed that {shown[0].message} while you were away."

        bullet_lines = [f"- {p.message}" for p in shown]
        summary = "I noticed the following while you were away:\n" + "\n".join(bullet_lines)
        if len(newest_first) > len(shown):
            summary += f"\n(+ {len(newest_first) - len(shown)} older alerts cleared)"
        return summary

    def delete_notification(self, notification_id: str) -> bool:
        """Delete one notification by id without touching other rows."""
        if not notification_id:
            return False
        with self._lock:
            removed = False
            if self._storage == "oracle":
                try:
                    removed = oracle.execute(
                        "DELETE FROM notifications WHERE notification_id = :notification_id",
                        {"notification_id": notification_id},
                    ) > 0
                except Exception as exc:  # noqa: BLE001 - targeted cleanup must report truth
                    self._note_storage_error("delete", exc)
            elif self._storage == "sqlite":
                with self._connect() as connection:
                    cursor = connection.execute(
                        "DELETE FROM notifications WHERE notification_id = ?",
                        (notification_id,),
                    )
                    connection.commit()
                    removed = cursor.rowcount > 0
            before = len(self._queue)
            self._queue = [n for n in self._queue if n.notification_id != notification_id]
            return bool(removed or len(self._queue) != before)

    def clear(self) -> None:
        """Clear all stored notifications."""
        with self._lock:
            self._queue.clear()
            if self._storage == "oracle":
                oracle.execute("DELETE FROM notifications")
            elif self._storage == "sqlite":
                with self._connect() as connection:
                    connection.execute("DELETE FROM notifications")
                    connection.commit()
