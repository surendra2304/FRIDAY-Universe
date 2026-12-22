"""Production Health and Prometheus Metrics Endpoints."""



try:

    from datetime import UTC, datetime

except ImportError:

    from datetime import datetime, timezone

    UTC = timezone.utc



import asyncio
import math
import os
import sys
import time

from fastapi import APIRouter, Depends, Response, status

from app.agents.registry import agent_registry
from app.config_production import production_config
from app.core.key_pool_health import run_health_check
from app.core.security import require_inference_api_key
from app.monitoring import monitor
from app.observability.prometheus import render_prometheus
from app.optimization import concurrency_controller, telemetry_cache
from app.version import VERSION

health_router = APIRouter(tags=["Health & Monitoring"])

_provider_readiness_lock = asyncio.Lock()
_provider_readiness_cache: tuple[float, dict] | None = None
_PROVIDER_READINESS_TTL_SECONDS = 60.0
_PROVIDER_UNOBSERVED_TTL_SECONDS = 5.0
_PROVIDER_METADATA_STATUSES = ("live", "dead", "exhausted", "transient", "unknown", "not_probed")


def _cached_provider_observation(now: float) -> dict | None:
    cached = _provider_readiness_cache
    if cached:
        ttl = (_PROVIDER_READINESS_TTL_SECONDS if cached[1]["probe_completed"]
               else _PROVIDER_UNOBSERVED_TTL_SECONDS)
        if now - cached[0] < ttl:
            return {**cached[1], "cached": True}
    return None


def _metadata_report_payload(report, attempted_at: str) -> dict:
    """Convert only consistent aggregate inventory/probe evidence; never expose keys."""
    totals = report.totals()
    names = ("total", *_PROVIDER_METADATA_STATUSES)
    if not isinstance(totals, dict) or any(
        type(totals.get(name)) is not int or totals[name] < 0 for name in names
    ):
        raise ValueError("invalid provider aggregate")
    if sum(totals[name] for name in _PROVIDER_METADATA_STATUSES) != totals["total"]:
        raise ValueError("inconsistent provider aggregate")
    generated_at = report.generated_at
    attempt_started = datetime.fromisoformat(attempted_at).timestamp()
    if (type(generated_at) not in (int, float) or not math.isfinite(generated_at)
            or not attempt_started - 1 <= generated_at <= time.time() + 5):
        raise ValueError("invalid provider observation time")
    observed_at = datetime.fromtimestamp(generated_at, UTC).isoformat()
    probed = report.probed
    if type(probed) is not bool:
        raise ValueError("missing provider probe status")
    configured = totals["total"]

    if not probed or not configured:
        if totals["not_probed"] != configured:
            raise ValueError("inconsistent inventory-only report")
        return {
            "state": "unknown",
            "evidence_class": "configured_key_inventory_only" if configured else "empty_key_inventory",
            "observed_at": observed_at,
            "attempted_at": attempted_at,
            "configured_keys": configured,
            **{f"{name}_keys": None for name in _PROVIDER_METADATA_STATUSES if name != "not_probed"},
            "not_probed_keys": totals["not_probed"],
            "probe_completed": False,
            "model_completion_verified": False,
            "evidence": "key inventory only; no authenticated metadata probe or model completion observed",
            "state_scope": "provider_credential_metadata_only",
            "model_servability": "not_probed",
        }
    if totals["not_probed"]:
        raise ValueError("incomplete purported provider probe")

    if totals["live"]:
        state = "ok"  # at least one credential accepted a metadata request, not all models
    elif configured and totals["dead"] + totals["exhausted"] == configured:
        state = "unavailable"
    else:
        state = "unknown"
    return {
        "state": state,
        "evidence_class": "authenticated_provider_metadata_probes",
        "observed_at": observed_at,
        "attempted_at": attempted_at,
        "configured_keys": configured,
        **{f"{name}_keys": totals[name] for name in _PROVIDER_METADATA_STATUSES},
        "probe_completed": True,
        "model_completion_verified": False,
        "state_scope": "provider_credential_metadata_only",
        "model_servability": "not_probed",
        "evidence": (
            "credential metadata outcomes only; ok means at least one live metadata key. "
            "No model completion or individual model servability was verified."
        ),
    }


