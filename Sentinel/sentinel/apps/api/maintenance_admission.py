"""Review-only process-local maintenance admission.

Not mounted by default. This is not a fleet-wide drain, background-task
census, or authorization to restart. A separately reviewed operator ingress
and explicit backend/worker admission guarantees are still required.
"""
from __future__ import annotations

import asyncio
import threading
import time
from typing import Literal

from starlette.responses import JSONResponse


class MaintenanceAdmission:
    """Atomically close foreground admission without cancelling admitted work."""

    def __init__(self):
        self._lock = threading.Lock()
        self._open = True
        self._generation = 0
        self._active: dict[object, Literal["http", "websocket"]] = {}

    def admit(self, kind: Literal["http", "websocket"]) -> object | None:
        if kind not in ("http", "websocket"):
            raise ValueError("Unsupported admission kind")
        with self._lock:
            if not self._open:
                return None
            token = object()
            self._active[token] = kind
            return token

    def release(self, token: object) -> None:
        with self._lock:
            if token not in self._active:
                raise ValueError("Unknown or already released admission")
            del self._active[token]

    def close_admission(self) -> int:
        """Internal only: caller authority is not established by this method."""
        with self._lock:
            if self._open:
                self._open = False
                self._generation += 1
            return self._generation

    def reopen_admission(self, *, expected_generation: int) -> bool:
        """Invalidate any old closed-generation evidence on rollback/reopen."""
        with self._lock:
            if self._open or expected_generation != self._generation:
                return False
            self._open = True
            self._generation += 1
            return True

    def receipt(self) -> dict:
        with self._lock:
            http = sum(kind == "http" for kind in self._active.values())
            websocket = len(self._active) - http
            return {
                "scope": "process_local_foreground_only",
                "generation": self._generation,
                "admission_open": self._open,
                "active_http": http,
                "active_websocket": websocket,
                "local_foreground_quiescent": not self._open and not self._active,
                "background_work_verified": False,
                "fleet_quiescent": False,
                "maintenance_authorized": False,
            }

    async def wait_local_quiescent(self, *, generation: int, timeout: float) -> dict:
        if timeout < 0:
            raise ValueError("Timeout must be nonnegative")
        deadline = time.monotonic() + timeout
        while True:
            result = self.receipt()
            if result["generation"] != generation or result["admission_open"]:
                return {**result, "wait_result": "generation_invalidated"}
            if result["local_foreground_quiescent"]:
                return {**result, "wait_result": "local_foreground_only"}
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return {**result, "wait_result": "timeout"}
            await asyncio.sleep(min(0.05, remaining))


class MaintenanceAdmissionMiddleware:
    """Optional ASGI wrapper. No health exception, cancellation or auto-reopen."""

    def __init__(self, app, *, gate: MaintenanceAdmission):
        self.app = app
        self.gate = gate

    async def __call__(self, scope, receive, send):
        kind = scope.get("type")
        if kind not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        token = self.gate.admit(kind)
        if token is None:
            if kind == "websocket":
                await send({"type": "websocket.close", "code": 1013})
            else:
                response = JSONResponse(
                    {"error": "maintenance_admission_closed"},
                    status_code=503,
                )
                await response(scope, receive, send)
            return
        try:
            await self.app(scope, receive, send)
        finally:
            self.gate.release(token)
