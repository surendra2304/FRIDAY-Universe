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


def test_explicit_lookup_keeps_short_and_literal_terms_scoped(monkeypatch):
    executed = []

    class FixtureResult:
        def scalars(self):
            return self
        def all(self):
            return []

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

    @app.post("/tasks")
    async def task(body: dict, request: Request):
        return await execute_task(body, request, api_key=Row(name="fixture", role="operator"))

    client = TestClient(app)
    def query(payload):
        return client.post("/tasks", json={"action": "research", "payload": payload})

    for bad in (None, 23, ["AI"], {"topic": "AI"}, "  ", "___%%", "x" * 1001):
        response = query({"query": bad})
        assert response.status_code == 422, response.text
    assert executed == []

    for keyword, bound in (("AI", "AI"), ("A_%", "A/_/%"), ("తెలుగు", "తెలుగు")):
        response = query({"query": keyword})
        assert response.status_code == 200, response.text
        assert response.json()["result"]["lookup"]["query_mode"] == "keyword_match"
        sql = executed[-1].compile()
        assert "LIKE" in str(sql) and "ESCAPE '/'" in str(sql)
        assert bound in sql.params.values()
        assert "fixture" in sql.params.values()

    response = query({"query": "Macro intelligence"})
    assert response.json()["result"]["lookup"]["query_mode"] == "keyword_match"
    assert "LIKE" in str(executed[-1].compile())

    response = query({})
    assert response.json()["result"]["lookup"]["query_mode"] == "recent_scoped_runs"
    assert "LIKE" not in str(executed[-1].compile())


