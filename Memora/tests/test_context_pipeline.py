"""
Comprehensive Integration Tests for MEMORA Retrieval & Context Pipeline
Tests ContextBuilderService, ContextReranker, Token Budgeting, Policy Filtering, and Context Bundles.
"""
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
import pytest

from storage.relational.models import (
    NamespaceType,
    MemoryRecord,
    MemoryType,
    LifecycleState
)
from storage.vector.embedding import EmbeddingGenerator
from storage.vector.qdrant_adapter import vector_adapter
from core.identity.service import IdentityService
from core.memory.graph_service import GraphService
from core.memory.search_service import SearchResultItem
from core.memory.context.reranker import ContextReranker
from core.memory.context.budgeter import ContextBudgeter
from core.memory.context.builder import ContextBuilderService, ContextBundle

def test_reranker_multi_factor_scoring(test_db):
    """
    Test ContextReranker weighting relevance, confidence, freshness, and importance.
    """
    friday = IdentityService.register_agent(test_db, "friday")
    ns = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")

    # High confidence & fresh memory
    m_fresh = MemoryRecord(
        namespace_id=ns.id,
        owner_id=friday.id,
        memory_type=MemoryType.SEMANTIC,
        content_text="Critical architecture directive for memory fabric.",
        confidence=1.0,
        importance=1.0,
        created_at=datetime.now(timezone.utc),
        lifecycle_state=LifecycleState.ACTIVE
    )
    # Low confidence & aged memory (90 days old)
    m_aged = MemoryRecord(
        namespace_id=ns.id,
        owner_id=friday.id,
        memory_type=MemoryType.SEMANTIC,
        content_text="Old transient notes for testing.",
        confidence=0.3,
        importance=0.2,
        created_at=datetime.now(timezone.utc) - timedelta(days=90),
        lifecycle_state=LifecycleState.ACTIVE
    )
    test_db.add_all([m_fresh, m_aged])
    test_db.commit()

    search_items = [
        SearchResultItem(record=m_fresh, final_score=0.9),
        SearchResultItem(record=m_aged, final_score=0.9)
    ]

    reranked = ContextReranker.rerank(search_items)
    assert len(reranked) == 2
    assert reranked[0].record.id == m_fresh.id
    assert reranked[0].final_score > reranked[1].final_score

def test_token_budgeter_and_deduplication(test_db):
    """
    Test ContextBudgeter packing within token limits and deduplicating near-identical facts.
    """
    friday = IdentityService.register_agent(test_db, "friday")
    ns = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")

    m1 = MemoryRecord(namespace_id=ns.id, owner_id=friday.id, memory_type=MemoryType.EPISODIC, content_text="A" * 200, confidence=1.0, importance=1.0, lifecycle_state=LifecycleState.ACTIVE)
    m2 = MemoryRecord(namespace_id=ns.id, owner_id=friday.id, memory_type=MemoryType.EPISODIC, content_text="B" * 200, confidence=0.9, importance=0.9, lifecycle_state=LifecycleState.ACTIVE)
    test_db.add_all([m1, m2])
    test_db.commit()

    search_items = [
        SearchResultItem(record=m1, final_score=0.9),
        SearchResultItem(record=m2, final_score=0.8)
    ]
    reranked = ContextReranker.rerank(search_items)

    # Budget of only 60 tokens (~240 chars)
    budgeted, tokens, compaction_strategy = ContextBudgeter.fit_to_budget(reranked, max_tokens=60)
    assert len(budgeted) >= 1
    assert tokens <= 60
    assert compaction_strategy in ["none", "summarized", "truncated"]

