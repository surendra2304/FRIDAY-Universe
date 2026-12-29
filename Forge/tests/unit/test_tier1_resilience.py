"""
Tier-1 Production Resilience & Health Contract Tests for Forge.
Verifies standardized endpoints (/health, /ready, /status, /metrics),
SQLite WAL/busy_timeout settings, and thread-safe in-memory caching.
"""

from __future__ import annotations

import asyncio
import time
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from app.core.config import Settings
from app.main import app
from app.memory.db import DatabaseManager
from app.optimization.cache import TTLCache, cached


@pytest.fixture
def test_client():
    return TestClient(app, raise_server_exceptions=False)


def test_health_liveness_probe_contract(test_client: TestClient, monkeypatch):
    """GET /health must return 200 with status=ok, service=forge, and process_liveness evidence.

    TASK-P22-661: CI has no usable Oracle DSN and get_database_url
    fails closed, so arrange a reachable-DB precondition: a fake
    manager whose connection/ping genuinely succeed through the real
    health_liveness cold-probe path (cache reset to cold, probe task
    cleared). The 200 is earned by the real probe; honest 503 with
    no DSN is covered by
    test_probe_no_dsn_runtime_error_records_failure_without_connection.
    """
    from contextlib import asynccontextmanager

    from app.api import health as health_module

    class _Cursor:
        async def fetchone(self):
            return {1: 1}

    class _Conn:
        async def execute(self, statement):
            assert statement == "SELECT 1"
            return _Cursor()

    class _FakeDbManager:
        db_available = True
        ping_sql = "SELECT 1"

        def get_effective_url(self):
            return None

        @asynccontextmanager
        async def connection(self):
            yield _Conn()

    monkeypatch.setattr(health_module, "db_manager", _FakeDbManager())
    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    resp = test_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("ok", "healthy")
    assert data["service"] == "forge"
    assert data["evidence_class"] == "capability_report"
    assert "uptime_seconds" in data
    assert "observed_at" in data


def test_ready_probe_contract(test_client: TestClient, monkeypatch):
    """GET /ready and /health/ready must return 200 with status=ready, service=forge, and dependency_readiness.

    TASK-P22-661: same reachable-DB precondition arrangement as the
    liveness contract (CI has no usable Oracle DSN, get_database_url
    fails closed): fake manager whose connection/ping genuinely
    succeed through the real readiness path.
    """
    from contextlib import asynccontextmanager

    from app.api import health as health_module

    class _Cursor:
        async def fetchone(self):
            return {1: 1}

    class _Conn:
        async def execute(self, statement):
            assert statement == "SELECT 1"
            return _Cursor()

    class _FakeDbManager:
        db_available = True
        ping_sql = "SELECT 1"
        dialect_name = "oracle"

        def get_effective_url(self):
            return None

        @asynccontextmanager
        async def connection(self):
            yield _Conn()

    monkeypatch.setattr(health_module, "db_manager", _FakeDbManager())
    for path in ("/health/ready", "/ready"):
        resp = test_client.get(path)
        assert resp.status_code == 200, f"{path} returned {resp.status_code}: {resp.text}"
        data = resp.json()
        assert data["status"] == "ready"
        assert data["service"] == "forge"
        assert data["evidence_class"] == "dependency_readiness"
        assert data["database_connected"] is True
        assert data["workspaces_writable"] is True


def test_status_diagnostics_endpoint(test_client: TestClient):
    """GET /status and /health/detailed must return 200 with service diagnostics."""
    for path in ("/health/detailed", "/status"):
        resp = test_client.get(path)
        assert resp.status_code == 200, f"{path} returned {resp.status_code}: {resp.text}"
        data = resp.json()
        assert data["status"] in ("healthy", "degraded")
        assert data["service"] == "forge"
        assert "database" in data
        assert "system_metrics" in data


def test_metrics_prometheus_endpoint(test_client: TestClient):
    """GET /metrics must return 200 with Prometheus text metrics."""
    resp = test_client.get("/metrics")
    assert resp.status_code == 200
    assert "forge_uptime_seconds" in resp.text
    assert "text/plain" in resp.headers.get("content-type", "")


