"""Synthetic Forge health generation races; no database, secrets, or network."""
import asyncio
import threading
import time
from contextlib import asynccontextmanager
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.responses import Response

from app.api import health


class Connection:
    def __init__(self, *, blocked=None, release=None, dead_ping=False, dead_query=False):
        self.blocked = blocked
        self.release = release
        self.dead_ping = dead_ping
        self.dead_query = dead_query
        self.closed = False

    def ping(self):
        if self.dead_ping:
            raise RuntimeError("synthetic dead socket")

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def execute(self, sql):
        assert sql == "SELECT 1 FROM DUAL"
        if self.dead_query:
            raise RuntimeError("synthetic query failure")

    def fetchone(self):
        if self.blocked is not None:
            self.blocked.set()
            assert self.release.wait(3), "test never released synthetic driver"
        return (1,)

    def close(self):
        self.closed = True


@pytest.fixture(autouse=True)
def isolated_health(monkeypatch):
    monkeypatch.setattr(health, "_LAST_PROBE", {
        "state": False, "evidence": "no probe yet", "checked_at": 0.0,
        "observed_at": None, "detail": "probe_pending", "error": "storage_unavailable",
    })
    monkeypatch.setattr(health, "_PROBE_CONNECTION", None)
    monkeypatch.setattr(health, "_CURRENT_PROBE_RUN_ID", 0)
    monkeypatch.setattr(health, "_NEXT_PROBE_RUN_ID", 0, raising=False)
    monkeypatch.setattr(health, "_PROBE_TASK", None)
    monkeypatch.setattr(health, "_PROBE_WORKER_TASK", None)
    monkeypatch.setattr(health, "db_manager", SimpleNamespace(
        db_available=True, get_effective_url=lambda: "fixture",
    ))


def get_health():
    app = FastAPI()
    app.include_router(health.health_router)
    return TestClient(app).get("/health")


def test_timed_out_generation_cannot_reuse_id_or_publish_after_new_failure(monkeypatch):
    started, release, finished = threading.Event(), threading.Event(), threading.Event()
    ids = []
    old = Connection(blocked=started, release=release)
    real_sync = health._run_probe_sync
    monkeypatch.setattr(health, "_open_probe_connection", lambda _: old)
    monkeypatch.setattr(health, "HEALTH_PROBE_WAIT_SECONDS", 0.08)

    def worker(manager, run_id):
        ids.append(run_id)
        if len(ids) > 1:
            raise RuntimeError("synthetic new generation failure")
        try:
            real_sync(manager, run_id)
        finally:
            finished.set()

    monkeypatch.setattr(health, "_run_probe_sync", worker)

    async def scenario():
        try:
            await health._run_probe()
            assert started.is_set()
            assert health._LAST_PROBE["detail"] == "probe_timeout"
            await health._run_probe()
            assert health._LAST_PROBE["detail"] == "DATABASE_UNREACHABLE"
        finally:
            release.set()
        assert await asyncio.to_thread(finished.wait, 2)

    asyncio.run(scenario())
    response = get_health()
    assert response.status_code == 503
    assert response.json()["capabilities"]["database"]["detail"] == "DATABASE_UNREACHABLE"
    assert ids[1] > ids[0]


def test_superseded_timeout_cannot_overwrite_new_success(monkeypatch):
    started, release, finished = threading.Event(), threading.Event(), threading.Event()
    real_sync = health._run_probe_sync
    ids = []
    monkeypatch.setattr(health, "_open_probe_connection", lambda _: Connection())
    monkeypatch.setattr(health, "HEALTH_PROBE_WAIT_SECONDS", 0.15)

    def worker(manager, run_id):
        ids.append(run_id)
        if len(ids) == 1:
            started.set()
            try:
                assert release.wait(3)
            finally:
                finished.set()
        else:
            real_sync(manager, run_id)

    monkeypatch.setattr(health, "_run_probe_sync", worker)

    async def scenario():
        first = asyncio.create_task(health._run_probe())
        try:
            assert await asyncio.to_thread(started.wait, 1)
            await health._run_probe()
            assert health._LAST_PROBE["state"] is True
            await first
        finally:
            release.set()
        assert await asyncio.to_thread(finished.wait, 2)

    asyncio.run(scenario())
    assert get_health().status_code == 200


