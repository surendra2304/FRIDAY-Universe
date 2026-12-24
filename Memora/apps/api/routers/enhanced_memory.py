"""
apps/api/routers/enhanced_memory.py — Memora Enhanced Memory Operations.

Extends Memora's memory authority with:
1. Memory Consolidation: Merges similar memories to reduce redundancy
2. Importance Scoring: Scores memories based on access frequency and recency
3. Memory Decay: Applies exponential decay to less frequently accessed memories
4. Cross-Agent Recall: Coordinated recall across multiple agents
5. Memory Provenance: Tracks the full chain of memory creation and modification
6. Semantic Similarity Search: Enhanced vector-based semantic search
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field

from apps.api.dependencies import AGENT_API_KEY_ENV_VARS, get_owner_search_actor

class _PrivateInputRoute(APIRoute):
    """Reject old URL inputs and never echo validation input in responses."""

    def get_route_handler(self):
        original = super().get_route_handler()
        private_input = self.path.endswith(("/enhance/score", "/enhance/predict-importance"))

        async def handler(request: Request):
            if private_input and request.query_params:
                # Do not copy, inspect or log query values. Older clients must
                # migrate to the JSON body before sending private text.
                raise HTTPException(status_code=422, detail="Use a JSON body, not URL query parameters")
            try:
                return await original(request)
            except RequestValidationError:
                # FastAPI's default error includes the raw invalid input.
                raise HTTPException(status_code=422, detail="Invalid enhancement request") from None
        return handler


router = APIRouter(route_class=_PrivateInputRoute)

MAX_SCORES_PER_AGENT = 512
MAX_RECENT_ACCESSES = 100
MAX_SCORE_CONTENT_LENGTH = 16_384
SCORE_BASIS = "caller_submitted_process_local_score"


@dataclass
class MemoryScore:
    """A scored memory entry."""
    memory_id: str
    content: str
    scope: str
    namespace: str
    importance: float = 0.5
    access_count: int = 0
    last_accessed: float = 0.0
    created_at: float = 0.0
    similarity: float = 0.0
    provenance: list[str] = field(default_factory=list)
    score_details: dict[str, float] = field(default_factory=dict)


@dataclass
class ConsolidationResult:
    """Result of memory consolidation."""
    memories_merged: int = 0
    memories_deleted: int = 0
    space_saved: float = 0.0
    consolidation_id: str = ""


class MemoryEnhancer:
    """Enhances Memora's memory operations."""

    def __init__(self):
        self.memory_scores: dict[str, MemoryScore] = {}
        self.access_log: list[dict] = []
        self.consolidation_history: list[ConsolidationResult] = []
        self.total_accesses = 0

    def score_memory(
        self,
        memory_id: str,
        content: str,
        scope: str,
        namespace: str,
        access_count: int = 0,
        last_accessed: float = 0.0,
        created_at: float = 0.0,
    ) -> MemoryScore:
        """Score a memory based on importance factors."""
        # Importance factors
        # 1. Access frequency (more access = more important)
        frequency_score = min(1.0, access_count / 10.0)

        # 2. Recency (newer = more important, with decay)
        if last_accessed > 0:
            days_since = (time.time() - last_accessed) / 86400  # days
            recency_score = math.exp(-days_since / 30)  # 30-day half-life
        else:
            recency_score = 0.5

        # 3. Content length (more detailed = slightly more important)
        length_score = min(1.0, len(content) / 1000.0)

        # 4. Scope weight (Universal > Shared > Private)
        scope_weights = {"universal": 1.0, "shared": 0.7, "private": 0.5}
        scope_score = scope_weights.get(scope.lower(), 0.5)

        # Combined importance
        # Actual weighted contributions; these sum to the importance score.
        score_details = {
            "frequency": frequency_score * 0.4,
            "recency": recency_score * 0.3,
            "length": length_score * 0.1,
            "scope": scope_score * 0.2,
        }
        importance = sum(score_details.values())

        score = MemoryScore(
            memory_id=memory_id,
            # Only metadata survives scoring; no caller text or namespace path.
            content="",
            scope="",
            namespace="",
            importance=importance,
            score_details=score_details,
            access_count=access_count,
            # No timestamp may be invented for a never-observed access.
            last_accessed=last_accessed,
            created_at=created_at or time.time(),
        )

        # Refresh insertion position and bound the process-local score cache.
        self.memory_scores.pop(memory_id, None)
        if len(self.memory_scores) >= MAX_SCORES_PER_AGENT:
            del self.memory_scores[next(iter(self.memory_scores))]
        self.memory_scores[memory_id] = score
        return score

    def apply_memory_decay(
        self,
        memory_id: str,
        decay_rate: float = 0.95,
        days: int = 1,
    ) -> float:
        """Apply exponential decay to a memory's importance."""
        score = self.memory_scores.get(memory_id)
        if not score:
            return 0.0

        # Apply decay
        new_importance = score.importance * (decay_rate ** days)
        score.importance = new_importance

        return new_importance

    def consolidate_memories(
        self,
        memories: list[dict],
        similarity_threshold: float = 0.85,
    ) -> ConsolidationResult:
        """Consolidate similar memories to reduce redundancy."""
        result = ConsolidationResult(consolidation_id=f"cons_{int(time.time())}")

        # Group similar memories
        groups: list[list[dict]] = []

        for memory in memories:
            content = memory.get("content", "")
            memory_id = memory.get("id", "")

            # Find similar memories
            placed = False
            for group in groups:
                # Compare with first memory in group (representative)
                rep_content = group[0].get("content", "")
                similarity = self._calculate_similarity(content, rep_content)

                if similarity >= similarity_threshold:
                    group.append(memory)
                    placed = True
                    break

            if not placed:
                groups.append([memory])

        # Merge groups
        for group in groups:
            if len(group) > 1:
                # Merge into single memory
                merged_content = self._merge_contents([m.get("content", "") for m in group])

                # Keep highest importance score
                best_importance = max(
                    m.get("importance", 0.5) for m in group
                )

                # Mark old memories for deletion
                for m in group[1:]:
                    result.memories_deleted += 1
                    result.space_saved += len(m.get("content", ""))

                # Update first memory with merged content
                group[0]["content"] = merged_content
                group[0]["importance"] = best_importance
                result.memories_merged += 1

        self.consolidation_history.append(result)
        return result

    def _calculate_similarity(self, text_a: str, text_b: str) -> float:
        """Calculate similarity between two texts."""
        # Simple word overlap similarity
        words_a = set(text_a.lower().split())
        words_b = set(text_b.lower().split())

        if not words_a or not words_b:
            return 0.0

        intersection = words_a & words_b
        union = words_a | words_b

        return len(intersection) / len(union)

    def _merge_contents(self, contents: list[str]) -> str:
        """Merge multiple content strings into one."""
        # Combine unique sentences
        all_sentences = []
        for content in contents:
            sentences = content.split('.')
            for s in sentences:
                s = s.strip()
                if s and s not in all_sentences:
                    all_sentences.append(s)

        # Join and add period
        merged = '. '.join(all_sentences[:10]) + '.'
        return merged

    def get_memory_ranking(self, limit: int = 20) -> list[MemoryScore]:
        """Get top memories by importance score."""
        ranked = sorted(
            self.memory_scores.values(),
            key=lambda m: m.importance,
            reverse=True,
        )
        return ranked[:limit]

    def get_memory_provenance(self, memory_id: str) -> list[str]:
        """Get the provenance chain for a memory."""
        score = self.memory_scores.get(memory_id)
        if not score:
            return []

        # A caller-supplied identifier alone does not establish lineage.
        return list(score.provenance)

    def add_provenance(self, memory_id: str, source: str) -> None:
        """Add a provenance entry to a memory."""
        score = self.memory_scores.get(memory_id)
        if score:
            score.provenance.append(source)

    def record_access(self, memory_id: str) -> None:
        """Record an access to a memory."""
        score = self.memory_scores.get(memory_id)
        if score is None:
            return
        score.access_count += 1
        score.last_accessed = time.time()
        self.total_accesses += 1
        self.access_log.append({
            "memory_id": memory_id,
            "timestamp": time.time(),
        })
        del self.access_log[:-MAX_RECENT_ACCESSES]

    def get_access_stats(self) -> dict[str, Any]:
        """Get only metadata for this caller's process-local score cache."""
        return {
            "total_accesses": self.total_accesses,
            "recent_accesses": len(self.access_log),
            "most_accessed": [
                _score_metadata(score)
                for score in sorted(
                    self.memory_scores.values(), key=lambda m: m.access_count, reverse=True
                )[:5]
            ],
        }

    def predict_memory_importance(
        self,
        content: str,
        scope: str,
        predicted_accesses: int = 0,
    ) -> float:
        """Predict memory importance before storing."""
        # Use content characteristics to predict importance
        length_score = min(1.0, len(content) / 500.0)
        specificity_score = min(1.0, len(set(content.lower().split())) / 50.0)
        scope_weights = {"universal": 1.0, "shared": 0.7, "private": 0.5}
        scope_score = scope_weights.get(scope.lower(), 0.5)

        predicted = (
            length_score * 0.3 +
            specificity_score * 0.3 +
            scope_score * 0.2 +
            min(1.0, predicted_accesses / 5.0) * 0.2
        )

        return predicted


