import asyncio
import logging
import os
import tempfile
import time
from datetime import datetime, timedelta, timezone

UTC = timezone.utc  # noqa: UP017 - keep compatibility with Python 3.10
from pathlib import Path
from typing import Any

import httpx
from fastapi import APIRouter, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy import desc, false, func, select, true

from intelx.core.metrics import get_metrics_payload
from intelx.core.settings import Settings, get_settings
from intelx.core.version import PROJECT_NAME, __version__
from intelx.db.models import Document, Source, TrustTier
from intelx.db.session import check_database_health, get_sessionmaker

router = APIRouter(tags=["Health & Telemetry"])

logger = logging.getLogger(__name__)

_RESEARCH_FRESHNESS = timedelta(hours=24)
_RESEARCH_PROBE_TIMEOUT_SECONDS = 10.0
_PROVIDER_PROBE_TIMEOUT_SECONDS = 10.0
# Health must not wait on a heavy research query or an upstream metadata probe
# for seconds. Each probe is bounded and run together; good results are cached
# for a short window. Failures are never cached, so a real failure still shows.
def _env_seconds(name: str, default: float) -> float:
    try:
        value = float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default
    return value if value == value and value not in (float("inf"), float("-inf")) else default


_HEALTH_PROBE_TIMEOUT_SECONDS = max(0.1, _env_seconds("INTELX_HEALTH_PROBE_TIMEOUT_SECONDS", 3.0))
_HEALTH_RESEARCH_CACHE_SECONDS = max(0.0, _env_seconds("INTELX_HEALTH_RESEARCH_CACHE_SECONDS", 15.0))
_HEALTH_PROVIDER_CACHE_SECONDS = max(0.0, _env_seconds("INTELX_HEALTH_PROVIDER_CACHE_SECONDS", 30.0))
_HEALTH_DB_CACHE_SECONDS = max(0.0, _env_seconds("INTELX_HEALTH_DB_CACHE_SECONDS", 5.0))
_HEALTH_CACHE: dict[tuple[Any, ...], tuple[float, dict[str, str]]] = {}


def _cache_get(key: tuple[Any, ...], ttl: float) -> dict[str, str] | None:
    hit = _HEALTH_CACHE.get(key)
    if hit is None:
        return None
    stamped, value = hit
    if ttl <= 0 or (time.monotonic() - stamped) >= ttl:
        _HEALTH_CACHE.pop(key, None)
        return None
    return dict(value)


def _cache_put(key: tuple[Any, ...], value: dict[str, str]) -> None:
    if value.get("state") == "ok":
        _HEALTH_CACHE[key] = (time.monotonic(), dict(value))


async def _probe_database() -> bool:
    """Live database round-trip (SELECT 1 / SELECT 1 FROM DUAL).

    Shared by /health and /readyz so both endpoints report the same
    database state. check_database_health() never raises: it returns
    False (and logs server-side) on failure, so no exception text can
    leak into a payload.
    """
    return await check_database_health()


async def _probe_storage(settings: Settings) -> bool:
    """Writable data-dir probe — the exact /readyz write test, shared by
    /health and /readyz so both endpoints report the same storage state."""
    try:
        data_dir = Path(settings.DATA_DIR)
        data_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=data_dir, delete=True) as tf:
            tf.write(b"readyz_probe\n")
            tf.flush()
        return True
    except Exception:
        return False


async def _probe_research() -> dict[str, str]:
    """Verify recent IntelX research from persisted, usable source records.

    This is a read-only, single-row query over source-backed documents.
    Config, seeded examples without a persisted source, quarantined or
    blocked material, and source records without normalized documents do
    not count. The query is time bounded so /health cannot wait indefinitely.
    """
    observed_at = datetime.now(UTC)
    try:
        async def latest_source_time():
            async with get_sessionmaker()() as session:
                statement = _research_probe_statement(dialect_name=session.bind.dialect.name)
                return (await session.execute(statement)).scalar_one_or_none()

        retrieved_at = await asyncio.wait_for(
            latest_source_time(), timeout=_RESEARCH_PROBE_TIMEOUT_SECONDS
        )
    except Exception as exc:
        logger.warning("research probe failed: %s: %s", type(exc).__name__, exc)
        return {
            "state": "unavailable",
            "detail": "RESEARCH_PROBE_UNAVAILABLE",
            "evidence": "bounded read-only source-backed research probe failed",
        }

    if retrieved_at is None:
        return {
            "state": "unknown",
            "detail": "INSUFFICIENT_SOURCE_EVIDENCE",
            "evidence": "no persisted usable source-backed research document was found",
        }
    if retrieved_at.tzinfo is None:
        retrieved_at = retrieved_at.replace(tzinfo=UTC)
    age = observed_at - retrieved_at.astimezone(UTC)
    if age < -timedelta(minutes=5) or age > _RESEARCH_FRESHNESS:
        return {
            "state": "unknown",
            "detail": "STALE_SOURCE_EVIDENCE",
            "evidence": "latest persisted usable source-backed research is outside the 24-hour freshness window",
        }
    return {
        "state": "ok",
        "evidence": "persisted usable source-backed research document retrieved within the last 24 hours",
    }


