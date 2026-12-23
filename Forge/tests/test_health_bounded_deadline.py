"""Forge /health must answer fast even when the database probe stalls."""
import asyncio
import time
from contextlib import asynccontextmanager

from starlette.responses import Response

from app.api import health as health_module


def test_liveness_returns_fast_503_when_db_probe_exceeds_deadline(monkeypatch):
    monkeypatch.setattr(health_module, "HEALTH_PROBE_WAIT_SECONDS", 0.05)
    monkeypatch.setattr(health_module, "HEALTH_PROBE_TIMEOUT_SECONDS", 0.05)

    def _hanging_probe(_manager):
        import time

        time.sleep(0.2)

    monkeypatch.setattr(health_module, "_sync_probe_database", _hanging_probe)
    # Reset cache so this request actually runs the probe.
    health_module._LAST_PROBE = {
        "state": False,
        "evidence": "no probe yet",
        "checked_at": 0.0,
        "observed_at": None,
        "detail": "probe_pending",
        "error": "storage_unavailable",
    }
    health_module._PROBE_TASK = None

    response = Response()
    started = time.monotonic()
    result = asyncio.run(health_module.health_liveness(response))
    elapsed = time.monotonic() - started

    assert elapsed < 0.5
    assert response.status_code == 503
    assert result.status == "degraded"
    assert result.database_connected is False
    assert result.error == "storage_unavailable"
    assert result.capabilities["database"]["detail"] == "probe_timeout"
    assert result.retry_after == 2


def test_liveness_probe_is_repeatable_and_never_crosses_loops(monkeypatch):
    """A probe run twice must give the same answer and never raise a cross-loop error."""

    class _HealthyDatabase:
        def get_effective_url(self):
            return None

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

    health_module._LAST_PROBE = {
        "state": False,
        "evidence": "no probe yet",
        "checked_at": 0.0,
        "observed_at": None,
        "detail": "probe_pending",
        "error": "storage_unavailable",
    }
    health_module._PROBE_TASK = None

    response_one = Response()
    result_one = asyncio.run(health_module.health_liveness(response_one))
    response_two = Response()
    result_two = asyncio.run(health_module.health_liveness(response_two))

    assert result_one.status == "ok"
    assert result_two.status == "ok"
    assert result_one.database_connected is True
    assert result_two.database_connected is True
    assert result_one.error is None
    assert result_two.error is None


def test_health_answers_fast_from_cache(monkeypatch):
    health_module._LAST_PROBE = {
        "state": True,
        "evidence": "SELECT 1 succeeded",
        "checked_at": time.monotonic(),
        "observed_at": health_module._observed_at(),
        "detail": None,
        "error": None,
    }
    health_module._PROBE_TASK = None

    response = Response()
    started = time.monotonic()
    result = asyncio.run(health_module.health_liveness(response))
    elapsed = time.monotonic() - started

    assert elapsed < 0.1
    assert response.status_code is None or response.status_code == 200
    assert result.status == "ok"
    assert result.capabilities["database"]["stale_seconds"] >= 0
