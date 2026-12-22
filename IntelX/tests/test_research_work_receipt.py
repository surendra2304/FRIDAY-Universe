"""Isolated HTTP tests for the administrator-only operational receipt."""

from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, insert
from sqlalchemy.exc import SQLAlchemyError

from intelx.api.v1 import endpoints
from intelx.core.enums import ApiKeyRole, RunStatus


def _client(credential, connection=None, database_error=False):
    app = FastAPI()
    app.include_router(endpoints.router, prefix="/api/v1")
    calls = []

    async def principal():
        if credential is None:
            raise HTTPException(status_code=401)
        return credential

    class FakeAsyncSession:
        async def execute(self, statement):
            calls.append(statement)
            if database_error:
                raise SQLAlchemyError("fixture-private-record-content")
            return connection.execute(statement)

    app.dependency_overrides[endpoints.get_current_api_key] = principal
    app.dependency_overrides[endpoints.get_db_session] = FakeAsyncSession
    return TestClient(app), calls


def _key(role=ApiKeyRole.ADMIN, active=True, revoked=False):
    return SimpleNamespace(role=role, is_active=active, revoked=revoked, name="fixture")


PATH = "/api/v1/admin/research-work"


def test_research_work_receipt_permission_denials_do_not_query_work():
    for credential, status in [
        (None, 401),
        (_key(role=ApiKeyRole.MEMBER), 403),
        (_key(active=False), 403),
        (_key(revoked=True), 403),
    ]:
        client, calls = _client(credential)
        assert client.get(PATH).status_code == status
        assert calls == []


def test_research_work_receipt_real_sql_counts_without_exposing_rows():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False})
    with engine.begin() as cx:
        endpoints.ResearchRun.__table__.create(cx)
        client, calls = _client(_key(), connection=cx)
        empty = client.get(PATH)
        assert empty.status_code == 200
        assert empty.headers["cache-control"] == "no-store"
        assert empty.json()["status"] == "no_tracked_work_at_observation"
        assert empty.json()["quiescence"] == "not_established"
        assert empty.json()["queued"] == empty.json()["nonterminal"] == 0

        cx.execute(insert(endpoints.ResearchRun.__table__), [
            {"id": "fixture-1", "objective": "fixture-private-1", "status": RunStatus.QUEUED},
            {"id": "fixture-2", "objective": "fixture-private-2", "status": RunStatus.DISCOVERING},
            {"id": "fixture-3", "objective": "fixture-private-3", "status": RunStatus.REVIEW_REQUIRED},
            {"id": "fixture-4", "objective": "fixture-private-4", "status": RunStatus.COMPLETED},
            {"id": "fixture-5", "objective": "fixture-private-5", "status": RunStatus.CANCELLED},
            {"id": "fixture-6", "objective": "fixture-private-6", "status": RunStatus.FAILED},
        ])
        loaded = client.get(PATH)
        assert loaded.status_code == 200
        assert loaded.json()["status"] == "work_tracked"
        assert loaded.json()["queued"] == 1
        assert loaded.json()["nonterminal"] == 3
        assert loaded.json()["quiescence"] == "not_established"
        assert loaded.json()["observed_at"]
        assert "fixture-" not in loaded.text
        assert len(calls) == 2 and all(stmt.is_select for stmt in calls)


def test_research_work_receipt_database_failure_is_unknown_not_idle():
    client, calls = _client(_key(), database_error=True)
    response = client.get(PATH)
    assert response.status_code == 503
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {
        "scope": "tracked_research_runs",
        "quiescence": "not_established",
        "status": "unknown",
        "queued": None,
        "nonterminal": None,
        "observed_at": None,
    }
    assert "fixture-" not in response.text
    assert len(calls) == 1