def test_fail_closed_policy_isolation_in_context_bundle(test_db):
    """
    Test that FORGE cannot receive FRIDAY's private memories in a Context Bundle.
    """
    friday = IdentityService.register_agent(test_db, "friday")
    IdentityService.register_agent(test_db, "forge")

    ns_friday = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")
    ns_shared = IdentityService.resolve_namespace(test_db, "memora://universe/global", default_type=NamespaceType.UNIVERSE_GLOBAL)

    # FRIDAY Private Memory
    priv_mem = MemoryRecord(
        namespace_id=ns_friday.id,
        owner_id=friday.id,
        memory_type=MemoryType.DECISION,
        content_text="FRIDAY secret supervisor private master keys.",
        confidence=1.0,
        importance=1.0,
        lifecycle_state=LifecycleState.ACTIVE
    )
    # Universe Global Memory
    glob_mem = MemoryRecord(
        namespace_id=ns_shared.id,
        owner_id=friday.id,
        memory_type=MemoryType.SEMANTIC,
        content_text="Universe global coordination protocols for agent ecosystem.",
        confidence=0.95,
        importance=0.90,
        lifecycle_state=LifecycleState.ACTIVE
    )
    test_db.add_all([priv_mem, glob_mem])
    test_db.commit()

    vector_adapter.upsert_embedding(priv_mem.id, EmbeddingGenerator.generate_embedding(priv_mem.content_text))
    vector_adapter.upsert_embedding(glob_mem.id, EmbeddingGenerator.generate_embedding(glob_mem.content_text))

    # FORGE builds context bundle
    bundle = ContextBuilderService.build_context_bundle(
        db=test_db,
        agent_id_or_name="forge",
        task_query="coordination keys protocols",
        token_budget=2000
    )

    included_ids = [m["id"] for m in bundle.memories]
    # FRIDAY private memory MUST NOT be present in FORGE's bundle
    assert priv_mem.id not in included_ids
    # Global memory should be present
    assert glob_mem.id in included_ids

def test_api_v1_context_post_endpoint(client: TestClient, test_db):
    """
    Test POST /v1/context endpoint returning curated Context Bundle with graph edges.
    """
    nexus = IdentityService.register_agent(test_db, "nexus")
    ns = IdentityService.get_namespace_by_path(test_db, "memora://nexus/private")

    m1 = MemoryRecord(
        namespace_id=ns.id,
        owner_id=nexus.id,
        memory_type=MemoryType.PROJECT,
        content_text="Frontend high-speed reactive UI architecture design.",
        confidence=0.95,
        importance=0.90,
        lifecycle_state=LifecycleState.ACTIVE
    )
    m2 = MemoryRecord(
        namespace_id=ns.id,
        owner_id=nexus.id,
        memory_type=MemoryType.TOOL,
        content_text="Vite bundling toolchain for reactive UI components.",
        confidence=0.90,
        importance=0.85,
        lifecycle_state=LifecycleState.ACTIVE
    )
    test_db.add_all([m1, m2])
    test_db.commit()

    vector_adapter.upsert_embedding(m1.id, EmbeddingGenerator.generate_embedding(m1.content_text))
    vector_adapter.upsert_embedding(m2.id, EmbeddingGenerator.generate_embedding(m2.content_text))

    # Link graph edge
    GraphService.create_relationship(test_db, m1.id, m2.id, relationship_type="depends_on", weight=0.9)

    # Call POST /v1/context
    payload = {
        "task_query": "reactive UI frontend Vite toolchain",
        "token_budget": 3000
    }
    resp = client.post("/v1/context", json=payload, headers={"X-Agent-Name": "nexus"})
    assert resp.status_code == 200
    data = resp.json()

    assert data["target_agent"] == "nexus"
    assert data["is_degraded"] is False
    assert data["memories_count"] >= 2
    assert "summary" in data
    assert data["graph_edges_count"] >= 1
    assert data["graph_edges"][0]["relationship_type"] == "depends_on"


