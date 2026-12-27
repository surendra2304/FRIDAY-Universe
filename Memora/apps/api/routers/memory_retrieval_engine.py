"""
Memora/apps/api/routers/memory_retrieval_engine.py — Memora Memory Retrieval Engine.

Legacy process-local lexical retrieval. Authenticated agent identities are
isolated; this is neither durable storage nor semantic retrieval.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from apps.api.dependencies import get_actor_header
from apps.api.memory_retrieval_core import MemoryRetrievalEngine

router = APIRouter()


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
