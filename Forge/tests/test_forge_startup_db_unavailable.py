"""Forge must start even when the database refuses a logon at startup.

These tests exercise the shipped startup path: ``_database_init_loop_sync``
runs in a worker thread (as the lifespan schedules it) and retries with
backoff. They verify that (a) the process stays up and /health reports 503
storage_unavailable with retry_after 2, and (b) after the database recovers,
/health becomes 200 without a restart and the reaper/idle tasks are started.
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

    def row_limit_clause(self):
        return "FETCH FIRST :row_limit ROWS ONLY"

    @asynccontextmanager
    async def connection(self):
        # Healthy: yield a cursor returning 1.
        class _Cur:
            async def fetchone(self):
                return {"1": 1}

            async def fetchall(self):
                return []

        class _Conn:
            async def execute(self, _stmt, params=None):
                return _Cur()

        yield _Conn()


def _setup(db):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    main_module._EVENT_LOOP = loop
    main_module._DB_INIT_STOP = False
    main_module._APP_SHUTTING_DOWN = False
    main_module._REAPER_TASK = None
    main_module._IDLE_LOOP_TASK = None
    main_module.db_manager = db
    health_module.db_manager = db
    return loop


def test_startup_survives_dpy6005_and_health_is_storage_unavailable(monkeypatch):
    db = _FailingDb()
    loop = _setup(db)

    def fake_sleep(_):
        main_module._DB_INIT_STOP = True

    monkeypatch.setattr(main_module.time, "sleep", fake_sleep)

    main_module._database_init_loop_sync(db)

    assert db.db_available is False

    response = Response()
    started = loop.time()
    result = loop.run_until_complete(
        health_module.health_liveness(response)
    )
    elapsed = loop.time() - started
    assert elapsed < 1.0
    assert response.status_code == 503
    assert result.status == "degraded"
    assert result.database_connected is False
    assert result.error == "storage_unavailable"
    assert result.retry_after == 2


def test_startup_recovers_without_restart(monkeypatch):
    db = _RecoveringDb()
    loop = _setup(db)

    monkeypatch.setattr(main_module.time, "sleep", lambda *_: None)
    # Exercise the idle loop wiring by enabling it for this test.
    monkeypatch.setenv("FORGE_IDLE_EXPERIMENTS", "on")

    main_module._database_init_loop_sync(db)

    assert db.db_available is True

    response = Response()
    result = loop.run_until_complete(
        health_module.health_liveness(response)
    )
    assert response.status_code is None or response.status_code == 200
    assert result.status == "ok"
    assert result.database_connected is True
    assert result.retry_after is None

    assert main_module._REAPER_TASK is not None
    assert main_module._IDLE_LOOP_TASK is not None


def test_retry_backoff_delays(monkeypatch):
    class _TwoFailDb:
        def __init__(self):
            self.db_available = True
            self.db_startup_error = None
            self._calls = 0

        async def init_db(self):
            self._calls += 1
            if self._calls <= 2:
                raise OperationalError("DPY-6005", None, Exception("DPY-6005"))
            self.db_available = True
            self.db_startup_error = None

        @asynccontextmanager
        async def connection(self):
            class _Conn:
                async def execute(self, _stmt):
                    class _Cur:
                        async def fetchone(self):
                            return {"1": 1}

                    return _Cur()

            yield _Conn()

    db = _TwoFailDb()
    _setup(db)
    sleeps = []

    def fake_sleep(delay):
        sleeps.append(delay)

    monkeypatch.setattr(main_module.time, "sleep", fake_sleep)

    main_module._database_init_loop_sync(db)

    assert db.db_available is True
    assert sleeps == [5.0, 10.0]
