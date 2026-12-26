"""Review-only process-local admission accounting for ASGI work.

Not mounted in app.main; no HTTP administration endpoint. The mutation guard
requires an exact instance and generation but is NOT caller authentication.
Known detached origins remain partial; no restart can be authorized here.
"""
from __future__ import annotations

import os
import threading
import uuid
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Literal

from app.utils.detached_work import DetachedWorkTracker


@dataclass(frozen=True)
class DrainSnapshot:
    process_instance: str
    generation: int
    admission_closed: bool
    active_http: int
    active_websocket: int
    asgi_quiescent: bool
    background_coverage: str = "untracked"
    detached_retained_active: int | None = None
    detached_overflow_active: int | None = None
    detached_overflow_seen: bool | None = None
    restart_authorized: bool = False


@dataclass(frozen=True)
class AdmissionTransition:
    applied: bool
    reason: Literal["applied", "unchanged", "instance_mismatch", "generation_mismatch", "invalid_request"]
    snapshot: DrainSnapshot


class DrainAdmissionGate:
    """Atomically close new admission while counting accepted ASGI lifetimes.

    Count from before invoking the inner app until it returns or unwinds,
    including streaming bodies, attached response background work, exceptions
    and cancellation. Lifespan is passed through; injected detached tracking
    covers only known origins. Never use an idle snapshot as a fleet-wide drain receipt.
    """

    def __init__(
        self, app: Callable[..., Awaitable[None]], *,
        detached_tracker: DetachedWorkTracker | None = None,
    ) -> None:
        self.app = app
        self._instance_nonce = uuid.uuid4().hex  # incarnation identifier, NOT an auth token
        self._detached_tracker = detached_tracker
        self._lock = threading.Lock()
        self._closed = False
        self._generation = 0
        self._active = {"http": 0, "websocket": 0}

    def _process_instance(self) -> str:
        # PID distinguishes inherited gate state across fork; nonce distinguishes
        # independent gate incarnations even if a PID is reused.
        return f"{os.getpid()}:{self._instance_nonce}"

    def _snapshot_locked(self) -> DrainSnapshot:
        coverage = "untracked"
        retained = overflow = overflow_seen = None
        if self._detached_tracker is not None:
            try:
                detached = self._detached_tracker.snapshot()
                coverage = detached.background_coverage
                retained = detached.retained_active
                overflow = detached.overflow_active
                overflow_seen = detached.overflow_seen
            except Exception:
                # A telemetry failure must not hide the actual admission state.
                # This is unknown coverage rather than a fabricated zero.
                coverage = "unavailable"
                retained = overflow = overflow_seen = None
        return DrainSnapshot(
            process_instance=self._process_instance(),
            generation=self._generation,
            admission_closed=self._closed,
            active_http=self._active["http"],
            active_websocket=self._active["websocket"],
            asgi_quiescent=self._closed and not any(self._active.values()),
            background_coverage=coverage,
            detached_retained_active=retained,
            detached_overflow_active=overflow,
            detached_overflow_seen=overflow_seen,
        )

    def snapshot(self) -> DrainSnapshot:
        with self._lock:
            return self._snapshot_locked()

    def compare_and_set_admission(
        self, *, expected_instance: str, expected_generation: int, closed: bool,
    ) -> AdmissionTransition:
        """Pure internal CAS; a future operator transport must authenticate separately.

        A stale resume from an earlier drain or a replaced process cannot
        reopen current admission. Repeated requests with a current generation
        and already-matching state are harmless no-ops. No unconditional
        mutation method is exported.
        """
        with self._lock:
            if (
                type(expected_instance) is not str
                or type(expected_generation) is not int
                or expected_generation < 0
                or type(closed) is not bool
            ):
                return AdmissionTransition(False, "invalid_request", self._snapshot_locked())
            if expected_instance != self._process_instance():
                return AdmissionTransition(False, "instance_mismatch", self._snapshot_locked())
            if expected_generation != self._generation:
                return AdmissionTransition(False, "generation_mismatch", self._snapshot_locked())
            if closed == self._closed:
                return AdmissionTransition(False, "unchanged", self._snapshot_locked())
            self._closed = closed
            self._generation += 1
            return AdmissionTransition(True, "applied", self._snapshot_locked())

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
