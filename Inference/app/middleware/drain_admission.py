"""Review-only process-local admission accounting for ASGI work.

Not mounted in app.main; no HTTP administration endpoint. Detached tasks and
other processes are unknown, so this gate alone can never authorize restart.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Any, Awaitable, Callable


@dataclass(frozen=True)
class DrainSnapshot:
    generation: int
    admission_closed: bool
    active_http: int
    active_websocket: int
    asgi_quiescent: bool
    background_coverage: str = "untracked"
    restart_authorized: bool = False


class DrainAdmissionGate:
    """Atomically close new admission while counting accepted ASGI lifetimes.

    Count from before invoking the inner app until it returns or unwinds,
    including streaming bodies, attached response background work, exceptions
    and cancellation. Lifespan is passed through and detached tasks are not
    accounted for. Never use an idle snapshot as a fleet-wide drain receipt.
    """

    def __init__(self, app: Callable[..., Awaitable[None]]) -> None:
        self.app = app
        self._lock = threading.Lock()
        self._closed = False
        self._generation = 0
        self._active = {"http": 0, "websocket": 0}

    def _snapshot_locked(self) -> DrainSnapshot:
        return DrainSnapshot(
            generation=self._generation,
            admission_closed=self._closed,
            active_http=self._active["http"],
            active_websocket=self._active["websocket"],
            asgi_quiescent=self._closed and not any(self._active.values()),
        )

    def snapshot(self) -> DrainSnapshot:
        with self._lock:
            return self._snapshot_locked()

    def close_admission(self) -> DrainSnapshot:
        with self._lock:
            if not self._closed:
                self._closed = True
                self._generation += 1
            return self._snapshot_locked()

    def reopen_admission(self) -> DrainSnapshot:
        with self._lock:
            if self._closed:
                self._closed = False
                self._generation += 1
            return self._snapshot_locked()

    async def __call__(self, scope: dict[str, Any], receive, send) -> None:
        kind = scope["type"]
        if kind not in self._active:
            await self.app(scope, receive, send)
            return
        with self._lock:
            admitted = not self._closed
            if admitted:
                self._active[kind] += 1
        if not admitted:
            if kind == "http":
                await send({
                    "type": "http.response.start", "status": 503,
                    "headers": [
                        (b"content-type", b"text/plain"),
                        (b"retry-after", b"5"),
                        (b"cache-control", b"no-store"),
                    ],
                })
                await send({"type": "http.response.body", "body": b"Admission closed"})
            else:
                await send({"type": "websocket.close", "code": 1013})
            return
        try:
            await self.app(scope, receive, send)
        finally:
            with self._lock:
                self._active[kind] -= 1