@health_router.get(
    "/health/provider-readiness",
    dependencies=[Depends(require_inference_api_key)],
)
async def provider_readiness():
    """Return only aggregate provider evidence, distinguishing unknown from zero.

    The route never generates a model completion. A cached observation keeps its
    original observed_at. Failed or inventory-only observations get only a short
    coalescing interval rather than being mistaken for a fresh readiness result.
    """
    global _provider_readiness_cache
    cached = _cached_provider_observation(time.monotonic())
    if cached is not None:
        return cached

    async with _provider_readiness_lock:
        cached = _cached_provider_observation(time.monotonic())
        if cached is not None:
            return cached
        attempted_at = datetime.now(UTC).isoformat()
        try:
            report = await run_health_check(timeout=2.0, concurrency=10)
            result = _metadata_report_payload(report, attempted_at)
        except Exception:
            # An unobserved sweep is NOT an observation of zero configured or
            # live keys; do not leak transport strings, response bodies or keys.
            result = {
                "state": "unknown",
                "evidence_class": "provider_metadata_probe_unavailable",
                "observed_at": None,
                "attempted_at": attempted_at,
                "configured_keys": None,
                **{f"{name}_keys": None for name in _PROVIDER_METADATA_STATUSES},
                "probe_completed": False,
                "model_completion_verified": False,
                "state_scope": "provider_credential_metadata_only",
                "model_servability": "not_probed",
                "evidence": "provider metadata probe could not complete; key counts unavailable",
            }
        _provider_readiness_cache = (time.monotonic(), result)
        return {**result, "cached": False}





def _active_specialist_count() -> int:

    """Return the current registry size used by readiness and status routes."""

    return len(agent_registry.list_agents())





def _runtime_check() -> dict:
    """Report the interpreter/venv this process runs under and whether the
    paths exist. Also scan systemd drop-ins for ExecStart targets that do
    not exist on disk. A missing path or broken drop-in is reported with
    the path and the cause instead of being silently ignored."""
    interpreter = sys.executable
    prefix = sys.prefix
    interpreter_exists = bool(interpreter) and os.path.exists(interpreter)
    prefix_exists = bool(prefix) and os.path.exists(prefix)

    dropin_dir = "/etc/systemd/system/Inference.service.d"
    dropin_issues = []
    if os.path.isdir(dropin_dir):
        try:
            for fname in sorted(os.listdir(dropin_dir)):
                fpath = os.path.join(dropin_dir, fname)
                if not os.path.isfile(fpath):
                    continue
                try:
                    with open(fpath, encoding="utf-8") as fh:
                        for raw in fh:
                            line = raw.strip()
                            if not line.startswith("ExecStart="):
                                continue
                            target = line[len("ExecStart="):].strip()
                            if not target:
                                continue
                            binary = target.split()[0]
                            if binary and not os.path.exists(binary):
                                dropin_issues.append({
                                    "file": fname,
                                    "exec_start": target,
                                    "missing_path": binary,
                                    "cause": f"ExecStart target does not exist: {binary}",
                                })
                except OSError as exc:
                    dropin_issues.append({"file": fname, "cause": str(exc)})
        except OSError as exc:
            dropin_issues.append({"file": dropin_dir, "cause": str(exc)})

    ok = interpreter_exists and prefix_exists and not dropin_issues
    cause = None
    if not interpreter_exists:
        cause = f"interpreter path does not exist: {interpreter}"
    elif not prefix_exists:
        cause = f"venv prefix path does not exist: {prefix}"
    elif dropin_issues:
        cause = dropin_issues[0]["cause"]

    return {
        "interpreter": interpreter,
        "interpreter_exists": interpreter_exists,
        "venv": prefix,
        "venv_exists": prefix_exists,
        "dropin_issues": dropin_issues,
        "status": "ok" if ok else "broken",
        "cause": cause,
    }


@health_router.get("/health", status_code=status.HTTP_200_OK)

@health_router.head("/health", status_code=status.HTTP_200_OK)

