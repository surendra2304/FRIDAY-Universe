"""Process-local work receipts: counts only, no payloads or identities."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import threading

BACKGROUND = ("consolidation", "tombstone", "horizon", "shutdown_wiki")
LIFECYCLE = ("starting", "running", "stopping", "stopped")


class MaintenanceActivity:
    def __init__(self):
        self._lock = threading.Lock()
        self._http = {"read": 0, "write_capable": 0, "websocket": 0}
        self._background = {name: 0 for name in BACKGROUND}
        self._configured = {name: None for name in BACKGROUND}
        self._lifecycle = "starting"
        self._cancelled = 0

    def set_lifecycle(self, state: str) -> None:
        if state not in LIFECYCLE:
            raise ValueError("Invalid lifecycle state")
        with self._lock:
            self._lifecycle = state

    def configure_background(self, name: str, enabled: bool) -> None:
        with self._lock:
            self._configured[name] = bool(enabled)

    @contextmanager
    def background(self, name: str):
        with self._lock:
            self._background[name] += 1
        try:
            yield
        finally:
            with self._lock:
                self._background[name] -= 1

    def request_started(self, kind: str) -> None:
        with self._lock:
            self._http[kind] += 1

    def request_finished(self, kind: str, *, cancelled: bool = False) -> None:
        with self._lock:
            self._http[kind] -= 1
            if cancelled:
                # A disconnect may leave detached sync work. We cannot prove
                # its completion just by losing the request; never call it idle.
                self._cancelled += 1

    def snapshot(self) -> dict:
        with self._lock:
            http = self._http.copy()
            background = {
                name: {
                    "configured": self._configured[name],
                    "active": self._background[name],
                    "state": "active" if self._background[name] else (
                        "unknown" if self._configured[name] is None else
                        "configured_no_active_pass_observed" if self._configured[name] else "disabled"
                    ),
                }
                for name in BACKGROUND
            }
            total = sum(http.values()) + sum(self._background.values())
            lifecycle = self._lifecycle
            cancellations = self._cancelled
        # A zero snapshot is NOT a drain, not a lease, not an all-process
        # verdict, and cannot account for detached jobs or independent DB writers.
        return {
            "status": "busy" if total else "unknown",
            "quiescent": False if total else None,
            "safe_to_restart": False,
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "scope": "single_process_observation",
            "lifecycle": lifecycle,
            "active_http": http,
            "background_workers": background,
            "tracked_active_total": total,
            "cancelled_http_observed": cancellations,
            "coverage": {
                "http": "ASGI request lifetime; method classes, not proof of read-only DB access",
                "background": "named local worker passes and shutdown compile only",
                "untracked": "detached tasks, other processes and independent database writers are not observed",
                "drain": "not_implemented",
            },
        }


maintenance_activity = MaintenanceActivity()
