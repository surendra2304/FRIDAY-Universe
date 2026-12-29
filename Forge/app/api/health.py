"""
Health, Readiness, Diagnostics, and Prometheus Metrics Endpoints for Project FORGE.
"""

import asyncio
import re
import logging
import os
import threading
import time
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.integrations.ai_universe_deep import deep_ai_universe
from app.memory.db import db_manager, ping_statement
from app.monitoring.production_monitor import AlertStatus, production_monitor

health_router = APIRouter(tags=["Health & Monitoring"])
_probe_database_original = None
logger = logging.getLogger(__name__)

#: Bounded database probe for /health: a stalled connect answers 503, never hangs.
HEALTH_PROBE_TIMEOUT_SECONDS = float(os.getenv("FORGE_HEALTH_PROBE_TIMEOUT_SECONDS", "2.0"))


#: Cache for /health. The cached state is returned immediately; a probe runs
#: only when the cache is missing or older than this many seconds.
HEALTH_PROBE_CACHE_SECONDS = 15.0
#: Hard bound for one probe, including connect and SELECT 1.
HEALTH_PROBE_WAIT_SECONDS = 2.5
#: A cache older than this is reported as probe_stale even if it was ok.
HEALTH_PROBE_STALE_SECONDS = 60.0

_LAST_PROBE: dict[str, Any] = {
    "state": False,
    "evidence": "no probe yet",
    "checked_at": 0.0,
    "attempt_at": 0.0,
    "last_success_at": 0.0,
    "observed_at": None,
    "detail": "probe_pending",
    "error": "storage_unavailable",
}
#: Throttle for guard-busy warnings: one line per minute while wedged.
_LAST_BUSY_LOG_AT = 0.0
_BUSY_LOG_INTERVAL_SECONDS = 60.0


def _stamp_probe(result: dict[str, Any]) -> dict[str, Any]:
    """Stamp attempt/last-success times without faking freshness.

    checked_at/attempt_at advance on every recorded attempt (including
    guard-busy), while last_success_at moves only on a real success, so
    a wedged probe is visible as busy/stale instead of silently frozen.
    """
    checked = float(result.get("checked_at", 0.0) or 0.0)
    result["attempt_at"] = checked
    if result.get("state"):
        result["last_success_at"] = checked
    else:
        result["last_success_at"] = float(
            _LAST_PROBE.get("last_success_at", 0.0) or 0.0
        )
    return result


def _probe_database_connected(
    now: float | None = None,
) -> tuple[bool, str | None, float]:
    """Single probe truth shared by /health and /status.

    Connected only on a fresh successful probe: stale, guard-busy,
    timeout, pending, and failure states all report False. Returns
    (connected, detail, stale_seconds).
    """
    cached = _LAST_PROBE
    checked_at = float(cached.get("checked_at", 0.0) or 0.0)
    current = time.monotonic() if now is None else now
    age = (current - checked_at) if checked_at else float("inf")
    stale_seconds = 0.0 if not checked_at else max(0.0, age)
    if age > HEALTH_PROBE_STALE_SECONDS:
        return False, "probe_stale", stale_seconds
    detail = cached.get("detail")
    if detail in ("probe_busy", "probe_timeout", "probe_pending"):
        return False, detail, stale_seconds
    return bool(cached.get("state")), detail, stale_seconds


_PROBE_TASK: "asyncio.Task | None" = None


_PROBE_CONNECTION: Any = None
_PROBE_CONNECTION_GUARD = threading.Lock()
_PROBE_WORKER_TASK: "asyncio.Task | None" = None
_CURRENT_PROBE_RUN_ID = 0
_PROBE_ACQUIRE_SKIP_COUNT = 0
_PROBE_SKIP_LOCK = threading.Lock()

_DEAD_CONNECTION_MARKERS = (
    "ora-03113",
    "ora-03135",
    "ora-12537",
    "dpy-4011",
    "dpy-1010",
    "not connected",
)


def _is_dead_connection_error(exc: BaseException) -> bool:
    message = str(getattr(exc, "orig", exc)).lower()
    return any(marker in message for marker in _DEAD_CONNECTION_MARKERS)


