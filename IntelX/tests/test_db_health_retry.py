"""IntelX health DB probe retries transient listener refusals with a small backoff."""
import asyncio
from types import SimpleNamespace

import pytest

import intelx.db.session as session_mod


class _FakeSession:
    def __init__(self, exc=None):
        self._exc = exc

    async def __aenter__(self):
        if self._exc is not None:
            raise self._exc
        return self

    async def __aexit__(self, *args):
        return False

    def get_bind(self):
        return SimpleNamespace(dialect=SimpleNamespace(name="oracle"))

    async def execute(self, _statement):
        return SimpleNamespace(scalar=lambda: 1)


def _factory(errors):
    calls = {"n": 0}

    def make():
        def create():
            i = calls["n"]
            calls["n"] += 1
            return _FakeSession(errors[i] if i < len(errors) else None)
        return create
    return make, calls


@pytest.mark.asyncio
async def test_health_db_retries_transient_refusal_then_succeeds(monkeypatch):
    make, calls = _factory([Exception("DPY-6005: cannot connect to database")] * 2)
    monkeypatch.setattr(session_mod, "get_sessionmaker", make)
    async def _no_sleep(_delay):
        return None
    monkeypatch.setattr(session_mod.asyncio, "sleep", _no_sleep)
    assert await session_mod.check_database_health() is True
    assert calls["n"] == 3


@pytest.mark.asyncio
async def test_health_db_fails_fast_on_non_transient_error(monkeypatch):
    make, calls = _factory([Exception("ORA-01017: invalid username/password")])
    monkeypatch.setattr(session_mod, "get_sessionmaker", make)
    assert await session_mod.check_database_health() is False
    assert calls["n"] == 1


@pytest.mark.asyncio
async def test_health_db_returns_false_after_three_transient_failures(monkeypatch):
    make, calls = _factory([Exception("DPY-6000: Listener refused connection")] * 3)
    monkeypatch.setattr(session_mod, "get_sessionmaker", make)
    async def _no_sleep(_delay):
        return None
    monkeypatch.setattr(session_mod.asyncio, "sleep", _no_sleep)
    assert await session_mod.check_database_health() is False
    assert calls["n"] == 3
