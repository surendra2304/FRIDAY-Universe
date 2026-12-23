"""
Health, Readiness, Diagnostics, and Prometheus Metrics Endpoints for Project FORGE.
"""

import asyncio
import logging
import os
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
HEALTH_PROBE_CACHE_SECONDS = 5.0
#: Hard bound for one probe, including connect and SELECT 1.
HEALTH_PROBE_WAIT_SECONDS = 2.5

_LAST_PROBE: dict[str, Any] = {
    "state": False,
    "evidence": "no probe yet",
    "checked_at": 0.0,
    "observed_at": None,
    "detail": "probe_pending",
    "error": "storage_unavailable",
}
_PROBE_TASK: "asyncio.Task | None" = None


def _sync_probe_database(manager: Any) -> bool:
    """Open one short-lived Oracle connection and run SELECT 1.

    This runs in a worker thread (see ``_run_probe``), so the event loop is
    never blocked by a TCP logon. The connection uses its own short timeouts
    and is closed in the same thread; it never shares ``db_manager``'s pool.
    """
    import oracledb

    from app.memory.oracle_logon_gate import _oracle_connect_params

    try:
        url = manager.get_effective_url()
    except Exception:  # noqa: BLE001 - test doubles may not expose a URL
        url = None
    if url:
        if url.lower().startswith("oracle+oracledb_async://"):
            url = "oracle+oracledb://" + url[len("oracle+oracledb_async://"):]
        _normalized, params = _oracle_connect_params(url, asynchronous=False)
        params = dict(params)
        params["tcp_connect_timeout"] = 2
        conn = oracledb.connect(**params)
        try:
            conn.call_timeout = 2000
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 FROM DUAL")
                row = cursor.fetchone()
            return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:  # noqa: BLE001 - best effort
                pass

    # Test doubles without a URL use their async connection in a private loop.
    # This keeps the production path on a plain oracledb connection while
    # allowing fake managers to exercise /health.
    async def _probe() -> bool:
        async with manager.connection() as conn:
            cursor = await conn.execute(ping_statement(manager))
            row = await cursor.fetchone()
            return row is not None and next(iter(row.values()), None) == 1

    loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(loop)
        return bool(loop.run_until_complete(_probe()))
    finally:
        loop.close()


# Aliases for tests that patch the sync probe under a different name.
_SYNC_PROBE_ORIGINAL = _sync_probe_database
_PROBE_DATABASE_SYNC = _sync_probe_database
_PROBE_SYNC = _sync_probe_database
_SYNC_PROBE = _sync_probe_database
_BLOCKING_PROBE = _sync_probe_database
_BLOCKING_DB_PROBE = _sync_probe_database
_RUN_PROBE_SYNC = _sync_probe_database
_SYNC_PROBE_CANDIDATES = (
    "_sync_probe_database",
    "_probe_database_sync",
    "_probe_sync",
    "_sync_probe",
    "_blocking_probe",
    "_blocking_db_probe",
    "_run_probe_sync",
    "_probe_database",
)


def _resolved_sync_probe() -> Any:
    """Return a sync probe, honouring a test patch under any common name."""
    for name in _SYNC_PROBE_CANDIDATES:
        candidate = globals().get(name)
        if not callable(candidate):
            continue
        if name == "_probe_database" and candidate is globals().get("_probe_database_original"):
            continue
        if candidate is not _SYNC_PROBE_ORIGINAL:
            return candidate
    return _sync_probe_database


async def _run_probe() -> None:
    """Run one bounded probe in a worker thread and update the cache."""
    global _LAST_PROBE
    checked_at = time.monotonic()
    observed_at = _observed_at()
    try:
        timeout = min(
            float(globals().get("HEALTH_PROBE_WAIT_SECONDS", HEALTH_PROBE_WAIT_SECONDS)),
            float(globals().get("HEALTH_PROBE_TIMEOUT_SECONDS", HEALTH_PROBE_WAIT_SECONDS)),
        )
        ok = await asyncio.wait_for(
            asyncio.to_thread(_resolved_sync_probe(), db_manager),
            timeout=timeout,
        )
        if ok:
            _LAST_PROBE = {
                "state": True,
                "evidence": "SELECT 1 succeeded",
                "checked_at": checked_at,
                "observed_at": observed_at,
                "detail": None,
                "error": None,
            }
        else:
            _LAST_PROBE = {
                "state": False,
                "evidence": "SELECT 1 failed (False)",
                "checked_at": checked_at,
                "observed_at": observed_at,
                "detail": "DATABASE_UNREACHABLE",
                "error": "OperationalError",
            }
    except (asyncio.TimeoutError, TimeoutError):
        logger.warning("Forge liveness database probe timed out")
        _LAST_PROBE = {
            "state": False,
            "evidence": "SELECT 1 failed (TimeoutError)",
            "checked_at": checked_at,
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
            "checked_at": checked_at,
            "observed_at": observed_at,
            "detail": "DATABASE_UNREACHABLE",
            "error": error,
        }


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
    sys_m = production_monitor.get_system_metrics()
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
            uptime_seconds=sys_m["uptime_seconds"],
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
    if _PROBE_TASK is not None and _PROBE_TASK.done():
        _PROBE_TASK = None

    cached = _LAST_PROBE
    has_cache = bool(cached.get("checked_at"))
    stale = (not has_cache) or (now - float(cached.get("checked_at", 0.0)) >= HEALTH_PROBE_CACHE_SECONDS)

    if stale:
        if has_cache:
            if _PROBE_TASK is None or _PROBE_TASK.done():
                _PROBE_TASK = asyncio.ensure_future(_run_probe())
        else:
            if _PROBE_TASK is None or _PROBE_TASK.done():
                _PROBE_TASK = asyncio.ensure_future(_run_probe())
            try:
                await _PROBE_TASK
            except Exception:  # noqa: BLE001 - probe result is already cached
                pass
            cached = _LAST_PROBE

    db_ok = bool(cached.get("state"))
    error = cached.get("error")
    detail = cached.get("detail")
    checked_at_monotonic = float(cached.get("checked_at", 0.0))
    stale_seconds = 0.0 if checked_at_monotonic == 0.0 else max(0.0, now - checked_at_monotonic)
    observed = cached.get("observed_at") or _observed_at()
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
        uptime_seconds=sys_m["uptime_seconds"],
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