def _open_probe_connection(manager: Any) -> Any:
    """Open one dedicated Oracle connection for health probes."""
    try:
        url = manager.get_effective_url()
    except Exception:  # noqa: BLE001 - test doubles may not expose a URL
        url = None
    if not url:
        return None
    if url.lower().startswith("oracle+oracledb_async://"):
        url = "oracle+oracledb://" + url[len("oracle+oracledb_async://"):]
    import oracledb

    from app.memory.oracle_logon_gate import (
        _oracle_connect_params,
        connect_oracle_sync,
    )

    _normalized, params = _oracle_connect_params(url, asynchronous=False)
    params = dict(params)
    params["tcp_connect_timeout"] = 2
    params["retry_count"] = 0
    conn = connect_oracle_sync(
        oracledb.connect,
        params,
        agent="forge",
        total_budget_seconds=HEALTH_PROBE_WAIT_SECONDS,
    )
    logger.info("Forge health probe opened a new Oracle connection")
    return conn


def _close_probe_connection_locked() -> None:
    """Close the dedicated probe connection. Caller must hold the guard.

    TASK-P22-933: _run_probe_sync holds _PROBE_CONNECTION_GUARD (a
    non-reentrant threading.Lock) when it detects a dead connection.
    Calling the guarded wrapper from there deadlocked the probe worker
    forever, so in-guard callers use this locked variant and the locking
    contract stays explicit.
    """
    global _PROBE_CONNECTION
    conn = _PROBE_CONNECTION
    _PROBE_CONNECTION = None
    if conn is not None:
        try:
            conn.close()
        except Exception:  # noqa: BLE001 - best effort
            pass


def _close_probe_connection() -> None:
    """Close the dedicated probe connection, if one is open."""
    with _PROBE_CONNECTION_GUARD:
        _close_probe_connection_locked()


def probe_acquire_skip_count() -> int:
    with _PROBE_SKIP_LOCK:
        return _PROBE_ACQUIRE_SKIP_COUNT


def reset_probe_acquire_skip_count() -> None:
    global _PROBE_ACQUIRE_SKIP_COUNT
    with _PROBE_SKIP_LOCK:
        _PROBE_ACQUIRE_SKIP_COUNT = 0


