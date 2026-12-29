"""Bounded self-healing probes/repairs and /ready deadlines.

Pinpoint (hub #5185 report 8139174117, 2026-12-28): Cortex /ready ran
database/schema/Redis checks sequentially with no timeout, and the
self-healing cycle probed/repaired sequentially unbounded, so one
hanging dependency stalled the single worker and /health queued behind
it. These tests pin the bounds: probe 2s, repair 5s, probes concurrent,
/ready per-dependency 1s / overall 2s in parallel, schema cache 60s.
"""

from __future__ import annotations

import asyncio
import json
import time
from unittest.mock import AsyncMock, MagicMock

import pytest
from cortex_api import production_router
from cortex_api import schema as schema_mod
from cortex_core.resilience import (
    PROBE_TIMEOUT_SECONDS,
    REPAIR_TIMEOUT_SECONDS,
    HealthRegistry,
    ProbeResult,
    SelfHealingSupervisor,
)


def test_bound_defaults():
    assert PROBE_TIMEOUT_SECONDS == 2.0
    assert REPAIR_TIMEOUT_SECONDS == 5.0
    assert production_router.READY_DEP_TIMEOUT_SECONDS == 1.0
    assert production_router.READY_OVERALL_TIMEOUT_SECONDS == 2.0
    assert schema_mod.SCHEMA_CACHE_TTL_SECONDS == 60.0
    assert HealthRegistry().probe_timeout_seconds == 2.0
    assert SelfHealingSupervisor(HealthRegistry()).repair_timeout_seconds == 5.0


async def test_hanging_probe_unhealthy_within_bound_and_cycle_completes():
    registry = HealthRegistry()
    registry.register_probe("hanging", lambda: asyncio.sleep(10, result=True))
    registry.register_probe("fine", lambda: asyncio.sleep(0, result=True))
    supervisor = SelfHealingSupervisor(registry, repair_cooldown_seconds=0.0)

    started = time.perf_counter()
    run = await supervisor.run_cycle()
    elapsed = time.perf_counter() - started

    assert elapsed < 2.5
    assert run.checked == ["hanging", "fine"]
    assert run.unhealthy == ["hanging"]
    last = registry.snapshot()["last_probes"]["hanging"]
    assert last["result"] == ProbeResult.UNHEALTHY.value
    assert "TimeoutError" in last["error"]
    assert last["duration_ms"] >= 1900


async def test_probes_run_concurrently():
    registry = HealthRegistry()
    for name in ("a", "b", "c"):
        registry.register_probe(name, lambda: asyncio.sleep(0.4, result=True))
    supervisor = SelfHealingSupervisor(registry, repair_cooldown_seconds=0.0)

    started = time.perf_counter()
    run = await supervisor.run_cycle()
    elapsed = time.perf_counter() - started

    # Sequential would take >= 1.2s; concurrent finishes near one probe.
    assert elapsed < 0.9
    assert run.checked == ["a", "b", "c"]
    assert run.unhealthy == []


async def test_health_answers_fast_while_probe_hangs():
    registry = HealthRegistry()
    registry.register_probe("hanging", lambda: asyncio.sleep(10, result=True))
    probe_task = asyncio.ensure_future(registry.run_probe_result("hanging"))
    try:
        await asyncio.sleep(0.05)  # probe is now hanging
        started = time.perf_counter()
        response = await production_router.liveness_probe()
        elapsed = time.perf_counter() - started
        assert elapsed < 0.5
        assert response["status"] == "ok"
    finally:
        probe_task.cancel()
        await asyncio.gather(probe_task, return_exceptions=True)