@pytest.mark.asyncio
async def test_sqlite_pragmas_and_wal_mode(tmp_path: Path):
    """Database connections must enforce WAL mode, busy_timeout >= 5000, and foreign keys."""
    db_file = tmp_path / "test_pragmas.db"
    mgr = DatabaseManager(db_path=db_file)
    await mgr.init_db()

    async with mgr.connection() as conn:
        # Check journal mode
        cursor = await conn.execute("PRAGMA journal_mode;")
        row = await cursor.fetchone()
        assert row is not None and row[0].lower() == "wal"

        # Check busy timeout
        cursor = await conn.execute("PRAGMA busy_timeout;")
        row = await cursor.fetchone()
        assert row is not None and row[0] >= 5000

        # Check foreign keys
        cursor = await conn.execute("PRAGMA foreign_keys;")
        row = await cursor.fetchone()
        assert row is not None and row[0] == 1


def test_ttl_lru_in_memory_cache():
    """TTLCache must handle insertion, retrieval, expiration, and LRU eviction cleanly."""
    cache = TTLCache(maxsize=3, default_ttl=0.1)

    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("c", 3)

    assert cache.get("a") == 1
    assert cache.get("b") == 2
    assert cache.get("c") == 3

    # Eviction test (LRU)
    cache.set("d", 4)
    assert len(cache) == 3
    # "a" was accessed, then "b", then "c", so oldest is handled properly
    assert cache.get("d") == 4

    # TTL Expiration test
    time.sleep(0.15)
    assert cache.get("d") is None
    assert cache.get("a") is None
    assert len(cache) == 0


@pytest.mark.asyncio
async def test_cached_decorator_sync_and_async():
    """The @cached decorator must cache both synchronous and asynchronous operations."""
    call_count_sync = 0
    call_count_async = 0

    @cached(ttl=10.0)
    def compute_sync(x: int) -> int:
        nonlocal call_count_sync
        call_count_sync += 1
        return x * 2

    @cached(ttl=10.0)
    async def compute_async(x: int) -> int:
        nonlocal call_count_async
        call_count_async += 1
        await asyncio.sleep(0.01)
        return x * 3

    # Sync caching
    assert compute_sync(5) == 10
    assert compute_sync(5) == 10
    assert call_count_sync == 1

    # Async caching
    assert await compute_async(7) == 21
    assert await compute_async(7) == 21
    assert call_count_async == 1


def test_port_configuration_from_env(monkeypatch):
    """Settings must respect the PORT environment variable."""
    monkeypatch.setenv("PORT", "8000")
    s = Settings()
    assert s.port == 8000

    monkeypatch.setenv("PORT", "9090")
    s2 = Settings()
    assert s2.port == 9090


@pytest.mark.asyncio
async def test_health_cold_start_probes_once_and_answers_ok(monkeypatch):
    """TASK-P22-661: with no completed probe, /health must probe once
    (bounded) and answer from the real result, not a false 503.

    Regression: the probe worker only runs under the app lifespan, so a
    process serving without it answered 503 probe_stale forever even
    with a healthy database (test-forge run 51636632305).
    """
    from fastapi import Response

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    monkeypatch.setattr(health_module.db_manager, "db_available", True, raising=False)

    calls = 0

    async def fake_probe():
        nonlocal calls
        calls += 1
        health_module._LAST_PROBE = {
            "state": True,
            "evidence": "SELECT 1 succeeded",
            "checked_at": time.monotonic(),
            "observed_at": health_module._observed_at(),
            "detail": None,
            "error": None,
        }

    monkeypatch.setattr(health_module, "_run_probe", fake_probe)

    response = Response()
    result = await health_module.health_liveness(response)

    assert calls == 1
    assert response.status_code == 200
    assert result.status == "ok"
    assert result.database_connected is True
    assert result.evidence_class == "capability_report"


@pytest.mark.asyncio
async def test_health_cold_start_failed_probe_answers_honest_503(monkeypatch):
    """TASK-P22-661: a cold-start probe that fails still answers an
    honest degraded 503 -- the fix must not fake an ok."""
    from fastapi import Response

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    monkeypatch.setattr(health_module.db_manager, "db_available", True, raising=False)

    async def fake_probe():
        health_module._LAST_PROBE = {
            "state": False,
            "evidence": "SELECT 1 failed (OperationalError)",
            "checked_at": time.monotonic(),
            "observed_at": health_module._observed_at(),
            "detail": "DATABASE_UNREACHABLE",
            "error": "OperationalError",
        }

    monkeypatch.setattr(health_module, "_run_probe", fake_probe)

    response = Response()
    result = await health_module.health_liveness(response)

    assert response.status_code == 503
    assert result.status == "degraded"
    assert result.database_connected is False
    assert result.error == "OperationalError"