def _run_probe_sync(manager: Any, run_id: int | None = None) -> None:
    """Run one probe, reusing the dedicated connection when possible.

    The connection is opened once and reused. On a dead-connection error it
    is closed here and reopened by the next probe, never inside this one.
    """
    global _LAST_PROBE, _PROBE_CONNECTION, _CURRENT_PROBE_RUN_ID, _LAST_BUSY_LOG_AT, _PROBE_ACQUIRE_SKIP_COUNT

    acquired = _PROBE_CONNECTION_GUARD.acquire(blocking=False)
    if not acquired:
        # Guard-busy must not freeze the cache silently: a stuck probe
        # thread previously made every later cycle no-op, so checked_at
        # froze and /health reported probe_stale with no busy evidence.
        # Record the busy attempt (advancing attempt time, preserving
        # last_success_at) and log throttled while the guard is held.
        now = time.monotonic()
        if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
            _LAST_PROBE = _stamp_probe(
                {
                    "state": False,
                    "evidence": "SELECT 1 failed (probe_busy)",
                    "checked_at": now,
                    "observed_at": _observed_at(),
                    "detail": "probe_busy",
                    "error": "storage_unavailable",
                }
            )
        if now - _LAST_BUSY_LOG_AT >= _BUSY_LOG_INTERVAL_SECONDS:
            _LAST_BUSY_LOG_AT = now
            logger.warning(
                "Forge liveness database probe busy: previous probe "
                "still holding the connection guard"
            )

    acquired = _PROBE_CONNECTION_GUARD.acquire(blocking=False)
    if not acquired:
        with _PROBE_SKIP_LOCK:
            _PROBE_ACQUIRE_SKIP_COUNT += 1
            _skips = _PROBE_ACQUIRE_SKIP_COUNT
        logger.warning(
            "Forge liveness probe skipped: connection guard busy (skips=%d)",
            _skips,
        )
        return
    try:
        checked_at = time.monotonic()
        observed_at = None
        try:
            observed_at = _observed_at()
        except Exception:  # noqa: BLE001
            observed_at = datetime.now(timezone.utc).isoformat()

        # Test doubles without a URL keep using their async connection.
        try:
            url = manager.get_effective_url()
        except Exception:  # noqa: BLE001
            url = None
        if not url:
            async def _probe() -> bool:
                async with manager.connection() as conn:
                    cursor = await conn.execute(ping_statement(manager))
                    row = await cursor.fetchone()
                    return row is not None and next(iter(row.values()), None) == 1

            loop = asyncio.new_event_loop()
            try:
                asyncio.set_event_loop(loop)
                ok = bool(loop.run_until_complete(_probe()))
            finally:
                loop.close()
            if ok:
                result = {
                    "state": True,
                    "evidence": "SELECT 1 succeeded",
                    "checked_at": time.monotonic(),
                    "observed_at": observed_at,
                    "detail": None,
                    "error": None,
                }
            else:
                result = {
                    "state": False,
                    "evidence": "SELECT 1 failed (False)",
                    "checked_at": time.monotonic(),
                    "observed_at": observed_at,
                    "detail": "DATABASE_UNREACHABLE",
                    "error": "OperationalError",
                }
            if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
                _LAST_PROBE = _stamp_probe(result)
            return

        probe_started = time.monotonic()
        conn = _PROBE_CONNECTION
        if conn is not None:
            # Drop a dead handle before reuse; a broken socket must not make
            # this probe sit until the 2.5 s bound. The next probe reopens.
            try:
                conn.call_timeout = 2000
                conn.ping()
            except Exception:  # noqa: BLE001 - any ping failure means dead
                logger.info("Forge health probe detected a dead connection; reopening")
                _close_probe_connection_locked()
                conn = None
        if conn is None:
            # A refused or stalled logon must not raise out of the probe: the
            # caller would skip the worker and /health would never get a cache.
            try:
                conn = _open_probe_connection(manager)
            except Exception as exc:  # noqa: BLE001 - record and retry next cycle
                error = type(exc).__name__
                logger.warning("Forge liveness database probe failed: %s", error)
                result = {
                    "state": False,
                    "evidence": f"SELECT 1 failed ({error})",
                    "checked_at": time.monotonic(),
                    "observed_at": observed_at,
                    "detail": "DATABASE_UNREACHABLE",
                    "error": error,
                }
                if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
                    _LAST_PROBE = _stamp_probe(result)
                return
            _PROBE_CONNECTION = conn

        try:
            if conn is not None:
                conn.call_timeout = 2000
            with conn.cursor() as cursor:  # type: ignore[union-attr]
                cursor.execute("SELECT 1 FROM DUAL")
                row = cursor.fetchone()
            ok = row is not None and row[0] == 1
            logger.info(
                "Forge health probe timings: total=%.3fs state=%s",
                time.monotonic() - probe_started,
                ok,
            )
            if ok:
                result = {
                    "state": True,
                    "evidence": "SELECT 1 succeeded",
                    "checked_at": time.monotonic(),
                    "observed_at": observed_at,
                    "detail": None,
                    "error": None,
                }
            else:
                result = {
                    "state": False,
                    "evidence": "SELECT 1 failed (False)",
                    "checked_at": time.monotonic(),
                    "observed_at": observed_at,
                    "detail": "DATABASE_UNREACHABLE",
                    "error": "OperationalError",
                }
            if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
                _LAST_PROBE = _stamp_probe(result)
        except Exception as exc:  # noqa: BLE001 - probe failure must not crash /health
            error = type(exc).__name__
            logger.warning("Forge liveness database probe failed: %s", error)
            # Record the failure first so the cache always updates, then
            # close the dead connection; the next probe opens a new one.
            result = {
                "state": False,
                "evidence": f"SELECT 1 failed ({error})",
                "checked_at": time.monotonic(),
                "observed_at": observed_at,
                "detail": "DATABASE_UNREACHABLE",
                "error": error,
            }
            if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
                _LAST_PROBE = _stamp_probe(result)
            _close_probe_connection_locked()
    finally:
        _PROBE_CONNECTION_GUARD.release()


# Backwards-compatible aliases used by earlier tests and callers.
_sync_probe_database = _run_probe_sync
_probe_database_sync = _run_probe_sync
_probe_sync = _run_probe_sync
_sync_probe = _run_probe_sync
_probe_once = _run_probe_sync
_SYNC_PROBE_ORIGINAL = _run_probe_sync

