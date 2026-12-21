"""A render retry is queued only when its conditional update changes one row."""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy.dialects import sqlite

from app import main


class RetrySession:
    def __init__(self, rowcount):
        self.rowcount = rowcount
        self.commits = self.rollbacks = 0

    def get(self, model, job_id):
        assert model is main.RenderJob
        return SimpleNamespace(id=job_id, status="failed", attempts=1)

    def execute(self, statement):
        self.statement = statement
        return SimpleNamespace(rowcount=self.rowcount)

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def test_render_retry_resets_old_attempt_timestamps(monkeypatch):
    monkeypatch.setattr(main, "settings", SimpleNamespace(worker_max_attempts=3))
    db = RetrySession(rowcount=1)
    assert main.retry_render_job(7, db) == {"job_id": 7, "status": "queued"}
    sql = db.statement.compile(dialect=sqlite.dialect())
    assert "render_jobs.attempts = " in str(sql)
    assert "started_at" in sql.params and sql.params["started_at"] is None
    assert "completed_at" in sql.params and sql.params["completed_at"] is None
    assert (db.commits, db.rollbacks) == (1, 0)


def test_stale_render_retry_does_not_claim_success(monkeypatch):
    monkeypatch.setattr(main, "settings", SimpleNamespace(worker_max_attempts=3))
    db = RetrySession(rowcount=0)
    with pytest.raises(HTTPException) as caught:
        main.retry_render_job(7, db)
    assert caught.value.status_code == 409
    assert (db.commits, db.rollbacks) == (0, 1)
