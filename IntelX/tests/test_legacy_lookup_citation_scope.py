"""Legacy IntelX lookup's stored evidence boundary using a mocked read session."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from intelx.api.router import root_api_router, get_friday_api_key
from intelx.db import session as sessionmod
from intelx.db.models import ResearchRun, Claim, Finding, Source, Document, Chunk


@pytest.mark.parametrize(
    "mode,verified,source_count",
    [
        ("valid", True, 1),
        ("inferred", False, 0),
        ("disputed", False, 0),
        ("missing_source", False, 0),
        ("future_source", False, 0),
        ("forged_document", False, 0),
        ("foreign_run", False, 0),
        ("missing_claim", False, 1),
        ("unrelated_synthesis", False, 1),
        ("recorded_contradiction", False, 1),
        ("low_confidence", False, 1),
        ("valid_fallback", True, 1),
        ("inferred_fallback", False, 0),
        ("unretrieved_fallback", False, 0),
        ("malformed_refs", False, 0),
        ("bounded_refs", False, 1),
        ("valid_additional_ref", True, 1),
        ("nonfinite_confidence", False, 1),
        ("private_source", False, 0),
        ("credential_source", False, 0),
        ("blocked_source", False, 0),
        ("injection_source", False, 0),
    ],
)
def test_legacy_lookup_revalidates_same_run_citations(monkeypatch, mode, verified, source_count):
    quote = "Battery output improved following cell redesign."
    claim = NS(id="clm-1", run_id="run-a", source_id="src-1", document_id="doc-1",
               chunk_id="chunk-1", text=quote, quote=quote, span_start=0,
               span_end=len(quote), confidence=.95, origin="EXTRACTED", status="VERIFIED")
    source = NS(id="src-1", title="Fixture source", location="https://example.org/fixture",
                publisher="Fixture", trust_tier="STANDARD", injection_risk=False,
                retrieved_at=datetime.now(timezone.utc) - timedelta(days=1))
    document = NS(id="doc-1", source_id="src-1", text=quote)
    chunk = NS(id="chunk-1", document_id="doc-1", start_char=0, end_char=len(quote), text=quote)
    finding = NS(conclusion=quote, confidence=.95, claim_ids_json=["clm-1"],
                 run_id="run-a", unverified_json=[], contradictions_json=[])
    if mode in {"inferred", "inferred_fallback"}:
        claim.origin = "INFERRED"
    elif mode == "disputed":
        claim.status = "DISPUTED"
    elif mode == "missing_source":
        source.id = "other"
    elif mode == "future_source":
        source.retrieved_at = datetime.now(timezone.utc) + timedelta(days=1)
    elif mode == "forged_document":
        document.text = "Forged document"
    elif mode == "foreign_run":
        claim.run_id = "run-b"
    elif mode == "missing_claim":
        finding.claim_ids_json.append("missing")
    elif mode == "unrelated_synthesis":
        finding.conclusion = "Large ships crossed a distant harbor."
    elif mode == "recorded_contradiction":
        finding.contradictions_json = ["known uncertainty"]
    elif mode == "low_confidence":
        finding.confidence = .5
    elif mode == "unretrieved_fallback":
        source.retrieved_at = None
    elif mode == "malformed_refs":
        finding.claim_ids_json = "clm-1"
    elif mode == "bounded_refs":
        finding.claim_ids_json += [f"unknown-{number}" for number in range(200)]
    elif mode == "nonfinite_confidence":
        finding.confidence = float("nan")
    elif mode == "private_source":
        source.location = "https://127.0.0.1/private"
    elif mode == "blocked_source":
        source.trust_tier = "BLOCKED"
    elif mode == "injection_source":
        source.injection_risk = True
    elif mode == "credential_source":
        source.location = "https://example.org/?token=fixture-only"

    rows = {
        ResearchRun: ["run-a", "run-b"],
        Claim: [] if mode == "valid_additional_ref" else [claim],
        Finding: [] if mode.endswith("_fallback") else [finding],
        Source: [source], Document: [document], Chunk: [chunk],
    }
    queries = []
    additional_refs = []

    class MockSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def execute(self, stmt):
            assert stmt.is_select
            queries.append(stmt)
            # No engine, session factory or connector is ever constructed.
            # The real SQLAlchemy statements are inspected, then synthetic
            # rows for the selected entity are returned by this mock.
            if "count(" in str(stmt).lower():
                return NS(scalar_one=lambda: 1)
            entity = stmt.column_descriptions[0]["entity"]
            params = stmt.compile().params
            exact_ids = next((v for k, v in params.items() if k.startswith("id_")
                              and isinstance(v, (list, tuple, set))), None)
            if entity is Claim and exact_ids is not None:
                additional_refs.append(exact_ids)
                assert len(exact_ids) <= 100
                selected = [claim] if mode == "valid_additional_ref" and claim.id in exact_ids else []
            else:
                selected = rows[entity]
                if entity in {Source, Document, Chunk}:
                    assert exact_ids is not None and len(exact_ids) <= 150
            return NS(scalars=lambda: NS(all=lambda: selected))

    monkeypatch.setattr(sessionmod, "get_sessionmaker", lambda: MockSession)
    app = FastAPI()
    app.include_router(root_api_router)
    app.dependency_overrides[get_friday_api_key] = lambda: NS(name="fixture", role="admin")
    with TestClient(app) as client:
        response = client.post("/v1/task/execute", json={
            "action": "research", "payload": {"query": "Macro intelligence"},
        })
    assert response.status_code == 200, response.text
    envelope = response.json()
    assert envelope["status"] == "SUCCESS"  # successful lookup, not verified synthesis
    result = envelope["result"]
    lookup = result["lookup"]
    assert lookup["fresh_research"] is False
    assert lookup["verification_scope"] == "mechanical_exact_claim_only_not_semantic_entailment"
    assert lookup["verified_exact_claim_findings"] == int(verified)
    assert lookup["unverified_findings"] == int(not verified)
    assert ("According to" in result["spoken_summary"]) is verified
    assert ("[Inference]" in result["text_response"]) is (not verified)
    assert result["citations_count"] == source_count
    assert len(result["provenance_chain"]) == source_count
    if mode in {"private_source", "credential_source"}:
        assert source.location not in response.text
    if mode == "bounded_refs":
        assert len(additional_refs) == 1 and len(additional_refs[0]) <= 100
        assert lookup["reference_limit_per_finding"] == 100
    if mode == "valid_additional_ref":
        assert additional_refs == [["clm-1"]]
    assert queries and all(stmt.is_select for stmt in queries)