def _sanitize_probe_error(exc: BaseException) -> str:
    """Bounded, secret-free probe error text for logs.

    Redacts DSN userinfo (://user:pass@) and key=value / key: value
    credentials (password=, pwd=, secret=, token=, api_key=, etc.),
    quoted or bare. No traceback is logged by callers.
    """
    msg = re.sub(r"://[^@\s]*@", "://***@", str(exc))
    msg = re.sub(
        r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|"
        r"private[_-]?key|credential|auth)\s*[:=]\s*"
        r"(?:'[^']*'|\"[^\"]*\"|[^\s,;]+)",
        r"\1=***",
        msg,
    )
    return msg[:200]

async def _run_probe() -> None:
    """Run one bounded probe in a worker thread and update the cache."""
    global _LAST_PROBE, _CURRENT_PROBE_RUN_ID
    # Run ids are never reused (Muse 3 NEEDS WORK 8050716331): resetting
    # after a timeout let a late sync thread match a newer run's id.
    _CURRENT_PROBE_RUN_ID = (_CURRENT_PROBE_RUN_ID or 0) + 1
    run_id = _CURRENT_PROBE_RUN_ID
    try:
        _start_checked_at = float(_LAST_PROBE.get("checked_at") or 0.0)
    except (TypeError, ValueError, OverflowError):
        _start_checked_at = 0.0
    if _start_checked_at != _start_checked_at or _start_checked_at in (float("inf"), float("-inf")):
        _start_checked_at = 0.0
    try:
        # No effective Oracle URL (test doubles, sqlite CI): the sync
        # fallback ran the async connection on a new event loop in a
        # thread and raised RuntimeError, leaving checked_at=0 and a
        # false 503 forever (CI run 51650474758). Run the async SELECT
        # directly on this loop, bounded, same path /ready uses.
        try:
            _url = db_manager.get_effective_url()
        except RuntimeError as exc:
            # Real DatabaseManager with no/invalid DSN (CI test-forge,
            # run 51656888951): get_effective_url fails closed, and
            # connection() re-raises the same RuntimeError via
            # _ensure_schema/_get_engine. Record the honest failure
            # once instead of calling into the same raise. Message is
            # logged sanitized (no DSN/secret), no traceback.
            _msg = _sanitize_probe_error(exc)
            logger.warning(
                "Forge liveness database probe failed: RuntimeError: %s", _msg
            )
            if run_id == _CURRENT_PROBE_RUN_ID:
                _LAST_PROBE = _stamp_probe({
                    "state": False,
                    "evidence": "SELECT 1 failed (RuntimeError)",
                    "checked_at": time.monotonic(),
                    "observed_at": _observed_at(),
                    "detail": "DATABASE_UNREACHABLE",
                    "error": "RuntimeError",
                })
            return
        except Exception:  # noqa: BLE001 - test doubles may not expose a URL
            _url = None
        if not _url:
            async def _async_probe() -> bool:
                # Bound enter+query by the probe deadline and detach a
                # hanging connection cleanup: awaiting __aexit__ inside
                # the bound let a stuck cleanup hang /health past it
                # (Muse 3 NEEDS WORK, PR #4873).
                _loop = asyncio.get_running_loop()
                _deadline = _loop.time() + HEALTH_PROBE_WAIT_SECONDS
                _ctx = db_manager.connection()
                _conn = await asyncio.wait_for(
                    _ctx.__aenter__(),
                    timeout=max(0.01, _deadline - _loop.time()),
                )
                try:
                    _cursor = await asyncio.wait_for(
                        _conn.execute(ping_statement(db_manager)),
                        timeout=max(0.01, _deadline - _loop.time()),
                    )
                    _row = await asyncio.wait_for(
                        _cursor.fetchone(),
                        timeout=max(0.01, _deadline - _loop.time()),
                    )
                    return _row is not None and next(iter(_row.values()), None) == 1
                finally:
                    async def _cleanup() -> None:
                        try:
                            await _ctx.__aexit__(None, None, None)
                        except Exception:  # noqa: BLE001 - best effort
                            pass

                    _grace = min(0.5, HEALTH_PROBE_WAIT_SECONDS * 0.2)
                    try:
                        await asyncio.wait_for(
                            asyncio.shield(_cleanup()), timeout=_grace
                        )
                    except (asyncio.TimeoutError, TimeoutError):
                        pass  # cleanup detached; /health stays bounded

            _ok = bool(await _async_probe())
            if run_id == _CURRENT_PROBE_RUN_ID:
                _LAST_PROBE = _stamp_probe({
                    "state": _ok,
                    "evidence": "SELECT 1 succeeded" if _ok else "SELECT 1 failed (False)",
                    "checked_at": time.monotonic(),
                    "observed_at": _observed_at(),
                    "detail": None if _ok else "DATABASE_UNREACHABLE",
                    "error": None if _ok else "OperationalError",
                })
            return
        await asyncio.wait_for(
            asyncio.to_thread(_run_probe_sync, db_manager, run_id),
            timeout=HEALTH_PROBE_WAIT_SECONDS,
        )
    except (asyncio.TimeoutError, TimeoutError):
        logger.warning("Forge liveness database probe timed out")
        # Do not reset the run id: the late sync thread must stay stale.
        # Slice B: never overwrite a newer successful result.
        try:
            _checked = float(_LAST_PROBE.get("checked_at") or 0.0)
        except (TypeError, ValueError, OverflowError):
            _checked = 0.0
        if _checked != _checked or _checked in (float("inf"), float("-inf")):  # NaN/inf
            _checked = 0.0
        if _LAST_PROBE.get("state") is True and _checked > _start_checked_at and _checked > 0.0:
            return
        _LAST_PROBE = _stamp_probe({
            "state": False,
            "evidence": "SELECT 1 failed (TimeoutError)",
            "checked_at": time.monotonic(),
            "observed_at": _observed_at(),
            "detail": "probe_timeout",
            "error": "storage_unavailable",
        })
    except Exception as exc:  # noqa: BLE001 - probe failure must not crash /health
        error = type(exc).__name__
        _msg = _sanitize_probe_error(exc)
        logger.warning(
            "Forge liveness database probe failed: %s: %s", error, _msg
        )
        # Record the failure so the cache always updates; leaving
        # checked_at=0 answers a false 503 probe_stale forever.
        if run_id == _CURRENT_PROBE_RUN_ID:
            _LAST_PROBE = _stamp_probe({
                "state": False,
                "evidence": f"SELECT 1 failed ({error})",
                "checked_at": time.monotonic(),
                "observed_at": _observed_at(),
                "detail": "DATABASE_UNREACHABLE",
                "error": error,
            })


