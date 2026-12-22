"""Cold-path database connect policy.

Production incident follow-up (2026-12-22): a refused Oracle listener cost one
request 78.8 s before returning 503 because the DSN carried
``(retry_count=20)(retry_delay=3)`` inside the oracledb driver, and a cold
service created every pooled connection on the first burst.  These tests pin
the bounded retry, the DSN cleanup, the fast honest error mapping and the
startup pool pre-warm.
"""

from __future__ import annotations

import asyncio
import json
import socket
import time
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import event
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from futuris.api.app import app
from futuris.api.errors import storage_error_response
from futuris.infra.config import settings
from futuris.storage import db as storage_db
from futuris.storage.db import install_sqlite_pragmas
from futuris.storage.models import Base, ForecastModel

API_KEY = "coldpath_test_key_0123456789abcde"


def _unused_tcp_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _seed_forecast(index: int) -> ForecastModel:
    as_of = datetime.now(UTC) - timedelta(minutes=index)
    return ForecastModel(
        forecast_id=uuid4(),
        target=f"service:coldpath:{index}",
        as_of=as_of,
        horizon=timedelta(hours=24),
        expires_at=as_of + timedelta(hours=24),
        prediction=100.0,
        range_lower=90.0,
        range_upper=110.0,
        probability=0.5,
        confidence="medium",
        model_version="coldpath:v1",
        assumptions=[],
        review_at=as_of + timedelta(hours=6),
        status="active",
        drivers=[],
        model_metadata={},
    )


@asynccontextmanager
async def _asgi_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
        headers={"X-API-Key": API_KEY},
    ) as client:
        yield client


def test_driver_retry_loop_is_stripped_from_the_dsn() -> None:
    dsn = (
        "oracle+oracledb://u:p@(description=(retry_count=20)(retry_delay=3)"
        "(address=(protocol=tcps)(port=1521)(host=h))(connect_data=(service_name=s)))"
    )
    out = storage_db.normalize_database_url(dsn)
    assert out.startswith("oracle+oracledb_async://")
    assert "retry_count" not in out
    assert "retry_delay" not in out
    assert "(address=(protocol=tcps)(port=1521)(host=h))" in out


def test_transient_connect_error_classification() -> None:
    assert storage_db.is_transient_connect_error(
        Exception("DPY-6005: cannot connect to database\nDPY-6000: Listener refused connection")
    )
    assert storage_db.is_transient_connect_error(Exception("ORA-12523: TNS listener could not find"))
    assert not storage_db.is_transient_connect_error(Exception("ORA-01017: invalid credential"))


@pytest.mark.asyncio
async def test_refused_connect_retries_with_backoff_then_succeeds() -> None:
    calls: list[object] = []

    async def fake_connect(**params: object) -> object:
        calls.append(params.get("tcp_connect_timeout"))
        if len(calls) < 3:
            raise OperationalError(
                "connect",
                {},
                Exception("DPY-6005: cannot connect to database\nDPY-6000: Listener refused connection"),
            )
        return object()

    started = time.monotonic()
    conn = await storage_db.connect_with_bounded_retry(
        fake_connect,
        {"user": "u", "tcp_connect_timeout": 2},
        attempts=3,
        backoff_seconds=0.05,
        total_budget_seconds=2.0,
    )
    elapsed = time.monotonic() - started
    assert conn is not None
    assert len(calls) == 3
    # two backoffs: 0.05 + 0.10
    assert elapsed >= 0.1
    assert elapsed < 1.0


@pytest.mark.asyncio
async def test_refused_connect_gives_up_within_the_total_budget() -> None:
    calls: list[int] = []

    async def always_refuse(**params: object) -> object:
        calls.append(1)
        raise Exception("DPY-6005: cannot connect to database\nDPY-6000: Listener refused connection")

    started = time.monotonic()
    with pytest.raises(Exception):
        await storage_db.connect_with_bounded_retry(
            always_refuse,
            {"tcp_connect_timeout": 2},
            attempts=3,
            backoff_seconds=0.02,
            total_budget_seconds=1.0,
        )
    elapsed = time.monotonic() - started
    assert len(calls) == 3
    assert elapsed < 0.5