@pytest.mark.parametrize("degraded", [False, True])
def test_api_context_preserves_builder_degradation(client, test_db, monkeypatch, degraded):
    IdentityService.register_agent(test_db, "nexus")

    def fixture_bundle(cls, **kwargs):
        return ContextBundle(
            bundle_id="fixture", query="fixture", target_agent="nexus",
            total_tokens_estimated=0, token_budget_limit=1000,
            summary="synthetic fallback" if degraded else "synthetic",
            memories=[], graph_edges=[],
            created_at=datetime.now(timezone.utc).isoformat(),
            is_degraded=degraded,
        )

    monkeypatch.setattr(ContextBuilderService, "build_context_bundle", classmethod(fixture_bundle))
    resp = client.post("/v1/context", json={"task_query": "fixture", "token_budget": 1000},
                       headers={"X-Agent-Name": "nexus"})
    assert resp.status_code == 200
    assert resp.json()["is_degraded"] is degraded
    assert resp.json()["memories_count"] == 0


@pytest.mark.parametrize("failure", ["embedding", "auto_embedding", "qdrant"])
def test_context_actual_vector_outage_keeps_lexical_evidence_and_marks_degraded(client, test_db, monkeypatch, failure):
    import importlib
    search_module = importlib.import_module("core.memory.search_service")
    from storage.vector.oracle_vector_adapter import oracle_vector_adapter
    actor = IdentityService.register_agent(test_db, "nexus")
    ns = IdentityService.get_namespace_by_path(test_db, "memora://nexus/private")
    lexical = MemoryRecord(
        namespace_id=ns.id, owner_id=actor.id, memory_type=MemoryType.SEMANTIC,
        content_text="Synthetic cache architecture evidence", confidence=0.99,
        importance=0.90, lifecycle_state=LifecycleState.ACTIVE,
    )
    stale = MemoryRecord(
        namespace_id=ns.id, owner_id=actor.id, memory_type=MemoryType.SEMANTIC,
        content_text="Unrelated synthetic obsolete record", confidence=0.99,
        importance=0.90, lifecycle_state=LifecycleState.ACTIVE,
    )
    test_db.add_all([lexical, stale])
    test_db.commit()
    lexical_id, stale_id = lexical.id, stale.id
    cfg = dict(search_module.get_retrieval_config())
    cfg.update(lexical_fast_lane=False, vector_weight=0.6, keyword_weight=0.4)
    monkeypatch.setattr(search_module, "get_retrieval_config", lambda: cfg)
    monkeypatch.setattr(oracle_vector_adapter, "is_oracle_backend", lambda: False)
    if failure == "embedding":
        def unavailable(*args, **kwargs):
            raise RuntimeError("synthetic vector provider unavailable")
        monkeypatch.setattr(EmbeddingGenerator, "generate_embedding", unavailable)
        monkeypatch.setattr(vector_adapter, "search_similarity", lambda *a, **k: pytest.fail("no embedding exists"))
    elif failure == "auto_embedding":
        import importlib
        embedding_module = importlib.import_module("storage.vector.embedding")
        monkeypatch.setenv("MEMORA_EMBEDDING_MODE", "auto")
        monkeypatch.setattr(EmbeddingGenerator, "_mode", "auto")
        monkeypatch.setattr(EmbeddingGenerator, "_get_gemini_api_key", lambda: "synthetic-fixture-key")
        monkeypatch.setattr(embedding_module, "_GENAI_AVAILABLE", True)
        monkeypatch.setattr(vector_adapter, "is_production", lambda: True)
        def provider_error(*a, **kw):
            raise RuntimeError("synthetic provider outage")
        monkeypatch.setattr(EmbeddingGenerator, "generate_gemini_embedding", provider_error)
        monkeypatch.setattr(vector_adapter, "search_similarity", lambda *a, **k: pytest.fail("no compatible semantic embedding exists"))
    else:
        vector = [1.0] + [0.0] * 383
        monkeypatch.setattr(EmbeddingGenerator, "generate_embedding", lambda *a, **k: vector)
        monkeypatch.setattr(vector_adapter, "_initialized", False)
        monkeypatch.setattr(vector_adapter, "is_production", lambda: True)
        # A production outage must not use an in-process mock vector as evidence.
        monkeypatch.setattr(vector_adapter, "_mock_store", {
            stale_id: {"vector": vector, "payload": {"tenant_id": "default"}}
        })
    response = client.post("/v1/context", json={"task_query": "cache absent qualifier", "token_budget": 3000},
                           headers={"X-Agent-Name": "nexus"})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["is_degraded"] is True
    assert "degraded vector store fallback" in data["summary"]
    ids = [item["id"] for item in data["memories"]]
    assert lexical_id in ids
    assert stale_id not in ids


