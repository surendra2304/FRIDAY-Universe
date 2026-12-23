"""Forge /health must answer 503 fast when the database probe stalls."""
import asyncio
import time
from contextlib import asynccontextmanager

import pytest

from starlette.responses import Response

from app.api import health as health_module


def test_liveness_returns_fast_503_when_db_probe_exceeds_deadline(monkeypatch):
    class _SlowDatabase:
        @asynccontextmanager
        async def connection(self):
            await asyncio.sleep(1.0)
            yield None

    monkeypatch.setattr(health_module, "HEALTH_PROBE_TIMEOUT_SECONDS", 0.05)
    monkeypatch.setattr(health_module, "db_manager", _SlowDatabase())

    response = Response()
    started = time.monotonic()
    result = asyncio.run(health_module.health_liveness(response))
    elapsed = time.monotonic() - started

    assert elapsed < 0.5
    assert response.status_code == 503
    assert result.status == "degraded"
    assert result.database_connected is False
    assert result.error == "TimeoutError"
    assert result.capabilities["database"]["state"] == "unavailable"
    assert result.capabilities["database"]["detail"] == "DATABASE_TIMEOUT"


@pytest.mark.parametrize(
    "path,mode,expected_status,connected,count,error",
    [
        ("/ready", "healthy", 200, True, None, None),
        ("/health/ready", "healthy", 200, True, None, None),
        ("/ready", "slow", 503, False, None, "DATABASE_TIMEOUT"),
        ("/ready", "fail", 503, False, None, "DATABASE_UNREACHABLE"),
        ("/status", "healthy", 200, True, 7, None),
        ("/health/detailed", "zero", 200, True, 0, None),
        ("/status", "slow", 200, False, None, "DATABASE_TIMEOUT"),
        ("/status", "fail", 200, False, None, "DATABASE_UNREACHABLE"),
        ("/status", "empty", 200, False, None, "DATABASE_COUNT_UNAVAILABLE"),
        ("/status", "negative", 200, False, None, "DATABASE_COUNT_UNAVAILABLE"),
        ("/status", "boolean", 200, False, None, "DATABASE_COUNT_UNAVAILABLE"),
    ],
)
@pytest.mark.asyncio
async def test_readiness_and_detailed_reads_bound_database_and_report_unknown(
    monkeypatch, tmp_path, path, mode, expected_status, connected, count, error,
):
    from types import SimpleNamespace

    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient

    from app.monitoring.loop_lag import loop_lag_sampler

    class Row(dict):
        def __getitem__(self, key):
            if isinstance(key, int):
                return list(self.values())[key]
            return super().__getitem__(key)

    class Database:
        dialect_name = "oracle"

        @asynccontextmanager
        async def connection(self):
            if mode == "slow":
                await asyncio.sleep(0.5)
            if mode == "fail":
                raise OSError("fixture unavailable")
            yield self

        async def execute(self, statement):
            self.statement = statement
            return self

        async def fetchone(self):
            if "COUNT" not in self.statement:
                return Row(ping=1)
            if mode == "empty":
                return None
            if mode == "negative":
                return Row(count=-1)
            if mode == "boolean":
                return Row(count=True)
            return Row(count=0 if mode == "zero" else 7)

    monkeypatch.setattr(health_module, "HEALTH_PROBE_TIMEOUT_SECONDS", 0.04)
    monkeypatch.setattr(health_module, "db_manager", Database())
    monkeypatch.setattr(health_module, "ping_statement", lambda _db: "SELECT 1")
    monkeypatch.setattr(health_module, "get_settings", lambda: SimpleNamespace(
        app_version="fixture", base_dir=tmp_path, workspaces_dir=tmp_path / "workspaces",
        APP_ENV="development", env="development", ai_universe_url="fixture",
        intelx_url="fixture",
    ))
    monkeypatch.setattr(health_module.deep_ai_universe, "check_health", lambda: True)
    monkeypatch.setattr(health_module.production_monitor, "get_system_metrics", lambda: {"uptime_seconds": 3.0})
    monkeypatch.setattr(health_module.production_monitor, "check_alerts", lambda: health_module.AlertStatus())
    monkeypatch.setattr(loop_lag_sampler, "ensure_started", lambda: None)
    monkeypatch.setattr(loop_lag_sampler, "snapshot", lambda: {})

    app = FastAPI()
    app.include_router(health_module.health_router)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as client:
        started = time.monotonic()
        response = await client.get(path)
        elapsed = time.monotonic() - started

    assert response.status_code == expected_status
    if mode == "slow":
        assert elapsed < 0.3
    body = response.json()
    detail = body["detail"] if response.status_code == 503 else body
    if path in {"/ready", "/health/ready"}:
        assert detail["database_connected"] is connected
        assert detail.get("database_error") == error
    else:
        assert detail["database"]["connected"] is connected
        assert detail["database"]["total_tasks_recorded"] == count
        assert detail["database"].get("error") == error
        assert detail["status"] == ("healthy" if connected else "unhealthy")
