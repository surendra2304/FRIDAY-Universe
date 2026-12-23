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
logger = logging.getLogger(__name__)

#: Bounded database probe for /health: a stalled connect answers 503, never hangs.
HEALTH_PROBE_TIMEOUT_SECONDS = float(os.getenv("FORGE_HEALTH_PROBE_TIMEOUT_SECONDS", "2.0"))


class _DatabasePingError(Exception):
    """Raised with a stable code when the bounded database probe fails."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


async def _bounded_database_ping(timeout: float) -> bool:
    async def _ping() -> bool:
        async with db_manager.connection() as conn:
            cursor = await conn.execute(ping_statement(db_manager))
            row = await cursor.fetchone()
            return row is not None and next(iter(row.values()), None) == 1

    try:
        return await asyncio.wait_for(_ping(), timeout=timeout)
    except asyncio.TimeoutError as exc:
        raise _DatabasePingError("DATABASE_TIMEOUT") from exc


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
    """Report process liveness and an observed database connectivity check.

    The probe has a short hard deadline. On timeout or error the answer is an
    honest 503 with ``status=degraded`` and ``DATABASE_UNREACHABLE`` — never a
    fake ``ok`` and never a 20-second hang.
    """
    settings = get_settings()
    sys_m = production_monitor.get_system_metrics()
    db_ok = False
    error = None
    try:
        db_ok = await _bounded_database_ping(HEALTH_PROBE_TIMEOUT_SECONDS)
    except _DatabasePingError as exc:
        error = "TimeoutError"
        logger.warning("Forge liveness database probe timed out: %s", exc.code)
    except Exception as exc:
        error = type(exc).__name__
        # Keep liveness independent from database health: callers still receive
        # the process status, while readiness reports whether it can serve work.
        logger.warning("Forge liveness database probe failed: %s", error)
        db_ok = False
    detail = None
    if not db_ok:
        detail = "DATABASE_TIMEOUT" if error == "TimeoutError" else "DATABASE_UNREACHABLE"
    capabilities = {
        "database": {
            "state": "ok" if db_ok else "unavailable",
            "evidence": "SELECT 1 succeeded" if db_ok else f"SELECT 1 failed ({error or 'UnknownError'})",
            "checked_at": _observed_at(),
            **({"detail": detail} if detail else {}),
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
        observed_at=_observed_at(),
        capabilities=capabilities,
        error=error,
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

    db_error = None
    try:
        db_ok = await _bounded_database_ping(HEALTH_PROBE_TIMEOUT_SECONDS)
        if not db_ok:
            db_error = "DATABASE_UNREACHABLE"
    except _DatabasePingError as exc:
        db_error = exc.code
        logger.warning("Forge readiness database probe failed: %s", db_error)
    except Exception:
        db_error = "DATABASE_UNREACHABLE"
        logger.warning("Forge readiness database probe failed", exc_info=True)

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
                **({"database_error": db_error} if db_error else {}),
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
    db_start = time.monotonic()
    db_error = None
    task_count = None

    async def _count_tasks() -> int:
        async with db_manager.connection() as conn:
            cursor = await conn.execute("SELECT COUNT(*) FROM tasks")
            row = await cursor.fetchone()
            value = row[0] if row is not None else None
            try:
                count = int(value)
            except (TypeError, ValueError, OverflowError) as exc:
                raise _DatabasePingError("DATABASE_COUNT_UNAVAILABLE") from exc
            if isinstance(value, bool) or value != count or count < 0:
                raise _DatabasePingError("DATABASE_COUNT_UNAVAILABLE")
            return count

    try:
        task_count = await asyncio.wait_for(_count_tasks(), timeout=HEALTH_PROBE_TIMEOUT_SECONDS)
    except asyncio.TimeoutError:
        db_error = "DATABASE_TIMEOUT"
    except _DatabasePingError as exc:
        db_error = exc.code
    except Exception:
        db_error = "DATABASE_UNREACHABLE"
    db_ok = db_error is None
    db_latency_ms = round((time.monotonic() - db_start) * 1000.0, 2)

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
            **({"error": db_error} if db_error else {}),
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
