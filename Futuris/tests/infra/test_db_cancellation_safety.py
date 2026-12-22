"""Regression tests for cancellation-safe DB work in Futuris.

The 2026-12-22 incident: the status budget wrapped DB checks in
``asyncio.wait_for`` and the paced universe refresh wrapped a DB-writing
coroutine in one too.  Cancelling a task during a pool checkout / commit lost
the SQLAlchemy async pool connection slot permanently; enough cancellations
starved the pool and every GET /v1/forecasts answered 503 ``server_busy``
after 15 s with zero database sockets open.

These tests pin the three defences: no cancellation of DB checks, reuse of a
slow check's result on the next pass, and starved-pool rebuild only when slots
are actually missing.
"""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from futuris.core import universe_forecasting as uf
from futuris.infra import self_healing
from futuris.storage import db as storage_db


class _FakePool:
    def __init__(self, size: int, checked_out: int) -> None:
        self._size = size
        self._checked_out = checked_out

    def size(self) -> int:
        return self._size

    def checkedout(self) -> int:
        return self._checked_out

    def checkedin(self) -> int:
        return 0

    def status(self) -> str:
        return "fake pool status"


class _FakeEngine:
    def __init__(self, pool: _FakePool) -> None:
        self.pool = pool
        self.disposed = 0

    async def dispose(self) -> None:
        self.disposed += 1


@pytest.mark.asyncio
async def test_starved_pool_is_rebuilt_only_when_slots_are_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Timeout with fewer checked out than pool_size means lost slots -> rebuild."""
    starved = _FakeEngine(_FakePool(size=10, checked_out=0))
    monkeypatch.setattr(storage_db, "engine", starved)
    assert await storage_db.recover_starved_pool("test") is True
    assert starved.disposed == 1

    busy = _FakeEngine(_FakePool(size=10, checked_out=10))
    monkeypatch.setattr(storage_db, "engine", busy)
    assert await storage_db.recover_starved_pool("test") is False
    assert busy.disposed == 0


@pytest.mark.asyncio
async def test_slow_status_check_is_not_cancelled_and_is_reused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A check past the budget keeps running; the next pass uses its result."""
    supervisor = self_healing.SelfHealingSupervisor()
    release = asyncio.Event()
    calls = 0
    cancelled = False

    async def _slow_database() -> self_healing.SubsystemCheck:
        nonlocal calls, cancelled
        calls += 1
        try:
            await release.wait()
        except asyncio.CancelledError:
            cancelled = True
            raise
        return self_healing.SubsystemCheck("database", "ok", "connection ok", "live")

    monkeypatch.setattr(supervisor, "check_database", _slow_database)
    monkeypatch.setattr(self_healing, "STATUS_MEASUREMENT_BUDGET_SECONDS", 0.1)

    first = await supervisor._measure()
    db_first = next(s for s in first["subsystems"] if s["subsystem"] == "database")
    assert db_first["state"] == "unknown"
    assert cancelled is False, "status budget cancelled a running DB check"
    assert calls == 1

    release.set()
    monkeypatch.setattr(self_healing, "STATUS_MEASUREMENT_BUDGET_SECONDS", 1.0)
    second = await supervisor._measure()
    db_second = next(s for s in second["subsystems"] if s["subsystem"] == "database")
    assert db_second["state"] == "ok"
    assert calls == 1, "the finished background check should be reused, not re-run"


@pytest.mark.asyncio
async def test_paced_pass_does_not_cancel_a_target_that_runs_past_budget(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A target past the budget finishes instead of being cancelled mid-write."""
    cancelled = False
    completed = 0

    async def _slow_generate(target, *, session=None, model_budget_seconds=None):  # noqa: ANN001
        nonlocal cancelled, completed
        try:
            await asyncio.sleep(0.05)
        except asyncio.CancelledError:
            cancelled = True
            raise
        completed += 1
        return SimpleNamespace(target=target)

    monkeypatch.setattr(uf, "generate_universe_forecast", _slow_generate)
    sink: dict[str, object] = {}
    generated = await uf._paced_pass(
        session=object(), targets=["a", "b"], budget_seconds=0.01, sink=sink
    )

    assert generated == 1
    assert completed == 1
    assert cancelled is False, "paced pass cancelled a target mid-write"
    assert "a" in sink and "b" not in sink