def test_malformed_citation_references_do_not_become_evidence(monkeypatch):
    claim = Row(id="c", source_id="source", status="active", text="Synthetic claim",
                quote="Synthetic quote", span_start=0, span_end=10, document_id="doc")
    source = Row(id="source", location="https://example.test/source",
                 title="Synthetic source", publisher="Fixture", trust_tier="fixture")

    source_rows = [source]

    class FixtureResult:
        def __init__(self, rows):
            self.rows = rows

        def scalars(self):
            return self

        def all(self):
            return self.rows

    claim_rows = [claim]

    class FixtureSession:
        def __init__(self, refs, conclusion="Synthetic finding", confidence=0.95):
            self.responses = iter([
                ["run"], claim_rows, [Row(conclusion=conclusion, confidence=confidence, claim_ids_json=refs)],
                source_rows,
            ])

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            pass

        async def execute(self, statement):
            return FixtureResult(next(self.responses))

    app = FastAPI()

    @app.post("/tasks")
    async def task(body: dict, request: Request):
        return await execute_task(body, request, api_key=Row(name="fixture", role="operator"))

    client = TestClient(app, raise_server_exceptions=False)
    payload = {"action": "lookup", "payload": {"query": "fixture"}}
    for refs in ({"c": True}, "c", 17, ["c", None], ["c", " "]):
        monkeypatch.setattr(db_session, "get_sessionmaker", lambda: lambda: FixtureSession(refs))
        response = client.post("/tasks", json=payload)
        assert response.status_code == 200, response.text
        outcome = response.json()["result"]
        assert outcome["citations_count"] == 0
        assert outcome["sources"] == [] and outcome["provenance_chain"] == []

    # A source reference alone does not make a blank or malformed conclusion evidence.
    for conclusion, confidence in ((None, 0.95), ("  ", 0.95), (17, 0.95),
                                   ("Synthetic finding", None), ("Synthetic finding", True),
                                   ("Synthetic finding", float("nan")), ("Synthetic finding", 1.1)):
        monkeypatch.setattr(db_session, "get_sessionmaker",
                            lambda: lambda: FixtureSession(["c"], conclusion, confidence))
        response = client.post("/tasks", json=payload)
        assert response.status_code == 200, response.text
        outcome = response.json()["result"]
        assert outcome["citations_count"] == 0
        assert outcome["sources"] == [] and outcome["provenance_chain"] == []

    for invalid_location in (None, " ", 17, {"url": "https://example.test/source"}):
        source.location = invalid_location
        monkeypatch.setattr(db_session, "get_sessionmaker", lambda: lambda: FixtureSession(["c"]))
        malformed = client.post("/tasks", json=payload)
        assert malformed.status_code == 200, malformed.text
        outcome = malformed.json()["result"]
        assert outcome["citations_count"] == 0
        assert outcome["sources"] == [] and outcome["provenance_chain"] == []

    source.location = "https://example.test/source"
    monkeypatch.setattr(db_session, "get_sessionmaker", lambda: lambda: FixtureSession(["c", "c"]))
    response = client.post("/tasks", json=payload)
    assert response.status_code == 200, response.text
    outcome = response.json()["result"]
    assert outcome["citations_count"] == 1
    assert outcome["provenance_chain"][0]["claim_id"] == "c"
    assert outcome["sources"][0]["url"] == outcome["provenance_chain"][0]["source_url"] == source.location

    # Result adapters can serialize an ID on one row but return a UUID on
    # another, and a retried source batch can contain repeats.
    from uuid import uuid4

    source.id = uuid4()
    claim.source_id = str(source.id)
    malformed_source = Row(**(vars(source) | {"location": " "}))
    source_rows[:] = [source, source, malformed_source]
    recovered = client.post("/tasks", json=payload)
    assert recovered.status_code == 200, recovered.text
    result = recovered.json()["result"]
    assert result["citations_count"] == 1
    assert result["sources"][0]["id"] == str(source.id)
    assert result["sources"][0]["url"] == source.location
    assert result["provenance_chain"][0]["source_url"] == source.location

    # Conflicting records for one source ID cannot establish a citation.
    conflicting = Row(**(vars(source) | {"location": "https://example.test/other"}))
    for rows in ([source, conflicting], [conflicting, source]):
        source_rows[:] = rows
        response = client.post("/tasks", json=payload)
        assert response.status_code == 200, response.text
        outcome = response.json()["result"]
        assert outcome["citations_count"] == 0
        assert outcome["sources"] == [] and outcome["provenance_chain"] == []
        assert outcome["findings_count"] == 1
    source_rows[:] = [source]
    recovered = client.post("/tasks", json=payload)
    assert recovered.status_code == 200
    assert recovered.json()["result"]["citations_count"] == 1

    # Repeated claim rows can be harmless retries or conflicting evidence.
    # Conflicts must never produce a citation or duplicate provenance.
    conflicting_claim = Row(**(vars(claim) | {"text": "Contradictory synthetic claim"}))
    for rows in ([claim, conflicting_claim], [conflicting_claim, claim]):
        claim_rows[:] = rows
        response = client.post("/tasks", json=payload)
        assert response.status_code == 200, response.text
        outcome = response.json()["result"]
        assert outcome["findings_count"] == 1
        assert outcome["citations_count"] == 0
        assert outcome["sources"] == [] and outcome["provenance_chain"] == []
    claim_rows[:] = [claim, claim]
    recovered = client.post("/tasks", json=payload)
    assert recovered.status_code == 200
    outcome = recovered.json()["result"]
    assert outcome["citations_count"] == 1
    assert len(outcome["provenance_chain"]) == 1
    # Stored finding text is not proof if the referenced claim contains
    # no usable statement. Keep the finding as inference, not evidence.
    for invalid in (None, "", "  ", 42, {"claim": "synthetic"}):
        claim_rows[:] = [Row(**(vars(claim) | {"text": invalid}))]
        response = client.post("/tasks", json=payload)
        assert response.status_code == 200, response.text
        result = response.json()["result"]
        assert result["findings_count"] == 1
        assert result["citations_count"] == 0
        assert result["sources"] == [] and result["provenance_chain"] == []
    claim_rows[:] = [claim]
    recovered = client.post("/tasks", json=payload)
    assert recovered.status_code == 200
    assert recovered.json()["result"]["citations_count"] == 1
