"""Canonical lookup diagnostics must respect the caller's scope."""
import json
from types import SimpleNamespace as Row

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from intelx.api.router import execute_task
from intelx.db import session as db_session


def test_lookup_census_is_only_queried_and_reported_for_admin(monkeypatch):
    executed = []

    class FixtureResult:
        def scalars(self):
            return self

        def all(self):
            return []  # no scoped matches, even though the store is populated

        def scalar_one(self):
            return 913  # synthetic global count

    class FixtureSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            pass

        async def execute(self, statement):
            executed.append(statement)
            return FixtureResult()

    monkeypatch.setattr(db_session, "get_sessionmaker", lambda: FixtureSession)
    app = FastAPI()

    @app.post("/tasks/{fixture_role}")
    async def task(fixture_role: str, body: dict, request: Request):
        return await execute_task(body, request, api_key=Row(name="fixture", role=fixture_role))

    client = TestClient(app)
    payload = {"action": "research", "payload": {"query": "fixture observation"}}

    scoped = client.post("/tasks/operator", json=payload)
    assert scoped.status_code == 200
    scoped_payload = scoped.json()
    assert scoped_payload["status"] == "SUCCESS"
    assert scoped_payload["result"]["lookup"]["matched_run_ids"] == []
    assert scoped_payload["result"]["lookup"]["store_census"] == {}
    assert scoped_payload["result"]["lookup"]["store_census_scope"] == "not_exposed"
    assert "913" not in json.dumps(scoped_payload)
    assert len(executed) == 1  # no global census queries for a scoped caller

    admin = client.post("/tasks/admin", json=payload)
    assert admin.status_code == 200
    admin_payload = admin.json()
    assert admin_payload["result"]["lookup"]["store_census"]["research_runs"] == 913
    assert admin_payload["result"]["lookup"]["store_census_scope"] == "global_admin"
    assert "913" in admin_payload["summary"]
    assert len(executed) == 9  # one scoped lookup plus one admin lookup and seven counts