class _FakeProbeCursor:
    def __init__(self, conn):
        self._conn = conn

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, _sql):
        if self._conn.select_error is not None:
            raise self._conn.select_error

    def fetchone(self):
        return (1,)


class _FakeProbeConnection:
    """Dedicated probe connection double (TASK-P22-933)."""

    def __init__(self, ping_error=None, select_error=None):
        self.ping_error = ping_error
        self.select_error = select_error
        self.call_timeout = None
        self.closed = False

    def ping(self):
        if self.ping_error is not None:
            raise self.ping_error

    def cursor(self):
        return _FakeProbeCursor(self)

    def close(self):
        self.closed = True


class _FakeProbeManager:
    def __init__(self, connections):
        self._connections = list(connections)

    def get_effective_url(self):
        return "oracle+oracledb://user:pass@host:1521/service"


def _run_probe_bounded(health_module, manager, timeout=5.0):
    """Run one sync probe in a thread; fail instead of hanging on deadlock."""
    import threading

    thread = threading.Thread(
        target=health_module._run_probe_sync, args=(manager,), daemon=True
    )
    thread.start()
    thread.join(timeout=timeout)
    assert not thread.is_alive(), "probe deadlocked on _PROBE_CONNECTION_GUARD"
    assert not health_module._PROBE_CONNECTION_GUARD.locked()


def test_probe_dead_connection_ping_recovers_next_probe(monkeypatch):
    """TASK-P22-933 (a): ping DPY-4011 -> bounded return, guard released,
    next probe reopens and succeeds. Regression: the dead-connection
    close deadlocked on the non-reentrant guard."""
    from app.api import health as health_module

    dead = _FakeProbeConnection(
        ping_error=Exception("DPY-4011: the database or network closed the connection")
    )
    good = _FakeProbeConnection()
    manager = _FakeProbeManager([good])
    monkeypatch.setattr(health_module, "_PROBE_CONNECTION", dead)
    monkeypatch.setattr(
        health_module, "_open_probe_connection", lambda _mgr: manager._connections.pop(0)
    )

    _run_probe_bounded(health_module, manager)
    assert dead.closed is True
    assert health_module._LAST_PROBE["state"] is True

    # Next probe reuses the reopened connection and still succeeds.
    _run_probe_bounded(health_module, manager)
    assert health_module._LAST_PROBE["state"] is True


def test_probe_dead_connection_select_records_failure_and_recovers(monkeypatch, caplog):
    """TASK-P22-933 (b): SELECT DPY-4011 -> recorded DATABASE_UNREACHABLE,
    no traceback log, next probe recovers."""
    import logging

    from app.api import health as health_module

    dead = _FakeProbeConnection(
        select_error=Exception("DPY-4011: the database or network closed the connection")
    )
    good = _FakeProbeConnection()
    manager = _FakeProbeManager([good])
    monkeypatch.setattr(health_module, "_PROBE_CONNECTION", dead)
    monkeypatch.setattr(
        health_module, "_open_probe_connection", lambda _mgr: manager._connections.pop(0)
    )

    with caplog.at_level(_logging.WARNING, logger="app.api.health"):
        _run_probe_bounded(health_module, manager)

    assert dead.closed is True
    assert health_module._LAST_PROBE["state"] is False
    assert health_module._LAST_PROBE["detail"] == "DATABASE_UNREACHABLE"
    assert all(record.exc_info is None for record in caplog.records)

    _run_probe_bounded(health_module, manager)
    assert health_module._LAST_PROBE["state"] is True


@pytest.mark.asyncio
async def test_health_slow_probe_bounded_and_shared(monkeypatch):
    """TASK-P22-933 (c): slow cold probe -> bounded honest answer, and
    concurrent cold calls share one probe (no stampede)."""
    import asyncio

    from fastapi import Response

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    monkeypatch.setattr(health_module.db_manager, "db_available", True, raising=False)

    calls = 0

    async def slow_probe():
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.05)
        health_module._LAST_PROBE = {
            "state": False,
            "evidence": "SELECT 1 failed (TimeoutError)",
            "checked_at": time.monotonic(),
            "observed_at": health_module._observed_at(),
            "detail": "probe_timeout",
            "error": "storage_unavailable",
        }

    monkeypatch.setattr(health_module, "_run_probe", slow_probe)

    responses = [Response(), Response()]
    results = await asyncio.gather(
        health_module.health_liveness(responses[0]),
        health_module.health_liveness(responses[1]),
    )
    assert calls == 1
    assert all(r.status_code == 503 for r in responses)
    assert all(result.status == "degraded" for result in results)