def _ensure_probe_refresh() -> "asyncio.Task | None":
    """Schedule one background probe refresh, sharing it across callers.

    Returns the in-flight task, or None when there is no running event
    loop to schedule on. Concurrent /health calls share a single probe
    instead of stampeding the database.
    """
    global _PROBE_TASK
    if _PROBE_TASK is not None and not _PROBE_TASK.done():
        return _PROBE_TASK
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return None
    _PROBE_TASK = loop.create_task(_run_probe())
    return _PROBE_TASK


def start_probe_worker(manager: Any) -> None:
    """Start the background probe worker, if it is not already running."""
    global _PROBE_WORKER_TASK

    if _PROBE_WORKER_TASK is not None and not _PROBE_WORKER_TASK.done():
        return

    async def _worker() -> None:
        global _PROBE_WORKER_TASK
        try:
            while True:
                try:
                    refresh = _ensure_probe_refresh()
                    if refresh is not None:
                        await asyncio.shield(refresh)
                except Exception as exc:  # noqa: BLE001
                    logger.warning(
                        "Forge health probe worker iteration failed: %s",
                        type(exc).__name__,
                    )
                await asyncio.sleep(HEALTH_PROBE_CACHE_SECONDS)
        except asyncio.CancelledError:
            raise
        finally:
            _PROBE_WORKER_TASK = None

    _PROBE_WORKER_TASK = asyncio.create_task(_worker())


def stop_probe_worker() -> None:
    """Cancel the background probe worker and in-flight refresh."""
    global _PROBE_WORKER_TASK, _PROBE_TASK
    task = _PROBE_WORKER_TASK
    _PROBE_WORKER_TASK = None
    if task is not None and not task.done():
        task.cancel()
    probe_task = _PROBE_TASK
    _PROBE_TASK = None
    if probe_task is not None and not probe_task.done():
        probe_task.cancel()


