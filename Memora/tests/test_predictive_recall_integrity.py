"""Context prefetch parity with hybrid temporal/provenance gates.

No database, vector backend, embedding, model or real memory is involved.
The actual ContextBuilder is exercised with a query doubles and mock records.
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import pytest
from core.memory.context import builder
from core.security import provenance
from storage.relational.models import MemoryRecord


class CandidateQuery:
    def __init__(self, candidate):
        self.candidate = candidate
    def filter(self, *_args): return self
    def join(self, *_args): return self
    def order_by(self, *_args): return self
    def limit(self, *_args): return self
    def all(self): return [self.candidate]


class NoDatabase:
    def __init__(self, candidate):
        self.candidate = candidate
    def query(self, model):
        assert model is MemoryRecord
        return CandidateQuery(self.candidate)


@pytest.mark.parametrize("case,expect", [
    ("valid_unsigned", True),
    ("valid_signed", True),
    ("tampered_signature", False),
    ("expired", False),
    ("future_validity", False),
    ("ended_validity", False),
    ("policy_denied", False),
])
def test_predictive_prefetch_preserves_recall_admissibility(monkeypatch, case, expect):
    # High importance is intentionally enough to qualify the prefetch's
    # relevance test, even though this is absent from the hybrid result.
    now = datetime.now(timezone.utc)
    candidate = NS(
        id="synthetic_candidate", content_text="synthetic experience", importance=1.0,
        provenance={}, expires_at=None, valid_from=None, valid_until=None,
        namespace=NS(path="synthetic"), tenant_id="default",
    )
    if case in {"valid_signed", "tampered_signature"}:
        candidate.provenance = {"hmac_signature":"fixture_only"}
    if case == "expired":
        candidate.expires_at = now - timedelta(hours=1)
    if case == "future_validity":
        candidate.valid_from = now + timedelta(hours=1)
    if case == "ended_validity":
        candidate.valid_until = now - timedelta(hours=1)

    verification_calls = []
    def verify(record):
        verification_calls.append(record.id)
        return case == "valid_signed"
    monkeypatch.setattr(provenance, "verify_memory_signature", verify)
    actor = NS(name="memora", tenant_id="default", bounded_scope=None)
    monkeypatch.setattr(builder.IdentityService, "get_agent_by_id", lambda *_a, **_kw: actor)
    monkeypatch.setattr(builder.SearchService, "hybrid_search", lambda **_kw: [])
    # The privileged context builder's policy allows the record. That must
    # not substitute for independent signature and validity checks.
    monkeypatch.setattr(builder.PolicyEngine, "evaluate_access", lambda **_kw: NS(allowed=case != "policy_denied"))

    ranked = []
    def rerank(items, **_kw):
        ranked.extend(item.record.id for item in items)
        return items
    monkeypatch.setattr(builder.ContextReranker, "rerank", rerank)
    monkeypatch.setattr(builder.ContextBudgeter, "estimate_tokens", lambda _text: 3)
    def pack(items, **_kw):
        return [
            NS(source_memory_ids=[item.record.id],
               to_dict=lambda item=item: {"id":item.record.id,"text":item.record.content_text})
            for item in items
        ], len(items)*3, "none"
    monkeypatch.setattr(builder.ContextBudgeter, "fit_to_budget", pack)
    hits = []
    monkeypatch.setattr(builder.metrics_collector, "record_predictive_hit", lambda: hits.append(True))
    monkeypatch.setattr(builder.metrics_collector, "record_context_generation", lambda **_kw: None)
    monkeypatch.setattr(builder.event_emitter, "publish", lambda *_a, **_kw: None)
    bundle = builder.ContextBuilderService.build_context_bundle(
        db=NoDatabase(candidate), agent_id_or_name="memora", task_query="irrelevant fixture", token_budget=1000,
    )
    expected = [candidate.id] if expect else []
    # Existing authorization is still checked after candidate retrieval;
    # an otherwise admissible candidate rejected by policy cannot be packed.
    assert ranked == ([candidate.id] if case == "policy_denied" else expected)
    assert [item["id"] for item in bundle.memories] == expected
    assert len(hits) == int(expect or case == "policy_denied")
    if case in {"valid_signed","tampered_signature"}:
        assert verification_calls == [candidate.id]
    else:
        assert verification_calls == []