def test_completed_empty_vector_is_not_an_outage(client, test_db, monkeypatch):
    import importlib
    search_module = importlib.import_module("core.memory.search_service")
    from storage.vector.oracle_vector_adapter import oracle_vector_adapter
    IdentityService.register_agent(test_db, "nexus")
    cfg = dict(search_module.get_retrieval_config())
    cfg.update(lexical_fast_lane=False, vector_weight=0.6)
    monkeypatch.setattr(search_module, "get_retrieval_config", lambda: cfg)
    monkeypatch.setattr(oracle_vector_adapter, "is_oracle_backend", lambda: False)
    monkeypatch.setattr(EmbeddingGenerator, "generate_embedding", lambda *a, **k: [1.0] + [0.0] * 383)
    calls = []
    def completed(*a, **kw):
        calls.append(kw)
        assert kw["fail_soft"] is False
        return []
    monkeypatch.setattr(vector_adapter, "search_similarity", completed)
    response = client.post("/v1/context", json={"task_query": "empty fixture"}, headers={"X-Agent-Name": "nexus"})
    assert response.status_code == 200
    assert response.json()["is_degraded"] is False and len(calls) == 1


def test_oracle_strict_schema_unavailable_is_not_completed_empty(monkeypatch):
    from storage.vector.oracle_vector_adapter import OracleVectorAdapter
    from storage.vector.qdrant_adapter import VectorUnavailableError
    adapter = OracleVectorAdapter()
    monkeypatch.setattr(adapter, "ensure_schema", lambda *args: False)
    vector = [1.0] + [0.0] * 383
    assert adapter.search_similarity(vector) == []
    with pytest.raises(VectorUnavailableError):
        adapter.search_similarity(vector, fail_soft=False)


@pytest.mark.parametrize("oracle", [False, True])
def test_context_authoritative_storage_failure_is_503_without_query_details(client, monkeypatch, caplog, oracle):
    import importlib
    from sqlalchemy.exc import OperationalError, DatabaseError
    endpoint = importlib.import_module("apps.api.routers.v1_context")
    def unavailable(*a, **kw):
        error = DatabaseError if oracle else OperationalError
        raise error("SYNTHETIC_PRIVATE_SQL", {"query": "SYNTHETIC_SECRET"},
                    Exception("DPY-4011: synthetic closed connection" if oracle else "offline"))
    monkeypatch.setattr(endpoint, "resolve_agent_selector", unavailable)
    response = client.post("/v1/context", json={"task_query": "fixture"}, headers={"X-Agent-Name": "nexus"})
    assert response.status_code == 503
    assert response.json()["detail"] == "Context storage unavailable."
    assert "SYNTHETIC_PRIVATE_SQL" not in caplog.text
    assert "SYNTHETIC_SECRET" not in response.text


def _synthetic_budget_item(identity, text, provenance):
    from types import SimpleNamespace as N
    record = N(
        id=identity, content_text=text, provenance=provenance,
        namespace_id="fixture-ns", namespace=N(path="memora://fixture/shared"),
        owner=N(name="fixture-agent"), memory_type=N(value="system"),
        confidence=0.8, importance=0.9,
    )
    return N(record=record, final_score=0.9)