@pytest.mark.asyncio
async def test_readiness_db_failure_logs_no_traceback(monkeypatch, caplog):
    """TASK-P22-933 (d): readiness DB failure logs error type only."""
    import logging
    from contextlib import asynccontextmanager

    from fastapi import HTTPException

    from app.api import health as health_module

    @asynccontextmanager
    async def failing_connection():
        raise Exception("DPY-4011: the database or network closed the connection")
        yield  # pragma: no cover

    monkeypatch.setattr(
        health_module.db_manager, "connection", failing_connection, raising=False
    )

    with caplog.at_level(_logging.WARNING, logger="app.api.health"):
        with pytest.raises(HTTPException) as excinfo:
            await health_module.health_readiness()

    assert excinfo.value.status_code == 503
    db_records = [
        r for r in caplog.records if "readiness database probe failed" in r.getMessage()
    ]
    assert db_records
    assert all(record.exc_info is None for record in db_records)


@pytest.mark.asyncio
async def test_health_cold_start_no_url_async_fallback(monkeypatch):
    """TASK-P22-661 CI fix: no effective Oracle URL (sqlite/test double)
    cold start answers from the real async SELECT on the event loop,
    not the thread/new-loop fallback that raised RuntimeError in CI
    run 51650474758 and left checked_at=0."""
    from contextlib import asynccontextmanager

    from fastapi import Response

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    monkeypatch.setattr(health_module.db_manager, "db_available", True, raising=False)
    monkeypatch.setattr(
        health_module.db_manager, "get_effective_url", lambda: None, raising=False
    )

    class _Cursor:
        async def fetchone(self):
            return {1: 1}

    class _Conn:
        async def execute(self, _sql):
            return _Cursor()

    @asynccontextmanager
    async def fake_connection():
        yield _Conn()

    monkeypatch.setattr(
        health_module.db_manager, "connection", fake_connection, raising=False
    )

    response = Response()
    result = await health_module.health_liveness(response)
    assert response.status_code in (None, 200)
    assert result.status == "ok"
    assert result.database_connected is True
    assert health_module._LAST_PROBE["checked_at"] > 0


@pytest.mark.asyncio
async def test_probe_generic_exception_records_failure(monkeypatch):
    """TASK-P22-661 CI fix: a generic probe exception records a failure
    with checked_at updated instead of leaving 0 / false probe_stale."""
    from contextlib import asynccontextmanager

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(
        health_module.db_manager, "get_effective_url", lambda: None, raising=False
    )

    @asynccontextmanager
    async def failing_connection():
        raise RuntimeError("boom")
        yield  # pragma: no cover

    monkeypatch.setattr(
        health_module.db_manager, "connection", failing_connection, raising=False
    )

    await health_module._run_probe()
    assert health_module._LAST_PROBE["state"] is False
    assert health_module._LAST_PROBE["detail"] == "DATABASE_UNREACHABLE"
    assert health_module._LAST_PROBE["error"] == "RuntimeError"
    assert health_module._LAST_PROBE["checked_at"] > 0


@pytest.mark.asyncio
async def test_health_cold_cancel_one_caller_other_succeeds(monkeypatch):
    """Muse 3 NEEDS WORK: cancelling one cold caller must not cancel
    the shared probe for the other caller."""
    import asyncio

    from fastapi import Response

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    monkeypatch.setattr(health_module.db_manager, "db_available", True, raising=False)

    async def slow_probe():
        await asyncio.sleep(0.05)
        health_module._LAST_PROBE = {
            "state": True,
            "evidence": "SELECT 1 succeeded",
            "checked_at": time.monotonic(),
            "observed_at": health_module._observed_at(),
            "detail": None,
            "error": None,
        }

    monkeypatch.setattr(health_module, "_run_probe", slow_probe)

    first = asyncio.create_task(health_module.health_liveness(Response()))
    second = asyncio.create_task(health_module.health_liveness(Response()))
    await asyncio.sleep(0.01)
    first.cancel()
    with pytest.raises(asyncio.CancelledError):
        await first
    result = await second
    assert result.status == "ok"
    assert health_module._LAST_PROBE["checked_at"] > 0