def _research_probe_statement(*, dialect_name: str = "sqlite"):
    """Build a latest usable source query for the selected database dialect."""
    nonempty_text = (
        func.dbms_lob.getlength(Document.text) > 0
        if dialect_name == "oracle"
        else func.trim(Document.text) != ""
    )
    return (
        select(Source.retrieved_at)
        .join(Document, Document.source_id == Source.id)
        .where(
            nonempty_text,
            Source.trust_tier.in_([TrustTier.STANDARD, TrustTier.TRUSTED]),
            Source.robots_ok == true(),
            Source.injection_risk == false(),
        )
        .order_by(desc(Source.retrieved_at))
        .limit(1)
    )


def _provider_configured(settings: Settings) -> bool:
    """Model-provider configuration check, verbatim from /readyz.

    This does NOT probe upstream reachability; it only verifies that
    the selected live backend has the required endpoint/key. In
    MOCK_MODE the provider is a local mock, so the check passes
    trivially — exactly as /readyz has always treated it. The /health
    capability therefore reports model_provider as unknown /
    CONFIG_ONLY (design §2.2 rule 7), never as ok on config alone.
    """
    if settings.MOCK_MODE:
        return True
    if settings.LLM_PROVIDER in ("inference", "ai_universe", "aiuniverse"):
        return bool(settings.INFERENCE_URL and settings.INFERENCE_API_KEY)
    if settings.LLM_PROVIDER == "anthropic":
        return bool(settings.ANTHROPIC_API_KEY)
    if settings.LLM_PROVIDER in {
        "openai_compatible",
        "openai",
        "groq",
        "vllm",
        "ollama",
        "openrouter",
    }:
        return bool(settings.get_llm_api_key("openai_compatible"))
    return False


async def _probe_model_provider(settings: Settings) -> dict[str, str]:
    """Read bounded provider readiness from Inference without generating text."""
    if not _provider_configured(settings):
        return {
            "state": "unknown",
            "detail": "CONFIG_ONLY",
            "evidence": "provider key/endpoint missing; no live probe was possible",
        }
    if settings.LLM_PROVIDER not in ("inference", "ai_universe", "aiuniverse"):
        return {
            "state": "unknown",
            "detail": "LIVE_PROBE_UNSUPPORTED",
            "evidence": "selected provider has no configured no-generation readiness probe",
        }

    base_url = settings.INFERENCE_URL.rstrip("/")
    if base_url.endswith("/v1"):
        base_url = base_url[:-3]
    observed_at = datetime.now(UTC)
    http_status: int | None = None
    try:
        async with httpx.AsyncClient(
            timeout=_PROVIDER_PROBE_TIMEOUT_SECONDS,
            follow_redirects=False,
        ) as client:
            response = await client.get(
                f"{base_url}/health/provider-readiness",
                headers={"X-API-Key": settings.INFERENCE_API_KEY or ""},
            )
        http_status = response.status_code
        if response.status_code != 200:
            raise ValueError(
                f"provider readiness endpoint returned HTTP {response.status_code}"
            )
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("evidence_class") != (
            "authenticated_provider_metadata_probes"
        ):
            raise ValueError("provider readiness response shape was not recognized")
    except Exception as exc:
        logger.warning(
            "provider probe failed: provider=inference http_status=%s utc=%s error=%s",
            http_status,
            observed_at.isoformat(),
            type(exc).__name__,
        )
        return {
            "state": "unknown",
            "detail": "PROVIDER_PROBE_UNAVAILABLE",
            "evidence": (
                f"bounded authenticated provider metadata probe did not complete: "
                f"provider=inference http_status={http_status} "
                f"utc={observed_at.isoformat()}"
            ),
        }

    state = payload.get("state")
    try:
        live_keys = int(payload.get("live_keys", 0))
    except (TypeError, ValueError):
        live_keys = 0
    if state == "ok" and live_keys > 0:
        return {
            "state": "ok",
            "evidence": (
                "Inference verified at least one configured provider key with an "
                "authenticated read-only metadata probe; no completion generated"
            ),
        }
    if state == "unavailable":
        return {
            "state": "unavailable",
            "detail": "PROVIDER_KEYS_UNAVAILABLE",
            "evidence": "Inference metadata probes found no usable configured provider key",
        }
    logger.warning(
        "provider probe inconclusive: provider=inference live_keys=%s "
        "unknown_keys=%s configured_keys=%s utc=%s",
        live_keys,
        payload.get("unknown_keys", 0),
        payload.get("configured_keys", 0),
        observed_at.isoformat(),
    )
    return {
        "state": "unknown",
        "detail": "PROVIDER_PROBE_INCONCLUSIVE",
        "evidence": (
            "Inference metadata probes did not establish a currently usable provider key: "
            f"provider=inference live_keys={live_keys} "
            f"unknown_keys={payload.get('unknown_keys', 0)} "
            f"configured_keys={payload.get('configured_keys', 0)} "
            f"utc={observed_at.isoformat()}"
        ),
    }