def _observed_at() -> str:
    """Single source for the instant a probe answered, reused by every evidence field."""
    return datetime.now(timezone.utc).isoformat()


class LivenessResponse(BaseModel):
    status: str = "ok"
    service: str = "forge"
    version: str = "0.1.0"
    uptime_seconds: float
    database_connected: bool
    evidence_class: str = "capability_report"
    observed_at: str = Field(default_factory=_observed_at)
    capabilities: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    retry_after: int | None = None


class ReadinessResponse(BaseModel):
    status: str = "ready"
    service: str = "forge"
    version: str = "0.1.0"
    database_connected: bool = True
    database: str = "connected"
    database_backend: str = "unconfigured"
    workspaces_writable: bool = True
    evidence_class: str = "dependency_readiness"
    observed_at: str = Field(default_factory=_observed_at)


class DiagnosticResponse(BaseModel):
    status: str = "healthy"
    service: str = "forge"
    version: str = "0.1.0"
    environment: str = "development"
    database: dict[str, Any]
    ai_universe: dict[str, Any]
    intelx: dict[str, Any] = Field(default_factory=dict)
    system_metrics: dict[str, Any]
    security_scanner: dict[str, Any] = Field(default_factory=dict)
    # TASK-P22-562: event-loop lag sampler snapshot (wedge visibility).
    event_loop: dict[str, Any] = Field(default_factory=dict)
    alerts: AlertStatus


@health_router.api_route(
    "/health", methods=["GET", "HEAD"], response_model=LivenessResponse, summary="Liveness Probe"
)
async def health_liveness(response: Response = None):
    """Report process liveness and a cached database connectivity check.

    The database probe never runs on the event loop: it runs in a worker
    thread with its own short timeouts. /health returns the cached result
    immediately and starts a refresh in the background when the cache is
    stale, so a slow database cannot make /health slow.
    """
    global _PROBE_TASK
    settings = get_settings()
    # Compute uptime directly from the process start time. get_system_metrics()
    # does disk I/O (shutil.disk_usage on the workspaces path), which can stall
    # this request for seconds on a busy host; /health must not depend on it.
    _uptime_seconds = round(time.time() - production_monitor.start_time, 1)
    # If the database never accepted a logon at startup, report honestly and
    # fast: storage_unavailable with retry_after 2, never a fake ok. The
    # background retry loop (started in lifespan) will flip db_available
    # once the database accepts a logon.
    if not getattr(db_manager, "db_available", True):
        if response is not None:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return LivenessResponse(
            status="degraded",
            service="forge",
            version=settings.app_version,
            uptime_seconds=_uptime_seconds,
            database_connected=False,
            evidence_class="capability_report",
            observed_at=_observed_at(),
            capabilities={
                "database": {
                    "state": "unavailable",
                    "evidence": "database unavailable at startup; retrying in background",
                    "checked_at": _observed_at(),
                    "detail": "storage_unavailable",
                    "stale_seconds": 0.0,
                },
            },
            error="storage_unavailable",
            retry_after=2,
        )

    # Cold start: no probe has ever completed (checked_at == 0). The
    # background worker only runs under the app lifespan, so a process
    # serving requests without it -- or the first request racing worker
    # startup -- would answer a false 503 probe_stale forever, even with
    # a healthy database. Run one bounded probe (HEALTH_PROBE_WAIT_SECONDS)
    # and answer from its real result instead: 200 only if the database
    # actually answered, an honest 503 if it did not.
    if not float(_LAST_PROBE.get("checked_at", 0.0) or 0.0):
        refresh = _ensure_probe_refresh()
        if refresh is not None:
            # Shield the shared probe: cancelling one cold caller must
            # not cancel the probe for every other caller (Muse 3
            # NEEDS WORK, PR #4873).
            await asyncio.shield(refresh)
    else:
        # Warm cache: refresh in the background once it is older than the
        # cache window, as documented above; this request still answers
        # immediately from the cache.
        _age = time.monotonic() - float(_LAST_PROBE.get("checked_at", 0.0) or 0.0)
        if _age > HEALTH_PROBE_CACHE_SECONDS:
            _ensure_probe_refresh()

    now = time.monotonic()
    cached = _LAST_PROBE
    db_ok, detail, stale_seconds = _probe_database_connected(now)
    if detail == "probe_stale":
        error = "storage_unavailable"
    else:
        error = cached.get("error")
    retry_after = 2 if not db_ok else None

    observed = cached.get("observed_at") or _observed_at()
    capabilities = {
        "database": {
            "state": "ok" if db_ok else "unavailable",
            "evidence": cached.get("evidence") or ("SELECT 1 succeeded" if db_ok else "SELECT 1 failed"),
            "checked_at": observed,
            **({"detail": detail} if detail else {}),
            "stale_seconds": round(stale_seconds, 3),
            **(
                {
                    "last_success_age_seconds": round(
                        max(
                            0.0,
                            now
                            - float(cached.get("last_success_at", 0.0) or 0.0),
                        ),
                        3,
                    )
                }
                if float(cached.get("last_success_at", 0.0) or 0.0)
                else {}
            ),
        },
    }
    if response is not None and not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return LivenessResponse(
        status="ok" if db_ok else "degraded",
        service="forge",
        version=settings.app_version,
        uptime_seconds=_uptime_seconds,
        database_connected=db_ok,
        evidence_class="capability_report",
        observed_at=observed,
        capabilities=capabilities,
        error=error,
        retry_after=2 if not db_ok else None,
    )