@pytest.mark.asyncio
async def test_health_no_url_cleanup_hang_bounded(monkeypatch):
    """Muse 3 NEEDS WORK: hanging connection cleanup must not hang
    /health past the probe bound."""
    import asyncio

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )
    monkeypatch.setattr(
        health_module.db_manager, "get_effective_url", lambda: None, raising=False
    )
    monkeypatch.setattr(health_module, "HEALTH_PROBE_WAIT_SECONDS", 0.2)

    class _Cursor:
        async def fetchone(self):
            return {1: 1}

    class _Conn:
        async def execute(self, _sql):
            return _Cursor()

    class _Ctx:
        async def __aenter__(self):
            return _Conn()

        async def __aexit__(self, *exc):
            await asyncio.sleep(10)
            return False

    monkeypatch.setattr(
        health_module.db_manager, "connection", lambda: _Ctx(), raising=False
    )

    start = time.monotonic()
    await asyncio.wait_for(health_module._run_probe(), timeout=2.0)
    assert time.monotonic() - start < 1.0
    assert health_module._LAST_PROBE["state"] is True


@pytest.mark.asyncio
async def test_probe_no_dsn_runtime_error_records_failure_without_connection(
    monkeypatch,
):
    """TASK-P22-661 CI run 51656888951: get_effective_url RuntimeError
    (no/invalid DSN, fail-closed) must record an honest failure once
    and must not call connection(), which re-raises the same error."""
    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {
            "state": False,
            "evidence": "no probe yet",
            "checked_at": 0.0,
            "observed_at": None,
            "detail": "probe_pending",
            "error": "storage_unavailable",
        },
    )

    def _no_url():
        raise RuntimeError("No database URL configured.")

    def _connection_must_not_be_called():
        raise AssertionError("connection() called into the same raise")

    monkeypatch.setattr(
        health_module.db_manager, "get_effective_url", _no_url, raising=False
    )
    monkeypatch.setattr(
        health_module.db_manager,
        "connection",
        _connection_must_not_be_called,
        raising=False,
    )
    await health_module._run_probe()
    assert health_module._LAST_PROBE["state"] is False
    assert health_module._LAST_PROBE["checked_at"] > 0
    assert health_module._LAST_PROBE["detail"] == "DATABASE_UNREACHABLE"
    assert health_module._LAST_PROBE["error"] == "RuntimeError"


def test_sanitize_probe_error_masks_key_value_secrets():
    """Muse 17 NEEDS WORK 8048162767: key=value credentials in probe
    exception text must be redacted, not only DSN userinfo."""
    from app.api.health import _sanitize_probe_error

    msg = _sanitize_probe_error(
        RuntimeError(
            "connect failed password=hunter2 pwd='s3cret' token=abc123 "
            "api_key: xyz secret=\"shh\" "
            "oracle+oracledb://USER:pw@host:1522/?service_name=X"
        )
    )
    for leaked in ("hunter2", "s3cret", "abc123", "xyz", "shh", "USER:pw"):
        assert leaked not in msg
    assert "password=***" in msg
    assert len(msg) <= 200


# --- Forge second slice (hub #5223): bounded sync connect, guard-busy
# cache/logging, pool 5+5/300+pool_timeout, status connected truth ---
import logging as _logging
from contextlib import asynccontextmanager as _asynccontextmanager

from app.api import health as health_module
from app.memory import oracle_logon_gate as gate
from app.memory.db import forge_pool_kwargs

# --- (c) pool bound -------------------------------------------------------

def test_pool_defaults_bounded(monkeypatch):
    for name in (
        "FORGE_DB_POOL_SIZE",
        "FORGE_DB_MAX_OVERFLOW",
        "FORGE_DB_POOL_RECYCLE",
        "FORGE_DB_POOL_TIMEOUT",
    ):
        monkeypatch.delenv(name, raising=False)
    assert forge_pool_kwargs() == {
        "pool_pre_ping": True,
        "pool_size": 5,
        "max_overflow": 5,
        "pool_recycle": 300,
        "pool_timeout": 2,
    }