def _resolve_db_backend(settings: Settings) -> str:
    """Backend name for the readiness gate, verbatim from /readyz."""
    db_backend = "unconfigured"
    try:
        from intelx.db.engine import _engine

        if _engine is not None and hasattr(_engine, "dialect"):
            db_backend = str(getattr(_engine.dialect, "name", "unconfigured"))
    except Exception:
        pass
    if db_backend == "unconfigured":
        url = str(getattr(settings, "DB_URL", "")).lower()
        if "oracle" in url:
            db_backend = "oracle"
        else:
            db_backend = "unsupported"
    return db_backend


def _capability_report(
    settings: Settings,
    *,
    db_healthy: bool,
    storage_healthy: bool,
    provider_probe: dict[str, str],
    research_probe: dict[str, str],
) -> dict[str, Any]:
    """Build the REL-004 §2.2 capability report for /health (TASK-REL-067).

    Mapping (design §5, IntelX): capabilities.research (required; in
    live mode this comes from the bounded persisted-source probe, and in
    mock mode is degraded / MOCK_MODE because synthetic findings must
    never present as ok), capabilities.model_provider (required when not
    MOCK_MODE and ok only after an authenticated no-generation provider
    metadata probe; in MOCK_MODE unknown / MOCK_MODE, since there is no
    live provider to report); dependencies.database (required; the live
    check_database_health() round-trip, also used by /readyz),
    dependencies.storage (required; the writable data-dir probe, as
    /readyz does). Top-level status is derived: ok iff every required
    entry is ok, else degraded (§2.2 rule 1). No detail key on ok
    entries; every non-ok entry carries a stable reason code (§2.2
    rule 5); no key, token, DSN or exception text appears anywhere
    (§2.2 rule 8).
    """
    observed_at = datetime.now(UTC).isoformat()
    if settings.MOCK_MODE:
        research = {
            "state": "degraded",
            "detail": "MOCK_MODE",
            "evidence": "mock mode: findings are synthetic; research cannot report ok",
        }
        model_provider = {
            "state": "unknown",
            "detail": "MOCK_MODE",
            "evidence": "provider is a local mock in MOCK_MODE; no live provider to report",
        }
    else:
        research = research_probe
        model_provider = provider_probe
    capabilities = {"research": research, "model_provider": model_provider}
    dependencies = {
        "database": (
            {
                "state": "ok",
                "evidence": "live check_database_health() round-trip (SELECT 1 / SELECT 1 FROM DUAL)",
            }
            if db_healthy
            else {
                "state": "unavailable",
                "detail": "DATABASE_UNREACHABLE",
                "evidence": "live check_database_health() round-trip failed",
            }
        ),
        "storage": (
            {
                "state": "ok",
                "evidence": "writable data-dir probe (tempfile write, as /readyz)",
            }
            if storage_healthy
            else {
                "state": "unavailable",
                "detail": "STORAGE_UNWRITABLE",
                "evidence": "writable data-dir probe failed (tempfile write, as /readyz)",
            }
        ),
    }
    required_ok = all(
        entry["state"] == "ok"
        for entry in list(capabilities.values()) + list(dependencies.values())
    )
    return {
        "status": "ok" if required_ok else "degraded",
        "evidence_class": "capability_report",
        "observed_at": observed_at,
        "service": PROJECT_NAME,
        "version": __version__,
        "mock_mode": settings.MOCK_MODE,
        # Legacy field, kept for consumers that read it: now the probed
        # value (as /readyz reports it), not "not_checked" — /health does
        # check the database. FRIDAY's ask_intelx reads /healthz, not
        # /health, so its display is unaffected.
        "database": "connected" if db_healthy else "unavailable",
        "capabilities": capabilities,
        "dependencies": dependencies,
        "timestamp": observed_at,
    }