async def basic_health():

    """Report process liveness only; no dependency readiness is implied."""

    runtime = _runtime_check()

    return {

        "status": "healthy" if runtime["status"] == "ok" else "degraded",

        "service": "inference",

        "agent": "Inference",

        "canonical_name": "Inference",

        "evidence_class": "process_liveness",

        "observed_at": datetime.now(UTC).isoformat(),

        "providers": ["groq", "cerebras", "openrouter", "gemini", "nvidia"],

        "active_specialist_agents": _active_specialist_count(),

        "runtime": runtime,

        "version": VERSION,

    }





@health_router.get("/ready", status_code=status.HTTP_200_OK)

@health_router.head("/ready", status_code=status.HTTP_200_OK)

async def service_ready(response: Response):

    """Readiness probe verifying Oracle database accessibility and provider routing readiness."""

    db_ok = False

    db_detail = "uninitialized"

    journal_mode = "not_applicable"

    try:

        from app.core.orchestrator import orchestrator

        # BaseMemory is adapter-neutral; a low-level connect() context is an optional

        # capability implemented by each backend. Check it explicitly so the

        # readiness probe remains valid for adapters with different interfaces.

        memory_connect = getattr(orchestrator.memory, "connect", None)

        if not callable(memory_connect):

            raise RuntimeError("Configured memory backend does not expose a connection health probe")

        async with memory_connect() as db:

            cursor = await db.execute("SELECT 1;")

            await cursor.fetchone()

            # ``PRAGMA journal_mode`` only exists on SQLite. Oracle reports the
            # backend-neutral value instead of a fabricated WAL mode.

            if getattr(orchestrator.memory, "backend_name", "") == "sqlite":

                try:

                    cur2 = await db.execute("PRAGMA journal_mode;")

                    row = await cur2.fetchone()

                    if row:

                        journal_mode = str(row[0]).lower()

                except Exception:

                    journal_mode = "unknown"

            db_ok = True

            db_detail = "connected"

    except Exception as exc:

        db_detail = f"connection_failed: {str(exc)}"



    from app.providers.gateway import model_gateway

    routing_ready = len(model_gateway.key_pools) > 0

    active_providers = list(model_gateway.key_pools.keys()) if routing_ready else []



    is_ready = db_ok and routing_ready

    if not is_ready:

        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE



    from app.core.config import settings
    db_backend = "unconfigured"
    try:
        backend_prop = getattr(settings, "database_backend", None)
        if backend_prop:
            db_backend = str(backend_prop)
        else:
            from app.core.orchestrator import orchestrator
            mem = getattr(orchestrator, "memory", None)
            engine = getattr(mem, "engine", None) or getattr(mem, "_engine", None)
            if engine is not None:
                db_backend = str(getattr(engine.dialect, "name", "unconfigured"))
    except Exception:
        pass

    return {

        "status": "ready" if is_ready else "not_ready",

        "service": "inference",

        "agent": "Inference",

        "canonical_name": "Inference",

        "evidence_class": "service_readiness",

        "ready": is_ready,

        "database_backend": db_backend,

        "database": {

            "status": "connected" if db_ok else "unready",

            "detail": db_detail,

            "connected": db_ok,

            "journal_mode": journal_mode,

        },

        "model_routing": {

            "status": "ready" if routing_ready else "unready",

            "initialized": routing_ready,

            "providers": active_providers,

        },

        "providers_initialized": routing_ready,

        "observed_at": datetime.now(UTC).isoformat(),

        "version": VERSION,

    }





@health_router.get("/health/ready", status_code=status.HTTP_200_OK)

async def readiness_check():

    """Report registry configuration only, not end-to-end inference readiness."""

    agents = agent_registry.list_agents()

    ready = len(agents) >= 10

    return {

        "status": "registry_configured" if ready else "registry_incomplete",

        "evidence_class": "agent_registry_configuration",

        "evidence_scope": "Checks only the configured specialist registry count; provider, memory, and database readiness are not checked.",

        "observed_at": datetime.now(UTC).isoformat(),

        "service": "inference-api",

        "version": VERSION,

        "ready": ready,

        "active_specialist_agents": len(agents)

    }





@health_router.get("/health/detailed", status_code=status.HTTP_200_OK)

