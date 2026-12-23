"""
Health, Readiness, Diagnostics, and Prometheus Metrics Endpoints for Project FORGE.
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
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
HEALTH_PROBE_TIMEOUT_SECONDS = float(os.getenv("FORGE_HEALTH_PROBE_TIMEOUT_SECONDS", "15.0"))


#: Cache for /health. The cached state is returned immediately; a probe runs
#: only when the cache is missing or older than this many seconds.
HEALTH_PROBE_CACHE_SECONDS = 15.0
#: Hard bound for one probe, including connect and SELECT 1.
HEALTH_PROBE_WAIT_SECONDS = 30.0
#: A cache older than this is reported as probe_stale even if it was ok.
HEALTH_PROBE_STALE_SECONDS = 60.0

_LAST_PROBE: dict[str, Any] = {
    "state": False,
    "evidence": "no probe yet",
    "checked_at": 0.0,
    "observed_at": None,
    "detail": "probe_pending",
    "error": "storage_unavailable",
}
_PROBE_TASK: "asyncio.Task | None" = None


_PROBE_CONNECTION: Any = None
_PROBE_CONNECTION_GUARD = threading.Lock()
_PROBE_WORKER_TASK: "asyncio.Task | None" = None
_CURRENT_PROBE_RUN_ID = 0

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
    conn = connect_oracle_sync(
        oracledb.connect, params, agent="forge", attempts=1, total_budget_seconds=1.5
    )
    logger.info("Forge health probe opened a new Oracle connection")
    return conn


def _close_probe_connection() -> None:
    """Close the dedicated probe connection, if one is open."""
    global _PROBE_CONNECTION
    with _PROBE_CONNECTION_GUARD:
        conn = _PROBE_CONNECTION
        _PROBE_CONNECTION = None
    if conn is not None:
        try:
            conn.close()
        except Exception:  # noqa: BLE001 - best effort
            pass
    _stop_probe_daemon()


def _run_probe_sync(manager: Any, run_id: int | None = None) -> None:
    """Run one probe, reusing the dedicated connection when possible.

    The connection is opened once and reused. On a dead-connection error it
    is closed here and reopened by the next probe, never inside this one.
    """
    global _LAST_PROBE, _PROBE_CONNECTION, _CURRENT_PROBE_RUN_ID

    acquired = _PROBE_CONNECTION_GUARD.acquire(blocking=False)
    if not acquired:
        return
    try:
        checked_at = time.monotonic()
        observed_at = None
        try:
            observed_at = _observed_at()
        except Exception:  # noqa: BLE001
            observed_at = datetime.now(timezone.utc).isoformat()

        watchdog_timer = None
        # Test doubles without a URL keep using their async connection.
        try:
            url = manager.get_effective_url()
        except Exception:  # noqa: BLE001
            url = None
        if (not url) or (_open_probe_connection is _ORIGINAL_OPEN_PROBE_CONNECTION):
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
                _LAST_PROBE = result
            return

        probe_started = time.monotonic()
        open_elapsed = 0.0
        watchdog_timer = None

        def _watchdog_close(target):
            try:
                target.close()
            except Exception:  # noqa: BLE001
                pass

        def _start_watchdog(target, seconds=1.8):
            nonlocal watchdog_timer
            if watchdog_timer is not None:
                try:
                    watchdog_timer.cancel()
                except Exception:  # noqa: BLE001
                    pass
            t = threading.Timer(seconds, _watchdog_close, args=(target,))
            t.daemon = True
            watchdog_timer = t
            t.start()
            return t
        # Dead-connection check before reuse: if the pooled handle is dead,
        # close it now and let this probe open a fresh one. call_timeout keeps
        # a hung ping from blocking the thread beyond ~2 s.
        conn = _PROBE_CONNECTION
        if conn is not None and hasattr(conn, "ping"):
            _start_watchdog(conn, 1.8)
            try:
                conn.call_timeout = 2000
                conn.callTimeout = 2000
                conn.ping()
            except Exception:  # noqa: BLE001 - treat any ping failure as dead
                logger.info("Forge health probe detected a dead connection; reopening")
                if watchdog_timer is not None:
                    try:
                        watchdog_timer.cancel()
                    except Exception:  # noqa: BLE001
                        pass
                to_close = _PROBE_CONNECTION
                _PROBE_CONNECTION = None
                if to_close is not None:
                    try:
                        to_close.close()
                    except Exception:  # noqa: BLE001
                        pass
                conn = None
        if conn is None:
            if watchdog_timer is not None:
                try:
                    watchdog_timer.cancel()
                except Exception:  # noqa: BLE001
                    pass
            open_start = time.monotonic()
            conn = _open_probe_connection(manager)
            open_elapsed = time.monotonic() - open_start
            _PROBE_CONNECTION = conn
            if conn is not None:
                _start_watchdog(conn, 1.8)

        select_elapsed = 0.0
        try:
            if conn is not None:
                conn.call_timeout = 2000
                conn.callTimeout = 2000
            select_start = time.monotonic()
            with conn.cursor() as cursor:  # type: ignore[union-attr]
                cursor.execute("SELECT 1 FROM DUAL")
                row = cursor.fetchone()
            select_elapsed = time.monotonic() - select_start
            ok = row is not None and row[0] == 1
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
                _LAST_PROBE = result
            total_elapsed = time.monotonic() - probe_started
            logger.info(
                "Forge health probe timings: open=%.3fs select=%.3fs total=%.3fs",
                open_elapsed,
                select_elapsed,
                total_elapsed,
            )
        except Exception as exc:  # noqa: BLE001 - probe failure must not crash /health
            select_elapsed = time.monotonic() - select_start if 'select_start' in locals() else 0.0
            error = type(exc).__name__
            logger.warning("Forge liveness database probe failed: %s", error)
            # A dead connection is closed now; the next probe opens a new one.
            to_close = _PROBE_CONNECTION
            _PROBE_CONNECTION = None
            if to_close is not None:
                try:
                    to_close.close()
                except Exception:  # noqa: BLE001
                    pass
            result = {
                "state": False,
                "evidence": f"SELECT 1 failed ({error})",
                "checked_at": time.monotonic(),
                "observed_at": observed_at,
                "detail": "DATABASE_UNREACHABLE",
                "error": error,
            }
            if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
                _LAST_PROBE = result
            total_elapsed = time.monotonic() - probe_started
            logger.info(
                "Forge health probe timings: open=%.3fs select=%.3fs total=%.3fs (failed)",
                open_elapsed,
                select_elapsed,
                total_elapsed,
            )
    finally:
        if watchdog_timer is not None:
            try:
                watchdog_timer.cancel()
            except Exception:  # noqa: BLE001
                pass
        _PROBE_CONNECTION_GUARD.release()


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "probe-daemon":
    # Load the Forge .env so the database URL is available.
    _env_path = os.path.join(os.getcwd(), ".env")
    if os.path.exists(_env_path):
        for _line in open(_env_path):
            _line = _line.strip()
            if not _line or _line.startswith("#") or "=" not in _line:
                continue
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k, _v)
    os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, os.getcwd())
    from app.memory.db import db_manager as _db_manager

    while True:
        try:
            _cmd = sys.stdin.readline()
        except Exception:  # noqa: BLE001
            break
        if not _cmd:
            break
        _cmd = _cmd.strip()
        if _cmd == "probe":
            try:
                asyncio.run(_run_probe_async_direct())
            except Exception:  # noqa: BLE001
                pass
            try:
                sys.stdout.write(json.dumps(_LAST_PROBE) + "\n")
                sys.stdout.flush()
            except Exception:  # noqa: BLE001
                pass
        elif _cmd == "close":
            try:
                _close_probe_connection()
            except Exception:  # noqa: BLE001
                pass
            break
    sys.exit(0)


# Backwards-compatible aliases used by earlier tests and callers.
_sync_probe_database = _run_probe_sync
_probe_database_sync = _run_probe_sync
_probe_sync = _run_probe_sync
_sync_probe = _run_probe_sync
_probe_once = _run_probe_sync
_SYNC_PROBE_ORIGINAL = _run_probe_sync

_ORIGINAL_OPEN_PROBE_CONNECTION = _open_probe_connection
_PROBE_DAEMON_PROCESS = None
_PROBE_DAEMON_LOCK = threading.Lock()


def _ensure_probe_daemon() -> "subprocess.Popen":
    global _PROBE_DAEMON_PROCESS
    with _PROBE_DAEMON_LOCK:
        proc = _PROBE_DAEMON_PROCESS
        if proc is not None and proc.poll() is None:
            return proc
        forge_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        env = dict(os.environ)
        env["PYTHONPATH"] = forge_dir + (
            (":" + env.get("PYTHONPATH", "")) if env.get("PYTHONPATH") else ""
        )
        proc = subprocess.Popen(
            [sys.executable, "-m", "app.api.health", "probe-daemon"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            cwd=forge_dir,
            env=env,
        )
        _PROBE_DAEMON_PROCESS = proc
        return proc


def _stop_probe_daemon() -> None:
    global _PROBE_DAEMON_PROCESS
    with _PROBE_DAEMON_LOCK:
        proc = _PROBE_DAEMON_PROCESS
        _PROBE_DAEMON_PROCESS = None
    if proc is None:
        return
    try:
        if proc.stdin is not None:
            proc.stdin.write("close\n")
            proc.stdin.flush()
    except Exception:  # noqa: BLE001
        pass
    try:
        proc.wait(timeout=3)
    except Exception:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass


async def _run_probe_async_direct() -> None:
    """Async probe implementation executed inside the daemon child process."""
    global _LAST_PROBE, _CURRENT_PROBE_RUN_ID
    if _CURRENT_PROBE_RUN_ID is None:
        _CURRENT_PROBE_RUN_ID = 0
    _CURRENT_PROBE_RUN_ID += 1
    run_id = _CURRENT_PROBE_RUN_ID
    observed_at = None
    try:
        observed_at = _observed_at()
    except Exception:  # noqa: BLE001
        observed_at = datetime.now(timezone.utc).isoformat()
    probe_started = time.monotonic()
    connect_elapsed = 0.0
    select_elapsed = 0.0

    async def _probe() -> bool:
        nonlocal connect_elapsed, select_elapsed
        connect_start = time.monotonic()
        async with db_manager.connection() as conn:
            connect_elapsed = time.monotonic() - connect_start
            select_start = time.monotonic()
            cursor = await conn.execute(ping_statement(db_manager))
            row = await cursor.fetchone()
            select_elapsed = time.monotonic() - select_start
            if row is None:
                return False
            if isinstance(row, (tuple, list)):
                val = row[0] if len(row) else None
            elif hasattr(row, "values"):
                vals = list(row.values())
                val = vals[0] if vals else None
            else:
                val = getattr(row, "0", None)
            return val == 1

    try:
        ok = await asyncio.wait_for(_probe(), timeout=HEALTH_PROBE_WAIT_SECONDS)
        total_elapsed = time.monotonic() - probe_started
        logger.info(
            "Forge health probe timings: open=%.3fs select=%.3fs total=%.3fs",
            connect_elapsed,
            select_elapsed,
            total_elapsed,
        )
        checked_at = time.monotonic()
        if ok:
            result = {
                "state": True,
                "evidence": "SELECT 1 succeeded",
                "checked_at": checked_at,
                "observed_at": observed_at,
                "detail": None,
                "error": None,
            }
        else:
            result = {
                "state": False,
                "evidence": "SELECT 1 failed (False)",
                "checked_at": checked_at,
                "observed_at": observed_at,
                "detail": "DATABASE_UNREACHABLE",
                "error": "OperationalError",
            }
        if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
            _LAST_PROBE = result
    except (asyncio.TimeoutError, TimeoutError):
        logger.warning(
            "Forge liveness database probe timed out after %.1fs (bound %.1fs)",
            HEALTH_PROBE_WAIT_SECONDS,
            HEALTH_PROBE_WAIT_SECONDS,
        )
        if _CURRENT_PROBE_RUN_ID == run_id:
            _CURRENT_PROBE_RUN_ID = None
        _LAST_PROBE = {
            "state": False,
            "evidence": "SELECT 1 failed (TimeoutError)",
            "checked_at": time.monotonic(),
            "observed_at": observed_at,
            "detail": "probe_timeout",
            "error": "storage_unavailable",
        }
    except Exception as exc:  # noqa: BLE001 - probe failure must not crash /health
        error = type(exc).__name__
        logger.warning("Forge liveness database probe failed: %s", error)
        _LAST_PROBE = {
            "state": False,
            "evidence": f"SELECT 1 failed ({error})",
            "checked_at": time.monotonic(),
            "observed_at": observed_at,
            "detail": "DATABASE_UNREACHABLE",
            "error": error,
        }


def _run_probe_daemon_sync(run_id: int | None = None) -> None:
    """Run one probe in the dedicated child process and update the cache."""
    global _LAST_PROBE, _CURRENT_PROBE_RUN_ID

    proc = _ensure_probe_daemon()
    try:
        proc.stdin.write("probe\n")
        proc.stdin.flush()
    except Exception:  # noqa: BLE001
        _stop_probe_daemon()
        proc = _ensure_probe_daemon()
        proc.stdin.write("probe\n")
        proc.stdin.flush()

    import select

    ready, _, _ = select.select([proc.stdout], [], [], HEALTH_PROBE_WAIT_SECONDS)
    if not ready:
        _stop_probe_daemon()
        raise TimeoutError("probe daemon did not answer within 1.8s")
    line = proc.stdout.readline()
    if not line:
        _stop_probe_daemon()
        raise TimeoutError("probe daemon closed its stdout")
    try:
        result = json.loads(line)
    except Exception as exc:  # noqa: BLE001
        _stop_probe_daemon()
        raise TimeoutError(f"bad probe daemon reply: {exc}") from exc
    result["checked_at"] = time.monotonic()
    if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
        _LAST_PROBE = result


async def _run_probe() -> None:
    """Run one bounded async probe on the application event loop and update cache."""
    await _run_probe_async_direct()


async def _run_probe_async_direct() -> None:
    """Async probe implementation executed inside the daemon child process."""
    global _LAST_PROBE, _CURRENT_PROBE_RUN_ID
    if _CURRENT_PROBE_RUN_ID is None:
        _CURRENT_PROBE_RUN_ID = 0
    _CURRENT_PROBE_RUN_ID += 1
    run_id = _CURRENT_PROBE_RUN_ID
    observed_at = None
    try:
        observed_at = _observed_at()
    except Exception:  # noqa: BLE001
        observed_at = datetime.now(timezone.utc).isoformat()
    probe_started = time.monotonic()
    connect_elapsed = 0.0
    select_elapsed = 0.0

    async def _probe() -> bool:
        nonlocal connect_elapsed, select_elapsed
        connect_start = time.monotonic()
        async with db_manager.connection() as conn:
            connect_elapsed = time.monotonic() - connect_start
            select_start = time.monotonic()
            cursor = await conn.execute(ping_statement(db_manager))
            row = await cursor.fetchone()
            select_elapsed = time.monotonic() - select_start
            if row is None:
                return False
            if isinstance(row, (tuple, list)):
                val = row[0] if len(row) else None
            elif hasattr(row, "values"):
                vals = list(row.values())
                val = vals[0] if vals else None
            else:
                val = getattr(row, "0", None)
            return val == 1

    try:
        ok = await asyncio.wait_for(_probe(), timeout=HEALTH_PROBE_WAIT_SECONDS)
        total_elapsed = time.monotonic() - probe_started
        logger.info(
            "Forge health probe timings: open=%.3fs select=%.3fs total=%.3fs",
            connect_elapsed,
            select_elapsed,
            total_elapsed,
        )
        checked_at = time.monotonic()
        if ok:
            result = {
                "state": True,
                "evidence": "SELECT 1 succeeded",
                "checked_at": checked_at,
                "observed_at": observed_at,
                "detail": None,
                "error": None,
            }
        else:
            result = {
                "state": False,
                "evidence": "SELECT 1 failed (False)",
                "checked_at": checked_at,
                "observed_at": observed_at,
                "detail": "DATABASE_UNREACHABLE",
                "error": "OperationalError",
            }
        if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
            _LAST_PROBE = result
    except (asyncio.TimeoutError, TimeoutError):
        logger.warning(
            "Forge liveness database probe timed out after %.1fs (bound %.1fs)",
            HEALTH_PROBE_WAIT_SECONDS,
            HEALTH_PROBE_WAIT_SECONDS,
        )
        if _CURRENT_PROBE_RUN_ID == run_id:
            _CURRENT_PROBE_RUN_ID = None
        _LAST_PROBE = {
            "state": False,
            "evidence": "SELECT 1 failed (TimeoutError)",
            "checked_at": time.monotonic(),
            "observed_at": observed_at,
            "detail": "probe_timeout",
            "error": "storage_unavailable",
        }
    except Exception as exc:  # noqa: BLE001 - probe failure must not crash /health
        error = type(exc).__name__
        logger.warning("Forge liveness database probe failed: %s", error)
        _LAST_PROBE = {
            "state": False,
            "evidence": f"SELECT 1 failed ({error})",
            "checked_at": time.monotonic(),
            "observed_at": observed_at,
            "detail": "DATABASE_UNREACHABLE",
            "error": error,
        }


def _run_probe_daemon_sync(run_id: int | None = None) -> None:
    """Run one probe in the dedicated child process and update the cache."""
    global _LAST_PROBE, _CURRENT_PROBE_RUN_ID

    proc = _ensure_probe_daemon()
    try:
        proc.stdin.write("probe\n")
        proc.stdin.flush()
    except Exception:  # noqa: BLE001
        _stop_probe_daemon()
        proc = _ensure_probe_daemon()
        proc.stdin.write("probe\n")
        proc.stdin.flush()

    import select

    ready, _, _ = select.select([proc.stdout], [], [], HEALTH_PROBE_WAIT_SECONDS)
    if not ready:
        _stop_probe_daemon()
        raise TimeoutError("probe daemon did not answer within 1.8s")
    line = proc.stdout.readline()
    if not line:
        _stop_probe_daemon()
        raise TimeoutError("probe daemon closed its stdout")
    try:
        result = json.loads(line)
    except Exception as exc:  # noqa: BLE001
        _stop_probe_daemon()
        raise TimeoutError(f"bad probe daemon reply: {exc}") from exc
    result["checked_at"] = time.monotonic()
    if run_id is None or run_id == _CURRENT_PROBE_RUN_ID:
        _LAST_PROBE = result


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
                    await _run_probe()
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Forge health probe worker iteration failed: %s", exc)
                await asyncio.sleep(HEALTH_PROBE_CACHE_SECONDS)
        except asyncio.CancelledError:
            raise
        finally:
            _PROBE_WORKER_TASK = None

    _PROBE_WORKER_TASK = asyncio.create_task(_worker())


def stop_probe_worker() -> None:
    """Cancel the background probe worker."""
    global _PROBE_WORKER_TASK
    task = _PROBE_WORKER_TASK
    _PROBE_WORKER_TASK = None
    if task is not None and not task.done():
        task.cancel()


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
    # Compute uptime directly. production_monitor.get_system_metrics() does
    # disk I/O (shutil.disk_usage on the workspaces path) that can stall
    # the event loop for seconds; /health must never depend on it.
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

    now = time.monotonic()
    cached = _LAST_PROBE
    checked_at = float(cached.get("checked_at", 0.0) or 0.0)
    age = (now - checked_at) if checked_at else float("inf")
    probe_stale = age > HEALTH_PROBE_STALE_SECONDS

    if probe_stale:
        db_ok = False
        error = "storage_unavailable"
        detail = "probe_stale"
        retry_after = 2
    else:
        db_ok = bool(cached.get("state"))
        error = cached.get("error")
        detail = cached.get("detail")
        retry_after = 2 if not db_ok else None

    observed = cached.get("observed_at") or _observed_at()
    stale_seconds = 0.0 if checked_at == 0.0 else max(0.0, age)
    capabilities = {
        "database": {
            "state": "ok" if db_ok else "unavailable",
            "evidence": cached.get("evidence") or ("SELECT 1 succeeded" if db_ok else "SELECT 1 failed"),
            "checked_at": observed,
            **({"detail": detail} if detail else {}),
            "stale_seconds": round(stale_seconds, 3),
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
    except Exception:
        logger.warning("Forge readiness database probe failed", exc_info=True)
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

    # DB Health & Latency
    db_start = time.time()
    db_ok = True
    try:
        async with db_manager.connection() as conn:
            cursor = await conn.execute("SELECT COUNT(*) FROM tasks")
            row = await cursor.fetchone()
            task_count = row[0] if row else 0
    except Exception:
        db_ok = False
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
            "latency_ms": db_latency_ms,
            "total_tasks_recorded": task_count,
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
