"""Request-level performance recording for every route.

``PerformanceMonitor`` existed with a 5000-sample latency window, but the only caller of
``record_request`` was the trading-consult service (``app/services/trading_consult_service.py``),
so ``/health`` and the governance snapshot published ``total_requests``/``error_rate_pct``/
``p50..p99`` for a subset of traffic while reading as if they covered the API. Measured on a
process that had served thousands of ``/ask`` requests, the block reported only the handful
of consult calls.

This middleware records each non-monitoring HTTP invocation once when it returns or unwinds,
so latency includes streaming and attached response work; detached tasks remain untracked. It is deliberately tiny and never fails a request:
a metrics bug must not become an outage.
"""

from __future__ import annotations

import time

from starlette.types import ASGIApp, Receive, Scope, Send

from app.utils.memory_guard import memory_guard

#: Preserve the historical monitoring-traffic exclusion from latency/counts.
_EXCLUDED_PREFIXES = (
    "/health",
    "/metrics",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/favicon.ico",
)


class RequestMetricsMiddleware:
    """Track accepted non-monitoring HTTP work until its ASGI invocation unwinds.

    BaseHTTPMiddleware.call_next returns when response headers arrive, not when
    a streaming body or its attached background callbacks have finished. The
    resulting premature idle state could trigger allocator trimming while the
    stream was still active. Cancellation also bypassed its Exception handler.
    Detached tasks are not included; this is not restart/drain authority.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("path", "").startswith(_EXCLUDED_PREFIXES):
            await self.app(scope, receive, send)
            return

        memory_guard.request_started()
        started = time.perf_counter()
        status: int | None = None
        body_complete = False
        returned = False

        async def observe_send(message) -> None:
            nonlocal status, body_complete
            await send(message)
            if message["type"] == "http.response.start":
                status = message["status"]
            elif message["type"] == "http.response.body" and not message.get("more_body", False):
                body_complete = True
            elif message["type"] == "http.response.pathsend":
                body_complete = True

        try:
            await self.app(scope, receive, observe_send)
            returned = True
        finally:
            # No context loss from BaseHTTPMiddleware task bridging. Even
            # cancellation and exceptions after headers must decrement once.
            try:
                self._record(
                    time.perf_counter() - started,
                    success=returned and body_complete and status is not None and status < 500,
                )
            finally:
                memory_guard.request_finished()

    @staticmethod
    def _record(latency_sec: float, *, success: bool) -> None:
        try:
            from app.monitoring import monitor

            monitor.record_request(latency_sec, success=success)
        except Exception:  # noqa: BLE001 - telemetry must never break a response
            pass
