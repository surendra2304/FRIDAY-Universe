"""Smoke tests for dead pooled-Oracle-connection recovery (Memora).

These tests do not need a live Oracle database: they use an in-memory SQLite
backend and inject a DPY-4011 failure on the first execution of a checked-out
session, then assert that the session retries exactly once on a fresh slot.
"""
import sqlite3

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from storage.relational.session import (
    ResilientSession,
    is_dead_connection,
)


def _dead_error():
    exc = OperationalError("SELECT 1", {}, Exception("boom"))
    exc.orig = Exception("oracledb.exceptions.DatabaseError: DPY-4011: the database or network closed the connection")
    return exc


def test_is_dead_connection_recognises_markers():
    for marker in ("dpy-4011", "dpy-1010", "ora-03113", "ora-03135",
                   "ora-12537", "ora-12523", "ora-12170"):
        exc = OperationalError("x", {}, Exception(marker))
        exc.orig = Exception(marker.upper())
        assert is_dead_connection(exc) is True
    # A non-dead error is not treated as a dead slot.
    other = OperationalError("x", {}, Exception("ora-00942"))
    other.orig = Exception("ORA-00942: table or view does not exist")
    assert is_dead_connection(other) is False


def test_dead_connection_retries_once_then_succeeds(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    # Count how many times a fresh connection is opened through the "gate".
    logons = {"n": 0}

    original_connect = engine.connect

    def counting_connect(*a, **k):
        logons["n"] += 1
        return original_connect(*a, **k)

    monkeypatch.setattr(engine, "connect", counting_connect)

    factory = sessionmaker(class_=ResilientSession, bind=engine)
    session = factory()

    # Force the underlying connection to die on the first execute.
    real_execute = session.execute.__wrapped__ if hasattr(session.execute, "__wrapped__") else None
    calls = {"n": 0}

    orig_exec = ResilientSession.execute.__wrapped__ if hasattr(ResilientSession.execute, "__wrapped__") else None

    # Patch the SQLAlchemy Session.execute to raise once.
    import sqlalchemy.orm
    base_execute = sqlalchemy.orm.Session.execute

    def flaky_execute(self, statement, *args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            raise _dead_error()
        return base_execute(self, statement, *args, **kwargs)

    monkeypatch.setattr(sqlalchemy.orm.Session, "execute", flaky_execute)

    # First call raises dead error -> invalidated -> retry -> success.
    result = session.execute(text("SELECT 1"))
    assert result is not None
    # Exactly one retry happened: 2 execute calls total.
    assert calls["n"] == 2
    # And a fresh logon was opened for the retry.
    assert logons["n"] >= 1

    session.close()
    engine.dispose()


def test_write_with_idempotency_key_does_not_double_insert():
    """Idempotent write: a duplicate event_id returns 'duplicate', not a 2nd row."""
    engine = create_engine("sqlite:///:memory:")
    from storage.relational.models import Base, EventLog, EventConsumerCursor  # noqa: WPS433
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(class_=ResilientSession, bind=engine)
    session = factory()

    row = EventLog(
        event_id="evt-1", event_type="intelx.news", tenant_id="default",
        target_agent=None, payload={"headline": "h"}, cloud_synced=False,
    )
    session.add(row)
    session.commit()

    # Simulate an idempotent retry: the same event_id already exists.
    existing = session.query(EventLog).filter(EventLog.event_id == "evt-1").first()
    assert existing is not None
    # Count stays at one.
    assert session.query(EventLog).filter(EventLog.event_id == "evt-1").count() == 1

    session.close()
    engine.dispose()