def test_context_compaction_separates_tainted_sources_and_budgets_quarantine(monkeypatch):
    from core.memory.context.budgeter import LLMContextSummarizer, _QUARANTINE_PREFIX
    items = [
        _synthetic_budget_item("clean-1", "Trusted fixture text. " * 30, {}),
        _synthetic_budget_item("clean-2", "Another trusted fixture. " * 30, {}),
        _synthetic_budget_item("taint-1", "Opaque untrusted fixture. " * 15, {"is_tainted": True}),
        _synthetic_budget_item("taint-2", "Second untrusted fixture. " * 15, {"taint": "untrusted_web_fact"}),
    ]
    trusted_calls = []

    def trusted_only(memories, target_tokens, query):
        ids = [m.record.id for m in memories]
        trusted_calls.append(ids)
        assert ids == ["clean-1", "clean-2"]
        return "Trusted synthetic summary.", ids

    monkeypatch.setattr(LLMContextSummarizer, "summarize_cluster", trusted_only)
    budgeted, total, strategy = ContextBudgeter.fit_to_budget(items, max_tokens=100, query="fixture")
    result = [item.to_dict() for item in budgeted]
    assert strategy == "summarized" and len(result) == 2
    trusted, quarantined = result
    assert trusted_calls == [["clean-1", "clean-2"]]
    assert trusted["source_memory_ids"] == ["clean-1", "clean-2"]
    assert trusted["is_tainted"] is False and trusted["quarantined"] is False
    assert "untrusted" not in trusted["content_text"]
    assert quarantined["source_memory_ids"] == ["taint-1", "taint-2"]
    assert quarantined["is_tainted"] is True and quarantined["quarantined"] is True
    assert quarantined["memory_type"] == "quarantined_fact"
    assert quarantined["content_text"].startswith(_QUARANTINE_PREFIX)
    assert quarantined["content_text"].count(_QUARANTINE_PREFIX) == 1
    assert "untrusted fixture" in quarantined["content_text"]
    assert quarantined["provenance"]["compaction"] == "local_quarantined_summary"
    assert total == sum(ContextBudgeter.estimate_tokens(item["content_text"]) for item in result)
    assert total == sum(item["token_count"] for item in result) <= 100


def test_tainted_raw_and_tiny_budget_never_hide_or_truncate_complete_quarantine_label():
    from core.memory.context.budgeter import _QUARANTINE_PREFIX
    item = _synthetic_budget_item(
        "tainted", "Opaque fixture words. " * 20, {"quarantined": True}
    )
    budgeted, total, strategy = ContextBudgeter.fit_to_budget([item], max_tokens=1000)
    result = budgeted[0].to_dict()
    assert strategy == "none" and result["is_tainted"] is True
    assert result["content_text"].startswith(_QUARANTINE_PREFIX)
    assert total == result["token_count"] == ContextBudgeter.estimate_tokens(result["content_text"])
    assert total > ContextBudgeter.estimate_tokens(item.record.content_text)
    # An allocation unable to contain the complete marker with data omits
    # the record rather than returning a misleading unmarked fragment.
    budgeted, total, strategy = ContextBudgeter.fit_to_budget([item], max_tokens=5)
    assert budgeted == [] and total == 0 and strategy == "truncated"


def test_direct_summarizer_tainted_input_never_uses_provider_even_if_configured(monkeypatch):
    import sys
    from types import SimpleNamespace as N
    from core.memory.context.budgeter import LLMContextSummarizer, _QUARANTINE_PREFIX
    attempted = []

    def forbidden(*args, **kwargs):
        attempted.append(True)
        raise AssertionError("provider constructor called in synthetic test")

    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-not-a-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "synthetic-not-a-key")
    monkeypatch.setitem(sys.modules, "openai", N(OpenAI=forbidden))
    monkeypatch.setitem(sys.modules, "anthropic", N(Anthropic=forbidden))
    items = [
        _synthetic_budget_item("clean", "Trusted fixture.", {}),
        _synthetic_budget_item("taint", "Opaque fixture.", {"is_tainted": True}),
    ]
    summary, ids = LLMContextSummarizer.summarize_cluster(items, target_tokens=80)
    assert not attempted
    assert summary.startswith(_QUARANTINE_PREFIX)
    assert ids == ["clean", "taint"]
    assert ContextBudgeter.estimate_tokens(summary) <= 80