@router.get("/healthz", summary="System Liveness Probe")
@router.head("/healthz", summary="System Liveness Probe")
async def healthz() -> dict[str, Any]:
    """Liveness probe: verifies process is running and accepting HTTP requests.

    Process-only by design (TASK-INT-012): this handler performs NO
    database work — no pool checkout, no query — so a liveness call
    never pays an Oracle round trip or a stale-pool reconnect.
    Dependency readiness (database, storage, provider) is reported
    by /readyz, unchanged, and the capability verdict by /health
    (TASK-REL-067; /health is a separate handler since this contract
    — the old /health alias of this liveness handler is removed).

    The `database` field is retained because FRIDAY's fleet client
    (ask_intelx) reads it for display; it reports "not_checked" —
    this probe does not query the database, and the value must not
    be read as a database health signal. `status` reports process
    liveness only, per this endpoint's contract.
    """
    settings = get_settings()
    observed_at = datetime.now(UTC).isoformat()
    return {
        "status": "ok",
        "evidence_class": "process_liveness",
        "observed_at": observed_at,
        "service": PROJECT_NAME,
        "version": __version__,
        "mock_mode": settings.MOCK_MODE,
        "database": "not_checked",
        "timestamp": observed_at,
    }


async def _bounded_db_probe() -> bool:
    # Short ok-only cache: a healthy DB is not re-probed on every sweep,
    # but a failure is never cached, so degradation still shows at once.
    cache_key = ("database", id(_probe_database))
    if _cache_get(cache_key, _HEALTH_DB_CACHE_SECONDS) is not None:
        return True
    try:
        healthy = await asyncio.wait_for(
            _probe_database(), timeout=_HEALTH_PROBE_TIMEOUT_SECONDS
        )
        if healthy:
            _cache_put(cache_key, {"state": "ok"})
        return healthy
    except asyncio.TimeoutError:
        logger.warning("database health probe did not finish within %.1fs", _HEALTH_PROBE_TIMEOUT_SECONDS)
        return False
    except Exception as exc:
        logger.warning("database health probe failed: %s", type(exc).__name__)
        return False


def _provider_timeout_fallback() -> dict[str, str]:
    return {
        "state": "unknown",
        "detail": "PROVIDER_PROBE_UNAVAILABLE",
        "evidence": "bounded authenticated provider metadata probe did not complete: timeout",
    }


def _research_timeout_fallback() -> dict[str, str]:
    return {
        "state": "unavailable",
        "detail": "RESEARCH_PROBE_UNAVAILABLE",
        "evidence": "bounded read-only source-backed research probe failed",
    }


