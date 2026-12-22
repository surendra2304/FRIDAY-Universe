"""Pool discipline on GET /v1/forecasts and the health/status probes.

Production incident 2026-12-22: every GET /v1/forecasts answered 503
``server_busy`` after the 15 s pool checkout timeout while the process held
zero Oracle sockets.  Cancelled DB operations (the self-healing status budget
and the paced universe refresh) had leaked every connection slot in the
SQLAlchemy async pool, so a listing request had nothing to check out.

These tests use a real file-backed SQLite async engine with a deliberately
tiny QueuePool so pool behaviour (checkout, release, timeout) is exercised for
real, not mocked.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

import futuris.api.deps as deps
from futuris.api.app import app
from futuris.infra.config import settings
from futuris.storage import db as storage_db
from futuris.storage.db import install_sqlite_pragmas
from futuris.storage.models import Base, ForecastModel

API_KEY = "pool_test_key_0123456789abcdef"


def _seed_forecast(index: int) -> ForecastModel:
    as_of = datetime.now(UTC) - timedelta(minutes=index)
    return ForecastModel(
        forecast_id=uuid4(),
        target=f"service:pooltest:{index}",
        as_of=as_of,
        horizon=timedelta(hours=24),
        expires_at=as_of + timedelta(hours=24),
        prediction=100.0,
        range_lower=90.0,
        range_upper=110.0,
        probability=0.5,
        confidence="medium",
        model_version="pooltest:v1",
        assumptions=[],
        review_at=as_of + timedelta(hours=6),
        status="active",
        drivers=[],
        model_metadata={},
    )


@asynccontextmanager
async def _api_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
        headers={"X-API-Key": API_KEY},
    ) as client:
        yield client


@pytest_asyncio.fixture
async def make_pool_storage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> AsyncGenerator[Callable[..., Any], None]:
    """Build a throwaway SQLite engine with a tiny QueuePool and install it.

    The process-wide storage and the request-scoped session factory are both
    pointed at this engine, so API requests really check out pooled
    connections through ``futuris.api.deps.get_db_session``.
    """
    engines: list[AsyncEngine] = []

    async def _make(
        *,
        pool_size: int = 2,
        max_overflow: int = 0,
        pool_timeout: float = 5.0,
        seed: int = 3,
    ) -> AsyncEngine:
        engine = create_async_engine(
            f"sqlite+aiosqlite:///{tmp_path / f'pool_{len(engines)}.db'}",
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_timeout=pool_timeout,
        )
        engines.append(engine)
        install_sqlite_pragmas(engine)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
        if seed:
            async with factory() as session:
                session.add_all([_seed_forecast(i) for i in range(seed)])
                await session.commit()
        monkeypatch.setattr(storage_db, "engine", engine)
        monkeypatch.setattr(storage_db, "async_session_factory", factory)
        monkeypatch.setattr(settings, "FUTURIS_API_KEY", API_KEY)
        return engine

    yield _make
    for engine in engines:
        await engine.dispose()


@pytest.mark.asyncio
async def test_failed_db_call_releases_its_connection(make_pool_storage) -> None:
    """A handler error must roll back, close the session and return the slot."""
    engine = await make_pool_storage(pool_size=1, pool_timeout=0.3, seed=1)

    agen = deps.get_db_session()
    session = await agen.__anext__()
    await session.execute(text("SELECT 1"))
    assert engine.pool.checkedout() == 1

    with pytest.raises(RuntimeError):
        await agen.athrow(RuntimeError("handler failed"))

    assert engine.pool.checkedout() == 0, "the failed request kept its pooled connection"
    assert engine.pool.checkedin() == 1

    async with _api_client() as client:
        response = await client.get("/v1/forecasts?limit=1")
    assert response.status_code == 200, response.text
    assert response.headers["X-Total-Count"] == "1"
    assert engine.pool.checkedout() == 0


@pytest.mark.asyncio
async def test_repeated_calls_do_not_exhaust_the_pool(make_pool_storage) -> None:
    """25 sequential listings against pool_size=1 all answer 200."""
    engine = await make_pool_storage(pool_size=1, pool_timeout=0.3, seed=4)
    async with _api_client() as client:
        for attempt in range(25):
            response = await client.get("/v1/forecasts?limit=4")
            assert response.status_code == 200, f"call {attempt}: {response.text}"
            assert response.headers["X-Total-Count"] == "4"
            assert len(response.json()) == 4
            assert engine.pool.checkedout() == 0
    assert engine.pool.checkedin() == 1


@pytest.mark.asyncio
async def test_concurrent_burst_does_not_return_server_busy(make_pool_storage) -> None:
    """A burst of 16 concurrent listings never returns 503 server_busy."""
    engine = await make_pool_storage(pool_size=2, pool_timeout=5.0, seed=25)
    async with _api_client() as client:
        responses = await asyncio.gather(
            *(client.get("/v1/forecasts?limit=5") for _ in range(16))
        )
    codes = [r.status_code for r in responses]
    assert codes == [200] * 16, codes
    for response in responses:
        assert "server_busy" not in response.text
        assert response.headers["X-Total-Count"] == "25"
        assert len(response.json()) == 5
    assert engine.pool.checkedout() == 0


@pytest.mark.asyncio
async def test_genuine_pool_saturation_still_answers_honest_server_busy(
    make_pool_storage,
) -> None:
    """When every slot is really in use, the 503 shape is preserved."""
    engine = await make_pool_storage(pool_size=1, pool_timeout=0.2, seed=3)
    pool_before = engine.pool
    held = await engine.connect()
    try:
        await held.execute(text("SELECT 1"))
        async with _api_client() as client:
            busy = await client.get("/v1/forecasts?limit=3")
    finally:
        await held.close()

    assert busy.status_code == 503
    body = busy.json()
    assert body["error"]["code"] == "server_busy"
    assert "concurrency limit" in body["error"]["message"]
    assert body["success"] is False
    # Genuinely busy is not a lost pool: no rebuild happened.
    assert engine.pool is pool_before

    async with _api_client() as client:
        recovered = await client.get("/v1/forecasts?limit=3")
    assert recovered.status_code == 200, recovered.text
    assert recovered.headers["X-Total-Count"] == "3"


@pytest.mark.asyncio
async def test_forecast_list_gets_rows_and_total_in_one_query(make_pool_storage) -> None:
    """GET /v1/forecasts no longer runs a second COUNT query for the total."""
    engine = await make_pool_storage(pool_size=1, pool_timeout=0.3, seed=5)
    executed: list[str] = []

    def _record(conn, cursor, statement, parameters, context, executemany):  # noqa: ANN001
        executed.append(statement)

    event.listen(engine.sync_engine, "before_cursor_execute", _record)
    try:
        async with _api_client() as client:
            response = await client.get("/v1/forecasts?limit=2")
    finally:
        event.remove(engine.sync_engine, "before_cursor_execute", _record)

    assert response.status_code == 200, response.text
    assert len(response.json()) == 2
    assert response.headers["X-Total-Count"] == "5"
    selects = [sql for sql in executed if sql.lstrip().upper().startswith("SELECT")]
    listing = [sql for sql in selects if "count(*) OVER ()" in sql]
    assert len(listing) == 1, f"expected one window-count listing query: {selects}"
    assert not any("count(forecasts.forecast_id)" in sql for sql in selects), selects
    # The only other statement is the bounded selectin load of the listed rows'
    # evidence refs (same session, same connection).
    assert len(selects) <= 2, f"listing used {len(selects)} SELECTs: {selects}"


@pytest.mark.asyncio
async def test_forecast_list_empty_page_still_reports_total(make_pool_storage) -> None:
    """An offset past the last row returns no items and the true total."""
    await make_pool_storage(pool_size=1, pool_timeout=0.3, seed=3)
    async with _api_client() as client:
        response = await client.get("/v1/forecasts?limit=2&offset=10")
    assert response.status_code == 200, response.text
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "3"


@pytest.mark.asyncio
async def test_health_stays_fast_and_keeps_slow_schema_probe_running(
    monkeypatch: pytest.MonkeyPatch, health_storage
) -> None:
    """A hanging schema probe is left running, not cancelled, and /health is fast."""
    _ = health_storage
    release = asyncio.Event()
    cancelled = False

    async def _slow_verify() -> dict[str, object]:
        nonlocal cancelled
        try:
            await release.wait()
        except asyncio.CancelledError:
            cancelled = True
            raise
        return {"ready": True, "expected": 12, "present": 12, "missing": [], "error": None}

    monkeypatch.setattr(storage_db, "verify_schema", _slow_verify)
    monkeypatch.setattr(storage_db, "_SCHEMA_PROBE_TIMEOUT_SECONDS", 0.2)

    started = time.monotonic()
    async with _api_client() as client:
        first = await client.get("/health")
    elapsed = time.monotonic() - started

    assert elapsed < 1.5, f"/health took {elapsed:.2f}s with a hanging schema probe"
    assert first.status_code == 503
    body = first.json()
    assert body["status"] == "degraded"
    assert body["storage"]["pending"] is True
    assert body["capabilities"]["storage"]["detail"] == "STORAGE_CHECK_PENDING"
    assert cancelled is False, "the slow schema probe was cancelled"

    release.set()
    async with _api_client() as client:
        second = await client.get("/health")
    assert second.status_code == 200, second.text
    assert second.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_stale_stuck_schema_probe_is_abandoned_and_health_recovers(
    monkeypatch: pytest.MonkeyPatch, health_storage
) -> None:
    """A probe hung past its max age is replaced, so /health cannot stay 503 forever."""
    _ = health_storage
    never = asyncio.Event()

    async def _stuck_verify() -> dict[str, object]:
        await never.wait()
        return {"ready": False, "expected": 0, "present": 0, "missing": [], "error": "late"}

    async def _ready_verify() -> dict[str, object]:
        return {"ready": True, "expected": 12, "present": 12, "missing": [], "error": None}

    monkeypatch.setattr(storage_db, "verify_schema", _stuck_verify)
    monkeypatch.setattr(storage_db, "_SCHEMA_PROBE_TIMEOUT_SECONDS", 0.1)
    monkeypatch.setattr(storage_db, "_SCHEMA_PROBE_MAX_AGE_SECONDS", 0.05)
    monkeypatch.setattr(storage_db, "_schema_probe_task", None)
    monkeypatch.setattr(storage_db, "_schema_probe_started", 0.0)

    async with _api_client() as client:
        first = await client.get("/health")
    assert first.status_code == 503
    assert first.json()["storage"]["pending"] is True

    await asyncio.sleep(0.1)
    monkeypatch.setattr(storage_db, "verify_schema", _ready_verify)
    async with _api_client() as client:
        second = await client.get("/health")
    assert second.status_code == 200, second.text
    assert second.json()["status"] == "ok"