@health_router.api_route(
    "/health/ready",
    methods=["GET", "HEAD"],
    response_model=ReadinessResponse,
    summary="Readiness Probe",
)
@health_router.api_route(
    "/ready",
    methods=["GET", "HEAD"],
    response_model=ReadinessResponse,
    summary="Readiness Probe Alias",
    include_in_schema=False,
)
async def health_readiness():
    """Readiness probe checking database connectivity and workspace filesystem write access."""
    db_ok = False
    ws_ok = False

    try:
        async with db_manager.connection() as conn:
            cursor = await conn.execute(ping_statement(db_manager))
            row = await cursor.fetchone()
            db_ok = row is not None and next(iter(row.values()), None) == 1
    except Exception as exc:  # noqa: BLE001 - record type only, no traceback
        logger.warning("Forge readiness database probe failed: %s", type(exc).__name__)
        db_ok = False

    settings = get_settings()
    try:
        ws_dir = (
            settings.base_dir / settings.workspaces_dir
            if not settings.workspaces_dir.is_absolute()
            else settings.workspaces_dir
        )
        ws_dir.mkdir(parents=True, exist_ok=True)
        test_file = ws_dir / ".write_test"
        test_file.write_text("ok", encoding="utf-8")
        test_file.unlink(missing_ok=True)
        ws_ok = True
    except Exception:
        logger.warning("Forge readiness workspace probe failed for %s", settings.workspaces_dir, exc_info=True)
        ws_ok = False

    # Read database backend from the SQLAlchemy engine (via DatabaseManager)
    db_backend = getattr(db_manager, "dialect_name", "unconfigured")
    if not db_backend or db_backend == "unconfigured":
        engine = getattr(db_manager, "_async_engine", None)
        if engine is not None and hasattr(engine, "dialect"):
            db_backend = str(getattr(engine.dialect, "name", "unconfigured"))
        else:
            url = getattr(db_manager, "get_effective_url", lambda: "")()
            db_backend_lower = url.lower()
            if "oracle" in db_backend_lower:
                db_backend = "oracle"
            elif "postgresql" in db_backend_lower or "+asyncpg" in db_backend_lower:
                db_backend = "postgresql"
            else:
                db_backend = "sqlite"

    if not db_ok or not ws_ok:
        observed_at = _observed_at()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "not_ready",
                "service": "forge",
                "database_connected": db_ok,
                "database": "connected" if db_ok else "unavailable",
                "database_backend": db_backend,
                "workspaces_writable": ws_ok,
                "evidence_class": "dependency_readiness",
                "observed_at": observed_at,
            },
        )

    # Keep production readiness semantics: non-Oracle backend in production = 503
    is_prod = getattr(settings, "APP_ENV", "development").lower() == "production"
    if is_prod and db_backend != "oracle" and (db_ok and ws_ok):
        observed_at = _observed_at()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "not_ready",
                "service": "forge",
                "database_connected": db_ok,
                "database": "connected" if db_ok else "unavailable",
                "database_backend": db_backend,
                "workspaces_writable": ws_ok,
                "evidence_class": "dependency_readiness",
                "observed_at": observed_at,
                "message": f"Production requires Oracle backend; got {db_backend}",
            },
        )

    return ReadinessResponse(
        status="ready",
        service="forge",
        version=settings.app_version,
        database_connected=db_ok,
        database="connected" if db_ok else "unavailable",
        database_backend=db_backend,
        workspaces_writable=ws_ok,
        observed_at=_observed_at(),
    )


