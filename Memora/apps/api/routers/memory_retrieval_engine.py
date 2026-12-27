"""
Memora/apps/api/routers/memory_retrieval_engine.py — Memora Memory Retrieval Engine.

Legacy process-local lexical retrieval. Authenticated agent identities are
isolated; this is neither durable storage nor semantic retrieval.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, Depends
from apps.api.dependencies import get_actor_header

router = APIRouter()


@dataclass
class MemoryRecord:
    """A stored memory record."""
    memory_id: str
    content: str
    category: str = "general"  # episodic, semantic, procedural, working
    tags: list[str] = field(default_factory=list)
    importance: float = 0.5
    created_at: float = field(default_factory=time.time)
    accessed_count: int = 0
    last_accessed: float = 0.0
    similarity_score: float = 0.0


@dataclass
class RetrievalQuery:
    """A memory retrieval query."""
    query_id: str
    query_text: str
    category: str = "all"
    top_k: int = 10
    filters: list[str] = field(default_factory=list)
    results: list[MemoryRecord] = field(default_factory=list)
    latency_ms: float = 0.0


@dataclass
class RetrievalStats:
    """Retrieval statistics."""
    total_queries: int = 0
    avg_latency_ms: float = 0.0
    total_records: int = 0
    result_return_rate: float = 0.0


class MemoryRetrievalEngine:
    """Engine for memory retrieval and semantic search."""

    def __init__(self) -> None:
        self._memories: dict[str, MemoryRecord] = {}
        self._queries: list[RetrievalQuery] = []
        self._queries_with_results: int = 0

    def store_memory(self, content: str, category: str = "general",
                     tags: list[str] | None = None, importance: float = 0.5) -> str:
        """Store a memory."""
        memory_id = f"mem_{uuid.uuid4().hex[:12]}"
        memory = MemoryRecord(
            memory_id=memory_id, content=content, category=category,
            tags=tags or [], importance=importance,
        )
        self._memories[memory_id] = memory
        return memory_id

    def retrieve(self, query_text: str, category: str = "all",
                 top_k: int = 10, filters: list[str] | None = None) -> RetrievalQuery:
        """Retrieve memories matching a query."""
        query_id = f"retr_{uuid.uuid4().hex[:12]}"
        query = RetrievalQuery(
            query_id=query_id, query_text=query_text,
            category=category, top_k=top_k, filters=filters or [],
        )

        start = time.time()
        words = [w.lower() for w in query_text.split() if len(w) > 2]

        scored = []
        for memory in self._memories.values():
            if category != "all" and memory.category != category:
                continue
            if filters and not any(f in memory.tags for f in filters):
                continue

            # Calculate similarity score
            score = 0.0
            content_words = [w.lower() for w in memory.content.split()]
            for word in words:
                if word in content_words:
                    score += 0.2
            for tag in memory.tags:
                if tag.lower() in query_text.lower():
                    score += 0.3
            score += memory.importance * 0.2
            score += memory.accessed_count * 0.01

            memory.similarity_score = score
            memory.accessed_count += 1
            memory.last_accessed = time.time()
            scored.append(memory)

        scored.sort(key=lambda m: m.similarity_score, reverse=True)
        query.results = scored[:top_k]
        query.latency_ms = (time.time() - start) * 1000

        if query.results:
            self._queries_with_results += 1

        self._queries.append(query)
        return query

    def get_stats(self) -> RetrievalStats:
        """Get retrieval statistics."""
        stats = RetrievalStats(
            total_queries=len(self._queries),
            total_records=len(self._memories),
        )
        if self._queries:
            stats.avg_latency_ms = sum(q.latency_ms for q in self._queries) / len(self._queries)
        stats.result_return_rate = self._queries_with_results / max(1, stats.total_queries)
        return stats

    def get_report(self) -> dict[str, Any]:
        """Get engine report."""
        stats = self.get_stats()
        return {
            "total_memories": len(self._memories),
            "total_queries": stats.total_queries,
            "avg_latency_ms": round(stats.avg_latency_ms, 2),
            "cache_hit_rate": None,
            "result_return_rate": round(stats.result_return_rate, 2),
            "engine_status": "process_local_only",
            "storage_durability": "process_local_non_durable",
            "retrieval_method": "lexical_fixture",
        }


# Keep this legacy, non-durable engine private to the authenticated effective
# agent identity. Do not treat an arbitrary caller-supplied label as authority;
# API dependency verifies the principal and rejects unapproved delegation.
_engines: dict[str, MemoryRetrievalEngine] = {}


def _actor_engine(actor_name: str) -> MemoryRetrievalEngine:
    engine = _engines.get(actor_name)
    if engine is None:
        engine = MemoryRetrievalEngine()
        _engines[actor_name] = engine
    return engine


@router.post("/memora/retrieval/store")
async def store_memory(content: str, category: str = "general", tags: list[str] | None = None,
                       importance: float = 0.5, actor_name: str = Depends(get_actor_header)):
    """Store a memory."""
    memory_id = _actor_engine(actor_name).store_memory(content, category, tags, importance)
    return {"memory_id": memory_id, "status": "stored",
            "storage_durability": "process_local_non_durable"}


@router.post("/memora/retrieval/query")
async def retrieve(query_text: str, category: str = "all", top_k: int = 10,
                   filters: list[str] | None = None,
                   actor_name: str = Depends(get_actor_header)):
    """Retrieve memories."""
    query = _actor_engine(actor_name).retrieve(query_text, category, top_k, filters)
    return {
        "query_id": query.query_id,
        "result_count": len(query.results),
        "latency_ms": query.latency_ms,
        "storage_durability": "process_local_non_durable",
        "retrieval_method": "lexical_fixture",
        "results": [
            {"memory_id": r.memory_id, "content": r.content[:100], "score": r.similarity_score}
            for r in query.results[:5]
        ],
    }


@router.get("/memora/retrieval/stats")
async def get_stats(actor_name: str = Depends(get_actor_header)):
    """Get scoped process-local retrieval statistics."""
    stats = _actor_engine(actor_name).get_stats()
    return {
        "total_queries": stats.total_queries,
        "avg_latency_ms": stats.avg_latency_ms,
        "cache_hit_rate": None,
        "result_return_rate": stats.result_return_rate,
        "storage_durability": "process_local_non_durable",
    }


@router.get("/memora/retrieval/report")
async def retrieval_report(actor_name: str = Depends(get_actor_header)):
    """Get scoped process-local retrieval engine report."""
    return _actor_engine(actor_name).get_report()
