"""A cancellation can never fall through into the archived research lookup."""

from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from intelx.api import router
from intelx.core.enums import RunOutcome, RunStatus


def test_cancel_missing_run_returns_404_without_lookup(monkeypatch):
    _exercise_cancel(monkeypatch, run=None)


def test_cancel_owned_run_still_commits_and_returns_receipt(monkeypatch):
    _exercise_cancel(
        monkeypatch,
        run=SimpleNamespace(id="owned-run", created_by="fixture-owner", status=RunStatus.RETRIEVING),
    )


def _exercise_cancel(monkeypatch, run):
    from intelx.db import session

    calls = []

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return None

        async def execute(self, statement):
            calls.append("load")
            assert len(calls) == 1, "cancel unexpectedly ran a research lookup"
            return SimpleNamespace(scalar_one_or_none=lambda: run)

        async def commit(self):
            calls.append("commit")

    monkeypatch.setattr(session, "get_sessionmaker", lambda: Session)
    app = FastAPI()
    app.include_router(router.root_api_router)
    app.dependency_overrides[router.get_friday_api_key] = lambda: SimpleNamespace(
        name="fixture-owner", role="service"
    )
    response = TestClient(app).post("/v1/task/execute", json={
        "action": "cancel", "payload": {"run_id": "owned-run" if run else "missing-run"},
    })
    if run is None:
        assert response.status_code == 404, response.text
        assert response.json() == {"detail": "Research task not found"}
        assert calls == ["load"]
        return
    assert response.status_code == 200, response.text
    assert response.json()["receipt"]["requested_action"] == "cancel"
    assert response.json()["receipt"]["verification_evidence"]["run_id"] == "owned-run"
    assert run.status == RunStatus.CANCELLED
    assert run.outcome == RunOutcome.CANCELLED
    assert calls == ["load", "commit"]