def test_cancelled_generation_cannot_publish_from_late_worker(monkeypatch):
    started, release, finished = threading.Event(), threading.Event(), threading.Event()
    old = Connection(blocked=started, release=release)
    real_sync = health._run_probe_sync
    monkeypatch.setattr(health, "_open_probe_connection", lambda _: old)
    monkeypatch.setattr(health, "_LAST_PROBE", {
        "state": False, "evidence": "prior failure", "checked_at": time.monotonic(),
        "observed_at": health._observed_at(), "detail": "DATABASE_UNREACHABLE", "error": "RuntimeError",
    })

    def worker(*args):
        try:
            real_sync(*args)
        finally:
            finished.set()

    monkeypatch.setattr(health, "_run_probe_sync", worker)

    async def scenario():
        task = asyncio.create_task(health._run_probe())
        try:
            assert await asyncio.to_thread(started.wait, 1)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        finally:
            release.set()
        assert await asyncio.to_thread(finished.wait, 2)

    asyncio.run(scenario())
    assert get_health().status_code == 503


def test_worker_and_cold_liveness_share_one_probe(monkeypatch):
    calls = []

    async def scenario():
        started, release = asyncio.Event(), asyncio.Event()

        async def fake_probe():
            calls.append(None)
            started.set()
            await release.wait()
            health._LAST_PROBE = {
                "state": True, "evidence": "SELECT 1 succeeded", "checked_at": time.monotonic(),
                "observed_at": health._observed_at(), "detail": None, "error": None,
            }

        monkeypatch.setattr(health, "_run_probe", fake_probe)
        health.start_probe_worker(health.db_manager)
        worker = health._PROBE_WORKER_TASK
        caller = None
        try:
            await asyncio.wait_for(started.wait(), 1)
            response = Response()
            caller = asyncio.create_task(health.health_liveness(response))
            await asyncio.sleep(0.01)
            release.set()
            result = await asyncio.wait_for(caller, 1)
            assert result.database_connected is True
            assert len(calls) == 1
        finally:
            release.set()
            health.stop_probe_worker()
            if caller is not None:
                await asyncio.gather(caller, return_exceptions=True)
            await asyncio.gather(worker, return_exceptions=True)

    asyncio.run(scenario())


@pytest.mark.parametrize("dead_ping,dead_query", [(True, False), (False, True)])
def test_locked_close_and_replacement_preserve_main_dead_connection_recovery(
    monkeypatch, dead_ping, dead_query,
):
    bad, replacement = Connection(dead_ping=dead_ping, dead_query=dead_query), Connection()
    health._PROBE_CONNECTION = bad
    monkeypatch.setattr(health, "_open_probe_connection", lambda _: replacement)
    asyncio.run(health._run_probe())
    assert bad.closed
    if dead_query:
        assert get_health().status_code == 503
        asyncio.run(health._run_probe())
    assert health._PROBE_CONNECTION is replacement
    assert get_health().status_code == 200


def test_same_loop_async_cold_probe_and_bounded_cleanup_are_preserved(monkeypatch):
    class Healthy:
        db_available = True

        def get_effective_url(self):
            return None

        @asynccontextmanager
        async def connection(self):
            class Conn:
                async def execute(self, _):
                    class Cursor:
                        async def fetchone(self):
                            return {"answer": 1}
                    return Cursor()
            yield Conn()
            await cleanup_gate.wait()

    async def scenario():
        nonlocal cleanup_gate
        cleanup_gate = asyncio.Event()
        response = Response()
        started = time.monotonic()
        try:
            result = await asyncio.wait_for(health.health_liveness(response), 0.5)
            assert result.database_connected is True
            assert time.monotonic() - started < 0.5
        finally:
            cleanup_gate.set()
            await asyncio.sleep(0)

    cleanup_gate = None
    monkeypatch.setattr(health, "db_manager", Healthy())
    monkeypatch.setattr(health, "HEALTH_PROBE_WAIT_SECONDS", 0.05)
    asyncio.run(scenario())
