"""Forge must start even when the database refuses a logon at startup.

These tests simulate a DPY-6005 refusal during startup (init_db raises
OperationalError) and verify that (a) the process stays up and /health
reports 503 storage_unavailable with retry_after 2, and (b) after the
database recovers, /health becomes 200 without a restart.
"""

import asyncio
from contextlib import asynccontextmanager

import pytest
from sqlalchemy.exc import OperationalError
from starlette.responses import Response

from app.api import health as health_module
from app import main as main_module


class _FailingDb:
    """Database manager whose init_db raises DPY-6005."""

    def __init__(self):
        self.db_available = True
        self.db_startup_error = None

    async def init_db(self):
        raise OperationalError(
            "DPY-6005: cannot connect to database", None, Exception("DPY-6005")
        )

    @asynccontextmanager
    async def connection(self):
        raise OperationalError("DPY-6005", None, Exception("DPY-6005"))
        yield  # pragma: no cover


class _RecoveringDb:
    """Fails the first init_db, succeeds afterwards."""

    def __init__(self):
        self.db_available = True
        self.db_startup_error = None
        self._calls = 0

    async def init_db(self):
        self._calls += 1
        if self._calls == 1:
            raise OperationalError(
                "DPY-6005: cannot connect to database", None, Exception("DPY-6005")
            )
        self.db_available = True
        self.db_startup_error = None

    @asynccontextmanager
    async def connection(self):
        # Healthy: yield a cursor returning 1.
        class _Conn:
            async def execute(self, _stmt):
                class _Cur:
                    async def fetchone(self):
                        return {"1": 1}

                return _Cur()

        yield _Conn()


@pytest.mark.asyncio
async def test_startup_survives_dpy6005_and_health_is_storage_unavailable(monkeypatch):
    db = _FailingDb()
    monkeypatch.setattr(main_module, "db_manager", db)
    monkeypatch.setattr(health_module, "db_manager", db)

    # Simulate startup handling a refused logon.
    ok = await main_module._start_database_with_retry(db)
    assert ok is False
    assert db.db_available is False

    # /health must be 503 storage_unavailable, fast, no probe hang.
    response = Response()
    started = asyncio.get_event_loop().time()
    result = await health_module.health_liveness(response)
    elapsed = asyncio.get_event_loop().time() - started
    assert elapsed < 1.0
    assert response.status_code == 503
    assert result.status == "degraded"
    assert result.database_connected is False
    assert result.error == "storage_unavailable"
    assert result.retry_after == 2

    # Clean up any background retry task.
    task = main_module._DB_RETRY_TASK
    if task is not None and not task.done():
        task.cancel()
        try:
            await task
        except (asyncio.CancelledError, Exception):
            pass


@pytest.mark.asyncio
async def test_startup_recovers_without_restart(monkeypatch):
    db = _RecoveringDb()
    monkeypatch.setattr(main_module, "db_manager", db)
    monkeypatch.setattr(health_module, "db_manager", db)

    # First attempt fails.
    ok = await main_module._start_database_with_retry(db)
    assert ok is False
    assert db.db_available is False

    # Cancel the background retry task created by the failure.
    task = main_module._DB_RETRY_TASK
    if task is not None and not task.done():
        task.cancel()
        try:
            await task
        except (asyncio.CancelledError, Exception):
            pass

    # Simulate recovery: retry init_db succeeds.
    ok2 = await main_module._try_init_database(db)
    assert ok2 is True
    assert db.db_available is True

    # /health now probes the (recovered) database and returns 200.
    response = Response()
    result = await health_module.health_liveness(response)
    assert response.status_code is None or response.status_code == 200
    assert result.status == "ok"
    assert result.database_connected is True
    assert result.retry_after is None
