"""Persistence contract for the task ledger (SQLite is test-only here)."""
from __future__ import annotations

import sys
from contextlib import ExitStack
from pathlib import Path

import pytest
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.exc import TimeoutError

CORE_SRC = Path(__file__).resolve().parents[1] / "apps" / "core" / "src"
if str(CORE_SRC) not in sys.path:
    sys.path.insert(0, str(CORE_SRC))

from friday.core import oracle
from friday.core.oracle import task_records_table
from friday_core.task_records import OracleTaskRecordStore


def test_records_survive_store_recreation_and_keep_lifecycle():
    engine = create_engine("sqlite://")
    task_records_table.create(engine)
    first = OracleTaskRecordStore(engine=engine)
    first.create("task_persist_001", "research", "")
    first.record_assignment("task_persist_001", "intelx", "news")
    first.record_dispatch("task_persist_001")
    first.record_completion("task_persist_001", {"items": ["one"]})

    second = OracleTaskRecordStore(engine=engine)
    record = second.get("task_persist_001")
    assert record is not None
    assert record.status == "completed"
    assert record.result == {"items": ["one"]}
    assert [transition[2] for transition in record.history] == [
        "submitted", "assigned", "dispatched", "completed"
    ]
    assert second.report()["by_agent"] == {"intelx": 1}
    engine.dispose()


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
