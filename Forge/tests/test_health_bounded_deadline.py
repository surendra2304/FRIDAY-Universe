"""Forge /health must answer 503 fast when the database probe stalls."""
import asyncio
import time
from contextlib import asynccontextmanager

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