@router.get("/health", summary="Health Capability Report")
@router.head("/health", summary="Health Capability Report")
async def health() -> JSONResponse:
    """Capability report per REL-004 §2.2 (TASK-REL-067).

    Answers "what can this agent actually do right now?": the §2.2
    capabilities + dependencies block with a derived top-level status
    (ok iff every required entry is ok, else degraded) and HTTP 200
    iff ok, else 503. Research is verified only by fresh persisted
    source-backed documents; missing/stale evidence remains unknown.
    In mock mode research is degraded / MOCK_MODE. The contract
    (§2.4) forbids reclassifying a required
    capability as optional to get a green status); it clears only
    when current source-backed evidence exists. /readyz remains the
    dependency-readiness contract with its existing fields; both endpoints
    share live database and storage probes, while this capability report
    additionally verifies provider metadata and persisted research.
    """
    settings = get_settings()
    if settings.MOCK_MODE:
        provider_probe = {
            "state": "unknown",
            "detail": "MOCK_MODE",
            "evidence": "provider is a local mock in MOCK_MODE; no live provider to report",
        }
        research_probe = {
            "state": "degraded",
            "detail": "MOCK_MODE",
            "evidence": "mock mode: findings are synthetic; research cannot report ok",
        }
        db_healthy, storage_healthy = await asyncio.gather(
            _bounded_db_probe(), _probe_storage(settings)
        )
    else:
        # Cache keys must not use id(settings): a freed Settings object can
        # have its id reused by a later, different Settings instance, which
        # would serve a stale cached ok verdict for changed config/data.
        # Key on stable config values instead.
        provider_key = (
            "provider", id(_probe_model_provider),
            getattr(settings, "LLM_PROVIDER", None), getattr(settings, "INFERENCE_URL", None),
            getattr(settings, "DATA_DIR", None), getattr(settings, "DB_URL", None),
        )
        research_key = (
            "research", id(_probe_research), id(get_sessionmaker),
            getattr(settings, "DATA_DIR", None), getattr(settings, "DB_URL", None),
        )

        async def _get_provider() -> dict[str, str]:
            cached = _cache_get(provider_key, _HEALTH_PROVIDER_CACHE_SECONDS)
            if cached is not None:
                return cached
            try:
                result = await asyncio.wait_for(
                    _probe_model_provider(settings), timeout=_HEALTH_PROBE_TIMEOUT_SECONDS
                )
            except asyncio.TimeoutError:
                result = _provider_timeout_fallback()
            _cache_put(provider_key, result)
            return result

        async def _get_research() -> dict[str, str]:
            cached = _cache_get(research_key, _HEALTH_RESEARCH_CACHE_SECONDS)
            if cached is not None:
                return cached
            try:
                result = await asyncio.wait_for(
                    _probe_research(), timeout=_HEALTH_PROBE_TIMEOUT_SECONDS
                )
            except asyncio.TimeoutError:
                result = _research_timeout_fallback()
            _cache_put(research_key, result)
            return result

        db_healthy, storage_healthy, provider_probe, research_probe = await asyncio.gather(
            _bounded_db_probe(),
            _probe_storage(settings),
            _get_provider(),
            _get_research(),
        )
    payload = _capability_report(
        settings,
        db_healthy=db_healthy,
        storage_healthy=storage_healthy,
        provider_probe=provider_probe,
        research_probe=research_probe,
    )
    status_code = (
        status.HTTP_200_OK
        if payload["status"] == "ok"
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )
    return JSONResponse(status_code=status_code, content=payload)


@router.get("/readyz", summary="Service Readiness Probe")
@router.head("/readyz", summary="Service Readiness Probe")
@router.get("/ready", summary="Service Readiness Probe")
@router.head("/ready", summary="Service Readiness Probe")
async def readyz() -> dict[str, Any]:
    """Readiness probe: verifies database connectivity, storage writeability, and provider readiness."""
    settings = get_settings()

    # 1. Database Connectivity Check
    db_healthy = await _bounded_db_probe()

    # 2. Local Storage Writable Check
    storage_healthy = await _probe_storage(settings)

    # 3. Model-provider configuration check. This does not probe upstream reachability;
    # it only verifies that the selected live backend has the required endpoint/key.
    provider_healthy = _provider_configured(settings)

    # Resolve the backend before any readiness decision that depends on it.
    db_backend = _resolve_db_backend(settings)

    all_ready = db_healthy and storage_healthy and provider_healthy
    # INTELX runs on Oracle Autonomous Database; in production any other
    # backend is not ready.
    if db_backend != "oracle" and getattr(settings, "is_production", lambda: False)():
        all_ready = False

    payload = {
        "status": "ready" if all_ready else "not_ready",
        "evidence_class": "dependency_readiness",
        "observed_at": datetime.now(UTC).isoformat(),
        "ready": all_ready,
        "database": "connected" if db_healthy else "unavailable",
        "database_backend": db_backend,
        "storage": "ok" if storage_healthy else "error",
        "model_provider": (
            "mock"
            if settings.MOCK_MODE
            else ("configured" if provider_healthy else "misconfigured")
        ),
        "model_provider_check": "local_mock" if settings.MOCK_MODE else "configuration_only",
        "timestamp": datetime.now(UTC).isoformat(),
    }

    if not all_ready:
        return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content=payload)

    return payload


@router.get("/metrics", summary="Prometheus Telemetry Metrics")
async def metrics() -> Response:
    """Expose Prometheus-formatted operational telemetry metrics."""
    content, content_type = get_metrics_payload()
    return Response(content=content, media_type=content_type)