@pytest.mark.asyncio
async def test_non_transient_auth_error_is_not_retried() -> None:
    calls: list[int] = []

    async def auth_failure(**params: object) -> object:
        calls.append(1)
        raise Exception("ORA-01017: invalid credential or not authorized")

    with pytest.raises(Exception):
        await storage_db.connect_with_bounded_retry(
            auth_failure, {"tcp_connect_timeout": 2}, backoff_seconds=0.01
        )
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_real_refused_connect_fails_fast_and_maps_to_retryable_503(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pytest.importorskip("oracledb")
    monkeypatch.setattr(storage_db, "DB_CONNECT_BACKOFF_SECONDS", 0.02)
    port = _unused_tcp_port()
    engine = storage_db.create_db_engine(
        f"oracle+oracledb://u:p@127.0.0.1:{port}/svc",
        pool_size=1,
        max_overflow=0,
        pool_timeout=2,
        pool_pre_ping=True,
    )
    try:
        started = time.monotonic()
        with pytest.raises(OperationalError) as excinfo:
            async with engine.connect():
                pass
        elapsed = time.monotonic() - started
    finally:
        await engine.dispose()

    assert elapsed < 4.0, f"refused connect took {elapsed:.2f}s"
    response = storage_error_response(excinfo.value)
    assert response.status_code == 503
    body = json.loads(response.body)
    assert body["error"]["code"] == "storage_unavailable"
    assert body["error"]["details"]["retryable"] is True
    assert "retry" in body["error"]["details"]["remediation"].lower()
    assert "127.0.0.1" not in response.body.decode()
    assert "password" not in response.body.decode().lower()


@pytest.mark.asyncio
async def test_warm_pool_prefills_and_burst_creates_no_new_connections(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{tmp_path / 'warm.db'}",
        pool_size=3,
        max_overflow=0,
        pool_timeout=2,
    )
    install_sqlite_pragmas(engine)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        session.add_all([_seed_forecast(i) for i in range(5)])
        await session.commit()
    await engine.dispose()  # simulate a fresh startup pool
    monkeypatch.setattr(storage_db, "engine", engine)
    monkeypatch.setattr(storage_db, "async_session_factory", factory)
    monkeypatch.setattr(settings, "FUTURIS_API_KEY", API_KEY)
    try:
        result = await storage_db.warm_pool(target_connections=3, budget_seconds=2.0)
        assert result == {"requested": 3, "warmed": 3, "pending": 0, "failed": 0}
        assert engine.pool.checkedin() == 3
        assert engine.pool.checkedout() == 0

        new_connects: list[int] = []
        event.listen(engine.sync_engine, "connect", lambda *args: new_connects.append(1))
        async with _asgi_client() as client:
            responses = await asyncio.gather(
                *(client.get("/v1/forecasts?limit=3") for _ in range(10))
            )
        assert [r.status_code for r in responses] == [200] * 10
        assert new_connects == [], "warm burst opened fresh DB connections"
        assert engine.pool.checkedin() == 3
        assert engine.pool.checkedout() == 0
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_warm_pool_is_bounded_and_never_raises_when_connect_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FailingEngine:
        pool = None

        async def connect(self):  # noqa: ANN201
            raise OperationalError(
                "connect",
                {},
                Exception("DPY-6005: cannot connect to database\nDPY-6000: Listener refused connection"),
            )

    monkeypatch.setattr(storage_db, "engine", _FailingEngine())
    started = time.monotonic()
    result = await storage_db.warm_pool(target_connections=2, budget_seconds=0.1)
    elapsed = time.monotonic() - started
    assert elapsed < 1.0
    assert result["requested"] == 0
    assert result["warmed"] == 0
