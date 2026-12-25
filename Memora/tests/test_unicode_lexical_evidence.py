"""Unicode lexical evidence: never drop language tokens from a full-match claim."""
import importlib

import pytest

from core.identity.service import IdentityService
from core.memory.bm25 import BM25Index, tokenize
from core.memory.search_service import SearchService
from storage.relational.models import LifecycleState, MemoryRecord, MemoryType

search_module = importlib.import_module("core.memory.search_service")
oracle_module = importlib.import_module("storage.vector.oracle_vector_adapter")


@pytest.mark.parametrize("text,expected", [
    ("R and C APIs use UPI 2fa!", ["r", "and", "c", "apis", "use", "upi", "2fa"]),
    ("నీలం ఎరుపు", ["నీలం", "ఎరుపు"]),
    ("Project నీలం", ["project", "నీలం"]),
    ("Cafe\u0301 CAFÉ", ["café", "café"]),
    ("\u0301 !", []),
    ("%_—!?", []),
])
def test_unicode_bm25_keeps_meaningful_terms(text, expected):
    assert tokenize(text) == expected


def test_unicode_bm25_ranks_matching_language_term():
    index = BM25Index().build([
        ("target", "project నీలం"),
        ("wrong", "project ఎరుపు"),
    ])
    assert [doc for doc, score in index.rank("నీలం")] == ["target"]
    scores = index.score("project నీలం")
    assert scores["target"] > scores["wrong"]


def _record(test_db, actor, namespace, text, created_at):
    row = MemoryRecord(
        namespace_id=namespace.id,
        owner_id=actor.id,
        memory_type=MemoryType.EPISODIC,
        lifecycle_state=LifecycleState.ACTIVE,
        content_text=text,
        confidence=0.9,
        importance=0.8,
        created_at=created_at,
    )
    test_db.add(row)
    test_db.commit()
    return row


@pytest.mark.parametrize("query", ["project నీలం", "నీలం"])
def test_actual_search_does_not_drop_telugu_context(test_db, monkeypatch, query):
    from datetime import datetime, timezone

    actor = IdentityService.register_agent(test_db, "friday")
    namespace = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")
    target = _record(test_db, actor, namespace, "project నీలం", datetime(2026, 11, 1, tzinfo=timezone.utc))
    wrong = _record(test_db, actor, namespace, "project ఎరుపు", datetime(2026, 11, 2, tzinfo=timezone.utc))
    other = IdentityService.register_agent(test_db, "forge")
    other_ns = IdentityService.get_namespace_by_path(test_db, "memora://forge/private")
    private = _record(test_db, other, other_ns, "project నీలం", datetime(2026, 11, 3, tzinfo=timezone.utc))

    class NoEmbedding:
        def generate_embedding(self, *a, **kw):
            pytest.fail("full lexical evidence must not invoke embedding")

    class NoVector:
        def is_oracle_backend(self):
            return True

        def search_similarity(self, *a, **kw):
            pytest.fail("full lexical evidence must not invoke vector search")

    monkeypatch.setattr(search_module, "EmbeddingGenerator", NoEmbedding())
    monkeypatch.setattr(oracle_module, "oracle_vector_adapter", NoVector())
    results = SearchService.hybrid_search(
        db=test_db, query_text=query, actor_name="friday", limit=5,
    )
    assert results
    assert results[0].record.id == target.id
    assert any("Lexical fast lane" in reason for reason in results[0].match_reasons)
    assert results[0].keyword_score > 0
    assert private.id not in {item.record.id for item in results}
    assert not any(
        item.record.id == wrong.id
        and any("Lexical fast lane" in reason for reason in item.match_reasons)
        for item in results
    )
