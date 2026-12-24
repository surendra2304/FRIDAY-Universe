"""Verify the actual FRIDAY engine's session budget without an Oracle logon."""
from contextlib import ExitStack

import pytest
import sqlalchemy
from sqlalchemy.exc import TimeoutError

from friday.core import oracle


def test_oracle_engine_pool_is_bounded_and_shared_per_dsn(monkeypatch):
    # Keep real SQLAlchemy queue semantics, but substitute an in-memory local
    # database. No credentials, listener, or additional Oracle sessions.
    real_create_engine = sqlalchemy.create_engine
    calls = []

    def local_engine(url, **kwargs):
        calls.append((url, kwargs))
        # The test shortens only the timeout, asserting the production value
        # first so the exhaustion test does not waste five seconds.
        assert kwargs["pool_timeout"] == 5
        return real_create_engine("sqlite://", **{**kwargs, "pool_timeout": 0.02})

    monkeypatch.setattr(sqlalchemy, "create_engine", local_engine)
    monkeypatch.setattr(oracle, "_ENGINES", {})
    monkeypatch.setattr(oracle, "require_database_url", lambda url: url or "fake-oracle-dsn")

    engine = oracle.get_engine(create_schema=False)
    try:
        assert oracle.get_engine(create_schema=False) is engine
        assert len(calls) == 1
        assert calls[0][1]["pool_size"] == 2
        assert calls[0][1]["max_overflow"] == 1
        assert calls[0][1]["pool_pre_ping"] is True
        assert calls[0][1]["pool_use_lifo"] is True

        with ExitStack() as stack:
            for _ in range(3):
                stack.enter_context(engine.connect())
            assert engine.pool.checkedout() == 3
            with pytest.raises(TimeoutError):
                engine.connect()

        assert engine.pool.checkedout() == 0
        assert engine.pool.checkedin() == 2
        assert engine.pool.overflow() == 0
    finally:
        engine.dispose()