def test_pool_env_overrides_clamped_and_invalid_falls_back(monkeypatch):
    monkeypatch.setenv("FORGE_DB_POOL_SIZE", "999999")
    monkeypatch.setenv("FORGE_DB_MAX_OVERFLOW", "-50")
    monkeypatch.setenv("FORGE_DB_POOL_RECYCLE", "999999999")
    monkeypatch.setenv("FORGE_DB_POOL_TIMEOUT", "inf")
    kwargs = forge_pool_kwargs()
    assert kwargs["pool_size"] == 10
    assert kwargs["max_overflow"] == 0
    assert kwargs["pool_recycle"] == 1800
    assert kwargs["pool_timeout"] == 2  # non-finite -> default, never inf

    monkeypatch.setenv("FORGE_DB_POOL_SIZE", "not-a-number")
    monkeypatch.setenv("FORGE_DB_POOL_TIMEOUT", "0")
    kwargs = forge_pool_kwargs()
    assert kwargs["pool_size"] == 5
    assert kwargs["pool_timeout"] == 0.1  # clamped, never unbounded/zero


# --- (a) bounded sync connect ----------------------------------------------

def test_sync_connect_attempt_is_hard_bounded_and_reaps_late(monkeypatch, tmp_path):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_CONNECT_TIMEOUT_SECONDS", "0.05")
    closed = []

    class _LateConn:
        def close(self):
            closed.append(True)

    def _slow_connect(**params):
        assert params["tcp_connect_timeout"] == 2
        time.sleep(0.3)
        return _LateConn()

    started = time.monotonic()
    with pytest.raises(gate.LogonGateConnectTimeout):
        gate.connect_oracle_sync(
            _slow_connect,
            {"tcp_connect_timeout": 2},
            agent="forge",
            attempts=1,
            total_budget_seconds=1.0,
        )
    # Caller released at the attempt bound, not after the stalled logon.
    assert time.monotonic() - started < 0.25
    # The abandoned attempt's late connection is reaped, not leaked.
    deadline = time.monotonic() + 2.0
    while not closed and time.monotonic() < deadline:
        time.sleep(0.02)
    assert closed == [True]


def test_sync_connect_success_and_error_type_preserved(monkeypatch, tmp_path):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    sentinel = object()
    assert (
        gate.connect_oracle_sync(
            lambda **params: sentinel, {}, agent="forge", attempts=1
        )
        is sentinel
    )

    def _fail(**params):
        raise RuntimeError("logon failed password=hunter2secret")

    with pytest.raises(RuntimeError):
        gate.connect_oracle_sync(_fail, {}, agent="forge", attempts=1)
    # Error text reaching logs is redacted by the health sanitizer.
    sanitized = health_module._sanitize_probe_error(
        RuntimeError("logon failed password=hunter2secret")
    )
    assert "hunter2secret" not in sanitized


# --- (b) guard-busy cache/logging ------------------------------------------

def _seed_probe(**overrides):
    now = time.monotonic()
    probe = {
        "state": True,
        "evidence": "SELECT 1 succeeded",
        "checked_at": now - 30.0,
        "attempt_at": now - 30.0,
        "last_success_at": now - 30.0,
        "observed_at": health_module._observed_at(),
        "detail": None,
        "error": None,
    }
    probe.update(overrides)
    health_module._LAST_PROBE = probe
    return probe


def test_guard_busy_records_attempt_and_preserves_last_success(caplog):
    seeded = _seed_probe()
    health_module._LAST_BUSY_LOG_AT = 0.0
    assert health_module._PROBE_CONNECTION_GUARD.acquire(blocking=False)
    try:
        with caplog.at_level(_logging.WARNING, logger=health_module.logger.name):
            health_module._run_probe_sync(object())
            first = dict(health_module._LAST_PROBE)
            health_module._run_probe_sync(object())
            second = dict(health_module._LAST_PROBE)
    finally:
        health_module._PROBE_CONNECTION_GUARD.release()

    assert first["detail"] == "probe_busy"
    assert first["state"] is False  # never faked as fresh success
    assert first["checked_at"] > seeded["checked_at"]  # attempt advances
    assert second["checked_at"] >= first["checked_at"]
    assert first["last_success_at"] == seeded["last_success_at"]
    assert second["last_success_at"] == seeded["last_success_at"]
    busy_logs = [r for r in caplog.records if "probe busy" in r.getMessage()]
    assert len(busy_logs) == 1  # throttled, not silent and not spammy