async def detailed_health():

    """Return a timestamped snapshot of this process, not a provider/dependency probe."""

    return {

        "status": "responding",

        "evidence_class": "process_runtime_snapshot",

        "evidence_scope": "This Inference process answered /health/detailed; external provider health is not checked here.",

        "observed_at": datetime.now(UTC).isoformat(),

        "service": "inference-api",

        "version": VERSION,

        "app_env": production_config.APP_ENV,

        "active_specialist_agents": _active_specialist_count(),

        "performance": monitor.get_api_metrics(),

        "cache": {

            "enabled": production_config.CACHE_ENABLED,

            "hit_rate_pct": telemetry_cache.get_hit_rate(),

            "total_cached_entries": len(telemetry_cache.cache)

        },

        "concurrency": {

            "active_requests": concurrency_controller.active_count,

            "max_allowed": production_config.MAX_CONCURRENT_REQUESTS

        }

    }





@health_router.get("/health/providers", status_code=status.HTTP_200_OK)

async def provider_health():

    """Provider-specific health, success rates, latency, and key pool status."""

    from app.providers.gateway import model_gateway



    active_keys = {

        prov: {

            "total_keys": pool.total_keys_count,

            "active_keys": pool.get_active_keys_count(),

            "quarantined_keys": pool.get_quarantined_keys_count(),

        }

        for prov, pool in model_gateway.key_pools.items()

    }

    return {

        "evidence_class": "process_observed_provider_calls",

        "evidence_scope": "Provider outcomes recorded by this Inference process; no direct provider probes are performed.",

        "observed_at": datetime.now(UTC).isoformat(),

        "providers": monitor.get_provider_health(),

        "priority_chain": production_config.PROVIDER_PRIORITY,

        "key_pools": active_keys,

    }





@health_router.get("/status", status_code=status.HTTP_200_OK)

async def system_status():

    """Describe registered capabilities and historical routing, not live readiness."""

    agents = agent_registry.list_agents()

    from app.providers.gateway import (
        LARGE_PROMPT_TOKEN_THRESHOLD,
        routing_receipt_counts,
        routing_receipts,
    )

    return {

        "system": "Inference",

        "version": VERSION,

        "status": "unknown",

        "evidence_class": "registered_catalogue_and_historical_routing",

        "catalogue_status": "available",

        "observed_at": datetime.now(UTC).isoformat(),

        "readiness_checked": False,

        "model_servability": "not_probed",

        "advisory_only": True,

        "capabilities": [

            "trading_consultation",

            "ab_testing_framework",

            "testnet_risk_evaluator",

            "multi_agent_adversarial_debate"

        ],

        "active_specialists_count": len(agents),  # legacy field, registry membership only

        "registered_specialists_count": len(agents),

        "specialist_count_scope": "registry_membership_only",

        "agents": [a.role for a in agents],

        "routing": {

            "deadline_classes": {

                "short_max_tokens": LARGE_PROMPT_TOKEN_THRESHOLD,

                "large_min_tokens": LARGE_PROMPT_TOKEN_THRESHOLD + 1,

                "note": (

                    "Short prompts keep the tight default budget and 15 s primary slice; "

                    "large prompts for Gemini route directly to the proven fallback "

                    "(TASK-INF-022; INF-LLM-003)."

                ),

            },

            "receipt_scope": "historical_process_local_observations_not_current_verification",

            "receipt_counts": routing_receipt_counts(),

            "recent_receipts": routing_receipts(limit=20),

        },

    }





@health_router.get("/metrics", status_code=status.HTTP_200_OK)

async def prometheus_metrics() -> Response:

    """Exposes Prometheus-formatted metrics for this process.



    Rendered by :func:`app.observability.prometheus.render_prometheus`, the same function the

    authenticated ``/v1/governance/prometheus-metrics`` endpoint uses, so the two can no

    longer disagree about a metric's name or about how absent data is represented. See that

    module for the two measured defects (malformed ``None`` samples; counters named after

    consultation traffic while they counted every route) and how they are fixed.



    Provider-level detail is deliberately excluded here: this endpoint is mounted outside

    authentication so a scraper can reach it when a dependency is down, and which providers

    are configured or failing is infrastructure detail, not a public metric.

    """

    return Response(

        content=render_prometheus(include_provider_detail=False),

        media_type="text/plain; version=0.0.4",

    )
