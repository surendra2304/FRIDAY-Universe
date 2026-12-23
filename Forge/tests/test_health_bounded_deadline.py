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
    assert result.error == "storage_unavailable"
    assert result.capabilities["database"]["state"] == "unavailable"
    assert result.capabilities["database"]["detail"] == "probe_timeout"
    assert result.retry_after == 2


def test_liveness_probe_is_repeatable_and_never_crosses_loops(monkeypatch):
    """A probe run twice must give the same answer and never raise a cross-loop error."""

    class _HealthyDatabase:
        @asynccontextmanager
        async def connection(self):
            class _Conn:
                async def execute(self, _stmt):
                    class _Cur:
                        async def fetchone(self):
                            return {"1": 1}

                    return _Cur()

            yield _Conn()

    monkeypatch.setattr(health_module, "db_manager", _HealthyDatabase())

    response_one = Response()
    result_one = asyncio.run(health_module.health_liveness(response_one))
    response_two = Response()
    result_two = asyncio.run(health_module.health_liveness(response_two))

    assert response_one.status_code is None or response_one.status_code == 200
    assert response_two.status_code is None or response_two.status_code == 200
    assert result_one.status == "ok"
    assert result_two.status == "ok"
    assert result_one.database_connected is True
    assert result_two.database_connected is True
    assert result_one.error is None
    assert result_two.error is None