# --- (d) status/health connected truthfulness -------------------------------

def test_probe_connected_transitions():
    now = time.monotonic()
    _seed_probe(checked_at=now, attempt_at=now, last_success_at=now)
    assert health_module._probe_database_connected(now) == (True, None, 0.0)

    _seed_probe(
        checked_at=now - 120.0,
        attempt_at=now - 120.0,
        last_success_at=now - 120.0,
    )
    connected, detail, stale = health_module._probe_database_connected(now)
    assert connected is False and detail == "probe_stale" and stale >= 120.0

    for detail_name in ("probe_busy", "probe_timeout", "probe_pending"):
        _seed_probe(
            state=False,
            checked_at=now,
            attempt_at=now,
            detail=detail_name,
            error="storage_unavailable",
        )
        connected, detail, _ = health_module._probe_database_connected(now)
        assert connected is False and detail == detail_name

    _seed_probe(
        state=False,
        checked_at=now,
        attempt_at=now,
        detail="DATABASE_UNREACHABLE",
        error="OperationalError",
    )
    connected, detail, _ = health_module._probe_database_connected(now)
    assert connected is False and detail == "DATABASE_UNREACHABLE"


class _CountManager:
    def __init__(self, count=None, fail=False):
        self._count = count
        self._fail = fail

    @_asynccontextmanager
    async def connection(self):
        if self._fail:
            raise RuntimeError("count read failed")
        count = self._count

        class _Conn:
            async def execute(self, _stmt):
                class _Cur:
                    async def fetchone(self):
                        return (count,)

                return _Cur()

        yield _Conn()


def _run_detailed(monkeypatch, manager):
    monkeypatch.setattr(health_module, "db_manager", manager)
    monkeypatch.setattr(
        health_module.deep_ai_universe, "check_health", lambda: True
    )
    monkeypatch.setattr(
        health_module.production_monitor, "get_system_metrics", lambda: {}
    )
    monkeypatch.setattr(
        health_module.production_monitor,
        "check_alerts",
        lambda: health_module.AlertStatus(has_active_alerts=False, alerts=[]),
    )
    return asyncio.run(health_module.health_detailed())


def test_status_connected_follows_probe_not_task_count(monkeypatch):
    now = time.monotonic()
    _seed_probe(checked_at=now, attempt_at=now, last_success_at=now)
    result = _run_detailed(monkeypatch, _CountManager(fail=True))
    assert result.database["connected"] is True
    assert result.database["task_count_known"] is False
    assert result.database["total_tasks_recorded"] == 0

    _seed_probe(
        state=False,
        checked_at=now,
        attempt_at=now,
        detail="probe_busy",
        error="storage_unavailable",
    )
    result = _run_detailed(monkeypatch, _CountManager(count=7))
    assert result.database["connected"] is False
    assert result.database["detail"] == "probe_busy"
    assert result.database["task_count_known"] is True
    assert result.database["total_tasks_recorded"] == 7
@pytest.mark.asyncio
async def test_probe_worker_and_warm_refresh_share_one_probe(monkeypatch):
    """Slice B: worker routes through _ensure_probe_refresh."""
    import asyncio as _asyncio

    from app.api import health as health_module

    calls = 0

    async def _slow_probe():
        nonlocal calls
        calls += 1
        await _asyncio.sleep(0.05)

    monkeypatch.setattr(health_module, "_run_probe", _slow_probe)
    monkeypatch.setattr(health_module, "_PROBE_TASK", None)
    monkeypatch.setattr(health_module, "_PROBE_WORKER_TASK", None)
    monkeypatch.setattr(health_module, "HEALTH_PROBE_CACHE_SECONDS", 0.01)
    health_module.start_probe_worker(health_module.db_manager)
    try:
        refresh = health_module._ensure_probe_refresh()
        await refresh
        assert calls == 1
    finally:
        health_module.stop_probe_worker()