async def test_ready_hanging_dependency_503_within_bound_naming_dep(monkeypatch):
    async def _no_missing(engine):
        return []

    monkeypatch.setattr(schema_mod, "missing_tables_cached", _no_missing)
    mock_db = AsyncMock()
    mock_db.execute.return_value = MagicMock()
    class _HangingRedis:
        async def ping(self):
            await asyncio.sleep(10)
            return True

    hanging_redis = _HangingRedis()

    started = time.perf_counter()
    response = await production_router.readiness_probe(
        db=mock_db, redis_client=hanging_redis
    )
    elapsed = time.perf_counter() - started

    assert elapsed < 2.5
    assert response.status_code == 503
    body = json.loads(response.body)
    assert body["status"] == "NOT_READY"
    assert body["dependencies"]["database"] == "UP"
    assert body["dependencies"]["schema"] == "UP"
    assert body["dependencies"]["redis"].startswith("DOWN: TimeoutError")
    assert "redis" in body["dependencies"]["redis"]


async def test_ready_all_up_still_ready(monkeypatch):
    async def _no_missing(engine):
        return []

    monkeypatch.setattr(schema_mod, "missing_tables_cached", _no_missing)
    mock_db = AsyncMock()
    mock_db.execute.return_value = MagicMock()
    mock_redis = AsyncMock()
    mock_redis.ping.return_value = True

    response = await production_router.readiness_probe(
        db=mock_db, redis_client=mock_redis
    )
    assert response.status_code == 200
    body = json.loads(response.body)
    assert body["status"] == "READY"
    assert body["required_dependencies"] == ["database", "schema", "redis"]


async def test_schema_cache_call_count_and_expiry(monkeypatch):
    calls = {"count": 0}

    async def _existing(engine):
        calls["count"] += 1
        return list(schema_mod.expected_tables())

    monkeypatch.setattr(schema_mod, "existing_tables", _existing)
    schema_mod.invalidate_schema_cache()
    engine = object()
    try:
        assert await schema_mod.missing_tables_cached(engine) == []
        assert await schema_mod.missing_tables_cached(engine) == []
        assert await schema_mod.missing_tables_cached(engine) == []
        assert calls["count"] == 1
        # ttl=0 never serves from cache: the inspection runs again.
        assert await schema_mod.missing_tables_cached(engine, ttl_seconds=0) == []
        assert calls["count"] == 2
        # Invalidation (schema creation) forces a fresh inspection.
        schema_mod.invalidate_schema_cache()
        assert await schema_mod.missing_tables_cached(engine) == []
        assert calls["count"] == 3
    finally:
        schema_mod.invalidate_schema_cache()


async def test_repair_timeout_outcome_and_cycle_completes():
    registry = HealthRegistry(probe_timeout_seconds=0.2)
    registry.register_probe("broken", lambda: asyncio.sleep(0, result=False))
    supervisor = SelfHealingSupervisor(
        registry, repair_cooldown_seconds=0.0, repair_timeout_seconds=0.2
    )
    supervisor.register_repair(
        "broken", lambda: asyncio.sleep(10, result=True)
    )

    started = time.perf_counter()
    run = await supervisor.run_cycle()
    elapsed = time.perf_counter() - started

    assert elapsed < 2.5
    assert run.unhealthy == ["broken"]
    assert len(run.repairs) == 1
    outcome = run.repairs[0]
    assert outcome.action == "repair"
    assert outcome.repaired is False
    assert outcome.escalated is False
    assert "timed out" in outcome.detail


async def test_probe_exception_is_typed_without_credential_echo():
    registry = HealthRegistry()

    async def _boom():
        raise ConnectionError("oracle://user:secret-password@host/db")

    registry.register_probe("db", _boom)
    result = await registry.run_probe_result("db")
    assert result is ProbeResult.UNHEALTHY
    last = registry.snapshot()["last_probes"]["db"]
    assert last["error"] == "ConnectionError"
    assert "secret-password" not in json.dumps(last)


def test_timeout_knobs_reject_hostile_values():
    with pytest.raises(ValueError):
        HealthRegistry(probe_timeout_seconds=0)
    with pytest.raises(ValueError):
        HealthRegistry(probe_timeout_seconds=float("inf"))
    with pytest.raises(ValueError):
        SelfHealingSupervisor(HealthRegistry(), repair_timeout_seconds=-1)