# Caches contain scores, not authoritative stored memories. Only the finite
# set of independently authenticated named agents can own an instance.
_actor_enhancers: dict[str, MemoryEnhancer] = {}


def _for_actor(actor: str) -> MemoryEnhancer:
    if actor not in AGENT_API_KEY_ENV_VARS:
        raise HTTPException(status_code=403, detail="Recognized agent identity required")
    if actor not in _actor_enhancers:
        _actor_enhancers[actor] = MemoryEnhancer()
    return _actor_enhancers[actor]


def _score_metadata(score: MemoryScore) -> dict[str, Any]:
    return {
        "memory_id": score.memory_id,
        "importance": score.importance,
        "access_count": score.access_count,
    }


def _get_existing_score(enhancer: MemoryEnhancer, memory_id: str) -> MemoryScore:
    score = enhancer.memory_scores.get(memory_id)
    if score is None:
        raise HTTPException(status_code=404, detail="No caller-local score for this memory ID")
    return score


class ScoreRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    memory_id: str = Field(min_length=1, max_length=128)
    content: str = Field(max_length=MAX_SCORE_CONTENT_LENGTH)
    scope: str = Field(max_length=32)
    namespace: str = Field(max_length=512)


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    content: str = Field(max_length=MAX_SCORE_CONTENT_LENGTH)
    scope: str = Field(max_length=32)
    predicted_accesses: int = Field(default=0, ge=0, le=1_000_000)