@pytest.mark.asyncio
async def test_probe_timeout_preserves_newer_success(monkeypatch):
    """Slice B: timeout must not overwrite a newer success."""
    import asyncio as _asyncio
    import time as _time

    from app.api import health as health_module

    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {"state": False, "evidence": "old", "checked_at": 1.0,
         "observed_at": None, "detail": "probe_pending",
         "error": "storage_unavailable"},
    )
    monkeypatch.setattr(health_module, "HEALTH_PROBE_WAIT_SECONDS", 0.01)

    class _Mgr:
        db_available = True

        def get_effective_url(self):
            return "oracle+oracledb://u:p@host:1522/?service_name=X"

    def _slow_sync(manager, run_id=None):
        _time.sleep(0.2)

    monkeypatch.setattr(health_module, "db_manager", _Mgr())
    monkeypatch.setattr(health_module, "_run_probe_sync", _slow_sync)
    task = _asyncio.create_task(health_module._run_probe())
    await _asyncio.sleep(0.005)
    health_module._LAST_PROBE = {
        "state": True, "evidence": "SELECT 1 succeeded",
        "checked_at": _time.monotonic(), "observed_at": None,
        "detail": None, "error": None,
    }
    await task
    assert health_module._LAST_PROBE["state"] is True


def test_probe_acquire_failure_skip_logged_and_counted(monkeypatch, caplog):
    """Slice B: guard-busy skip is counted and logged."""
    import logging

    from app.api import health as health_module

    monkeypatch.setattr(health_module, "_PROBE_ACQUIRE_SKIP_COUNT", 0)
    assert health_module._PROBE_CONNECTION_GUARD.acquire(blocking=False)
    try:
        with caplog.at_level(logging.WARNING):
            health_module._run_probe_sync(health_module.db_manager)
    finally:
        health_module._PROBE_CONNECTION_GUARD.release()
    assert health_module._PROBE_ACQUIRE_SKIP_COUNT == 1
    assert "connection guard busy" in caplog.text


@pytest.mark.asyncio
async def test_late_sync_thread_cannot_overwrite_newer_success(monkeypatch):
    """Muse 3 NEEDS WORK: real sequence, timed-out run then newer run."""
    import asyncio as _asyncio
    import time as _time

    from app.api import health as health_module

    monkeypatch.setattr(health_module, "HEALTH_PROBE_WAIT_SECONDS", 0.05)
    monkeypatch.setattr(
        health_module,
        "_LAST_PROBE",
        {"state": False, "evidence": "old", "checked_at": 1.0,
         "observed_at": None, "detail": "probe_pending",
         "error": "storage_unavailable"},
    )

    class _Mgr:
        db_available = True

        def get_effective_url(self):
            return "oracle+oracledb://u:p@host:1522/?service_name=X"

    calls = {"n": 0}

    def _sync(manager, run_id=None):
        calls["n"] += 1
        if calls["n"] == 1:
            _time.sleep(0.2)  # late thread from timed-out run
            if run_id is None or run_id == health_module._CURRENT_PROBE_RUN_ID:
                health_module._LAST_PROBE = {
                    "state": False, "evidence": "late",
                    "checked_at": _time.monotonic(), "observed_at": None,
                    "detail": "DATABASE_UNREACHABLE",
                    "error": "OperationalError",
                }
        else:
            health_module._LAST_PROBE = {
                "state": True, "evidence": "SELECT 1 succeeded",
                "checked_at": _time.monotonic(), "observed_at": None,
                "detail": None, "error": None,
            }

    monkeypatch.setattr(health_module, "db_manager", _Mgr())
    monkeypatch.setattr(health_module, "_run_probe_sync", _sync)
    await health_module._run_probe()  # times out at 0.05s
    await health_module._run_probe()  # real newer run, succeeds fast
    assert health_module._LAST_PROBE["state"] is True
    await _asyncio.sleep(0.25)  # late thread finishes
    assert health_module._LAST_PROBE["state"] is True


def test_probe_skip_counter_lock_reset_exposed(monkeypatch):
    from app.api import health as health_module
    health_module.reset_probe_acquire_skip_count()
    assert health_module.probe_acquire_skip_count() == 0
    assert health_module._PROBE_CONNECTION_GUARD.acquire(blocking=False)
    try:
        health_module._run_probe_sync(health_module.db_manager)
    finally:
        health_module._PROBE_CONNECTION_GUARD.release()
    assert health_module.probe_acquire_skip_count() == 1
    health_module.reset_probe_acquire_skip_count()
    assert health_module.probe_acquire_skip_count() == 0


def test_m16_timeout_stale_success_not_preserved():
    import pathlib
    source = pathlib.Path(__file__).resolve().parents[2].joinpath("app/api/health.py").read_text()
    assert '_LAST_PROBE.get("state") is True and _checked > _start_checked_at' in source
    assert "OverflowError" in source
