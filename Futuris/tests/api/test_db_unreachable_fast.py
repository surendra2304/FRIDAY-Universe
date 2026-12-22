"""Forced-failure: unreachable database must answer fast, honestly and retryably.

Uses a copy of the engine pointed at a refused localhost port.  The live DSN
setting is never touched.
"""

from __future__ import annotations

import asyncio
import json
import socket
import time
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from futuris.api.app import app
from futuris.infra.config import settings
from futuris.storage import db as storage_db

API_KEY = "unreachable_test_key_0123456789abc"
BOUND_SECONDS = 5.0


def _unused_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@asynccontextmanager
async def _asgi_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
        headers={"X-API-Key": API_KEY},
    ) as client:
        yield client


@pytest.fixture
def bad_engine(monkeypatch: pytest.MonkeyPatch):
    """Install a copy engine whose listener port is closed (connect refused)."""
    pytest.importorskip("oracledb")
    monkeypatch.setattr(storage_db, "DB_CONNECT_BACKOFF_SECONDS", 0.02)
    port = _unused_tcp_port()
    engine = storage_db.create_db_engine(
        f"oracle+oracledb://u:p@127.0.0.1:{port}/svc",
        pool_size=10,
        max_overflow=0,
        pool_timeout=5,
        pool_pre_ping=True,
    )
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(storage_db, "engine", engine)
    monkeypatch.setattr(storage_db, "async_session_factory", factory)
    monkeypatch.setattr(settings, "FUTURIS_API_KEY", API_KEY)
    return engine


@pytest.mark.asyncio
async def test_forecasts_returns_fast_honest_retryable_503_when_db_unreachable(
    bad_engine,
) -> None:
    started = time.monotonic()
    async with _asgi_client() as client:
        response = await client.get("/v1/forecasts?limit=5")
    elapsed = time.monotonic() - started

    assert elapsed < BOUND_SECONDS, f"unreachable DB took {elapsed:.2f}s"
    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "storage_unavailable"
    assert body["error"]["details"]["retryable"] is True
    assert body["error"]["details"]["retry_after_seconds"] == 2
    assert "retry" in body["error"]["details"]["remediation"].lower()
    assert "127.0.0.1" not in response.text
    assert "password" not in response.text.lower()


@pytest.mark.asyncio
async def test_cold_burst_against_refused_listener_all_fail_fast(bad_engine) -> None:
    async def one(client: httpx.AsyncClient) -> tuple[int, float, str]:
        started = time.monotonic()
        response = await client.get("/v1/forecasts?limit=5")
        return response.status_code, time.monotonic() - started, response.json()["error"]["code"]

    wall_start = time.monotonic()
    async with _asgi_client() as client:
        results = await asyncio.gather(*(one(client) for _ in range(10)))
    wall = time.monotonic() - wall_start

    assert wall < BOUND_SECONDS, f"cold burst wall time {wall:.2f}s"
    for code, elapsed, error_code in results:
        assert code == 503
        assert error_code == "storage_unavailable"
        assert elapsed < BOUND_SECONDS
    assert bad_engine.pool.checkedout() == 0


@pytest.mark.asyncio
async def test_health_reports_database_unreachable_fast_and_honestly(bad_engine) -> None:
    started = time.monotonic()
    async with _asgi_client() as client:
        first = await client.get("/health")
    elapsed = time.monotonic() - started

    assert elapsed < BOUND_SECONDS, f"/health took {elapsed:.2f}s"
    assert first.status_code == 503
    body = first.json()
    assert body["status"] == "degraded"
    assert body["storage"]["ready"] is False
    assert body["storage"]["error"] == "OperationalError"
    assert body["capabilities"]["storage"]["state"] == "unavailable"
    assert body["capabilities"]["storage"]["detail"] == "DATABASE_UNREACHABLE"
    assert body["dependencies"]["database"]["state"] == "unavailable"
    assert body["observed_at"]

    # A second poll is also fast and honest (no fake success, no hang).
    started = time.monotonic()
    async with _asgi_client() as client:
        second = await client.get("/health")
    assert time.monotonic() - started < BOUND_SECONDS
    assert second.status_code == 503
    assert second.json()["capabilities"]["storage"]["detail"] == "DATABASE_UNREACHABLE"


@pytest.mark.asyncio
async def test_lifespan_prewarms_the_pool(monkeypatch: pytest.MonkeyPatch, ready_storage) -> None:
    _ = ready_storage
    called: dict[str, bool] = {}

    async def quick_schema() -> dict[str, object]:
        return {"ready": True, "expected": 13, "present": 13, "missing": [], "error": None}

    async def fake_warm(*args: object, **kwargs: object) -> dict[str, int]:
        called["warm"] = True
        return {"requested": 0, "warmed": 0, "pending": 0, "failed": 0}

    monkeypatch.setattr(storage_db, "ensure_schema", quick_schema)
    monkeypatch.setattr(storage_db, "warm_pool", fake_warm)
    async with app.router.lifespan_context(app):
        pass
    assert called.get("warm") is True


@pytest.mark.asyncio
async def test_lifespan_does_not_hang_on_a_slow_database(
    monkeypatch: pytest.MonkeyPatch, ready_storage
) -> None:
    _ = ready_storage
    release = asyncio.Event()
    cancelled = False

    async def slow_schema() -> dict[str, object]:
        nonlocal cancelled
        try:
            await release.wait()
        except asyncio.CancelledError:
            cancelled = True
            raise
        return {"ready": True, "expected": 13, "present": 13, "missing": [], "error": None}

    async def fake_warm(*args: object, **kwargs: object) -> dict[str, int]:
        return {"requested": 0, "warmed": 0, "pending": 0, "failed": 0}

    monkeypatch.setattr(storage_db, "ensure_schema", slow_schema)
    monkeypatch.setattr(storage_db, "warm_pool", fake_warm)
    monkeypatch.setattr(storage_db, "STARTUP_DB_BUDGET_SECONDS", 0.2)

    started = time.monotonic()
    async with app.router.lifespan_context(app):
        entered = time.monotonic() - started
    assert entered < 1.5, f"startup blocked {entered:.2f}s on a slow database"
    assert cancelled is False, "startup cancelled DB schema work"

    release.set()
    await asyncio.sleep(0.05)