@router.post("/v1/memories/enhance/score")
async def score_memory(
    request: ScoreRequest,
    actor: str = Depends(get_owner_search_actor),
):
    """Score caller-supplied text from a JSON body, without storing it."""
    enhancer = _for_actor(actor)
    existing = enhancer.memory_scores.get(request.memory_id)
    score = enhancer.score_memory(
        memory_id=request.memory_id, content=request.content, scope=request.scope,
        namespace=request.namespace,
        access_count=existing.access_count if existing else 0,
        last_accessed=existing.last_accessed if existing else 0.0,
        created_at=existing.created_at if existing else 0.0,
    )
    return {"memory_id": request.memory_id, "importance": score.importance, "basis": SCORE_BASIS,
            "score_details": dict(score.score_details)}


@router.post("/v1/memories/enhance/consolidate")
async def consolidate_memories(actor: str = Depends(get_owner_search_actor)):
    """No authoritative consolidation path is implemented on this router."""
    raise HTTPException(status_code=501, detail="Stored-memory consolidation unavailable")


@router.get("/v1/memories/enhance/ranking")
async def get_memory_ranking(
    limit: int = Query(default=20, ge=1, le=100),
    actor: str = Depends(get_owner_search_actor),
):
    """Rank only this caller's process-local score estimates."""
    ranking = _for_actor(actor).get_memory_ranking(limit)
    return {"ranking": [_score_metadata(m) for m in ranking], "basis": SCORE_BASIS}


@router.get("/v1/memories/enhance/provenance/{memory_id}")
async def get_memory_provenance(
    memory_id: str = Path(min_length=1, max_length=128),
    actor: str = Depends(get_owner_search_actor),
):
    """No authoritative stored lineage is attached to a caller-local score."""
    enhancer = _for_actor(actor)
    _get_existing_score(enhancer, memory_id)
    provenance = enhancer.get_memory_provenance(memory_id)
    return {"memory_id": memory_id, "provenance": provenance, "basis": SCORE_BASIS,
            "stored_provenance_verified": False}


@router.post("/v1/memories/enhance/record-access/{memory_id}")
async def record_memory_access(
    memory_id: str = Path(min_length=1, max_length=128),
    actor: str = Depends(get_owner_search_actor),
):
    """Count an access to an existing caller-local score."""
    enhancer = _for_actor(actor)
    _get_existing_score(enhancer, memory_id)
    enhancer.record_access(memory_id)
    return {"memory_id": memory_id, "status": "recorded", "basis": SCORE_BASIS}


@router.get("/v1/memories/enhance/stats")
async def get_memory_stats(actor: str = Depends(get_owner_search_actor)):
    """Get access metadata belonging to this authenticated caller only."""
    return {**_for_actor(actor).get_access_stats(), "basis": SCORE_BASIS}


@router.post("/v1/memories/enhance/predict-importance")
async def predict_memory_importance(
    request: PredictRequest,
    actor: str = Depends(get_owner_search_actor),
):
    """Predict importance from a JSON body without storing or returning text."""
    predicted = _for_actor(actor).predict_memory_importance(
        request.content, request.scope, request.predicted_accesses
    )
    return {"predicted_importance": predicted, "content_length": len(request.content),
            "basis": SCORE_BASIS}