@health_router.get(
    "/health/detailed", response_model=DiagnosticResponse, summary="Detailed Diagnostics"
)
@health_router.get(
    "/status", response_model=DiagnosticResponse, summary="Detailed Diagnostics Alias", include_in_schema=False
)
async def health_detailed():
    """Comprehensive diagnostic diagnostics across storage, AI-Universe, and system resources."""
    settings = get_settings()

    # DB Health & Latency. database.connected derives from the same
    # probe truth as /health (fresh success only); the task count is a
    # separate bounded read and its failure must not flip connected to
    # a false negative while the probe is succeeding, nor fake a count.
    db_start = time.time()
    db_ok, db_detail, db_stale_seconds = _probe_database_connected()
    task_count = 0
    task_count_known = False
    try:
        async def _count_tasks() -> int:
            async with db_manager.connection() as conn:
                cursor = await conn.execute("SELECT COUNT(*) FROM tasks")
                row = await cursor.fetchone()
                return int(row[0]) if row else 0

        task_count = await asyncio.wait_for(
            _count_tasks(), timeout=HEALTH_PROBE_WAIT_SECONDS
        )
        task_count_known = True
    except Exception as exc:  # noqa: BLE001 - type only, no DSN/secret
        logger.warning(
            "Forge status task-count read failed: %s", type(exc).__name__
        )
        task_count = 0
    db_latency_ms = round((time.time() - db_start) * 1000.0, 2)

    # AI-Universe Health
    aiu_ok = deep_ai_universe.check_health()

    sys_m = production_monitor.get_system_metrics()
    alerts = production_monitor.check_alerts()

    # TASK-P22-562: loop-lag visibility. The sampler starts lazily on the
    # first detailed read (idempotent); a wedged loop now shows up as
    # wedge_events/p95 drift here instead of only as /health timeouts.
    from app.monitoring.loop_lag import loop_lag_sampler

    loop_lag_sampler.ensure_started()
    event_loop = loop_lag_sampler.snapshot()

    overall_status = "healthy"
    if alerts.has_active_alerts:
        overall_status = "degraded"
    if not db_ok:
        overall_status = "unhealthy"

    from app.verification.security_scanner import CVE_VULNERABILITY_DB

    return DiagnosticResponse(
        status=overall_status,
        service="forge",
        version=settings.app_version,
        environment=settings.env,
        database={
            "connected": db_ok,
            "detail": db_detail,
            "stale_seconds": round(db_stale_seconds, 3),
            "latency_ms": db_latency_ms,
            "total_tasks_recorded": task_count,
            "task_count_known": task_count_known,
        },
        ai_universe={
            "healthy": aiu_ok,
            "url": settings.ai_universe_url,
        },
        intelx={
            "url": getattr(settings, "intelx_url", "http://localhost:8002"),
            "research_queries_total": production_monitor.intelx_research_queries_total,
            "research_informed_builds_total": production_monitor.research_informed_builds_total,
        },
        system_metrics=sys_m,
        event_loop=event_loop,
        security_scanner={
            "active": True,
            "cve_database_entries": len(CVE_VULNERABILITY_DB),
            "scans_total": production_monitor.security_scans_total,
            "scans_passed": production_monitor.security_scans_passed,
            "scans_blocked": production_monitor.security_scans_blocked,
            "findings_detected_total": production_monitor.security_findings_total,
        },
        alerts=alerts,
    )


@health_router.get("/metrics", summary="Prometheus Metrics Exporter")
async def get_metrics():
    """Expose Prometheus-compatible metrics for scraping."""
    metrics_text = production_monitor.export_prometheus_metrics()
    return Response(content=metrics_text, media_type="text/plain; version=0.0.4")
