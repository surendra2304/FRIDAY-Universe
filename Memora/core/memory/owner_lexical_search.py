"""Bounded FRIDAY/agent-owned lexical memory read; never invokes hybrid providers."""
from __future__ import annotations

import asyncio
import logging
import unicodedata
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import joinedload

from core.identity.service import IdentityService
from core.memory.search_service import SearchResultItem, _passes_retrieval_filters
from storage.relational.access_scope import visible_memory_predicate
from storage.relational.models import LifecycleState, MemoryRecord, Namespace
from storage.relational.session import SessionLocal

logger = logging.getLogger(__name__)
READ_DEADLINE_SECONDS = 5.0
MAX_CANDIDATES = 50
MAX_TERMS = 8
_pending: asyncio.Task | None = None


def _unavailable(reason: str) -> HTTPException:
    return HTTPException(status_code=503, detail={"status": "unavailable", "reason": reason})


def _receipt(status: str, reason: str, count: int = 0) -> None:
    # Stable allowlisted labels only. Never log query, identity, row ID,
    # credential, exception text, or returned memory content.
    logger.info("memora_owner_lexical_receipt status=%s reason=%s count=%d", status, reason, count)



def _lexical_tokens(text: str) -> list[str]:
    """Keep literal Unicode words, including combining marks after letters.

    The public FRIDAY reader independently checks these same word boundaries.
    Do not normalize canonically equivalent strings here: the SQL prefilter
    below is deliberately literal, and cannot attest transformed equivalence.
    """
    tokens: list[str] = []
    word: list[str] = []
    for char in text.lower():
        kind = unicodedata.category(char)[0]
        if kind in {"L", "N"} or (kind == "M" and word):
            word.append(char)
        elif word:
            tokens.append("".join(word))
            word = []
    if word:
        tokens.append("".join(word))
    return tokens


def _terms(query: str) -> list[str]:
    tokens = list(dict.fromkeys(_lexical_tokens(query)))
    if not tokens or len(tokens) > MAX_TERMS or any(len(term) > 64 for term in tokens):
        raise HTTPException(status_code=422, detail="Provide one to eight lexical query terms")
    return tokens


def _read(actor_name: str, query: str, limit: int, min_score: float, purpose: str | None) -> list[dict]:
    terms = _terms(query)
    with SessionLocal() as db:
        actor = IdentityService.get_agent_by_name(db, actor_name, tenant_id="default")
        if actor is None or actor.tenant_id != "default" or actor.name != actor_name:
            raise HTTPException(status_code=403, detail="Memory identity unavailable")
        candidates = db.query(MemoryRecord).join(Namespace).filter(
            MemoryRecord.tenant_id == actor.tenant_id,
            Namespace.tenant_id == actor.tenant_id,
            MemoryRecord.owner_id == actor.id,
            MemoryRecord.lifecycle_state == LifecycleState.ACTIVE,
            visible_memory_predicate(actor.name),
            *(MemoryRecord.content_text.ilike(f"%{term}%") for term in terms),
        ).options(joinedload(MemoryRecord.namespace), joinedload(MemoryRecord.owner)).order_by(
            MemoryRecord.created_at.desc(), MemoryRecord.id.asc()
        ).limit(MAX_CANDIDATES + 1).all()
        now = datetime.now(timezone.utc)
        items = []
        for record in candidates[:MAX_CANDIDATES]:
            # SQL wildcard prefilter is deliberately narrowed again to complete
            # lexical tokens. No substring-only, graph or semantic expansion.
            record_terms = set(_lexical_tokens(record.content_text or ""))
            if not all(term in record_terms for term in terms):
                continue
            if not _passes_retrieval_filters(
                record, db, actor=actor, trust_level=None, include_expired=False,
                purpose=purpose, now_utc=now,
            ):
                continue
            result = SearchResultItem(
                record=record, final_score=1.0, keyword_score=1.0,
                match_reasons=["Owner-only lexical read: every query token matched; no semantic retrieval"],
            ).to_dict()
            if result.get("is_tainted") or result.get("quarantined"):
                continue
            if result.get("final_score", 0) >= min_score:
                items.append(result)
            if len(items) >= limit:
                break
        # A bounded scan is not evidence of absence when it hit the ceiling.
        if not items and len(candidates) > MAX_CANDIDATES:
            raise _unavailable("owner_lexical_candidate_limit")
        return items


def _finished(task: asyncio.Task) -> None:
    global _pending
    if _pending is task:
        _pending = None
    if not task.cancelled():
        task.exception()


async def owner_lexical_search(actor_name: str, query: str, limit: int, min_score: float, purpose: str | None) -> list[dict]:
    """Keep at most one read in flight; timeouts/disconnects never cancel checkout."""
    global _pending
    # Validate cheap input before reserving the worker or touching the database.
    try:
        _terms(query)
    except HTTPException:
        _receipt("422", "invalid_query")
        raise
    if _pending is not None and not _pending.done():
        _receipt("503", "read_in_progress")
        raise _unavailable("owner_lexical_read_in_progress")
    task = asyncio.create_task(asyncio.to_thread(_read, actor_name, query, limit, min_score, purpose))
    _pending = task
    task.add_done_callback(_finished)
    try:
        done, _ = await asyncio.wait({task}, timeout=READ_DEADLINE_SECONDS)
    except asyncio.CancelledError:
        _receipt("cancelled", "caller_disconnected")
        raise
    if not done:
        _receipt("503", "read_deadline")
        raise _unavailable("owner_lexical_read_deadline")
    try:
        results = task.result()
    except HTTPException as exc:
        if exc.status_code == 403:
            _receipt("403", "identity_unavailable")
        elif exc.status_code == 503:
            _receipt("503", "candidate_scan_unavailable")
        else:
            _receipt(str(exc.status_code), "request_unavailable")
        raise
    except Exception:
        _receipt("503", "store_unavailable")
        raise _unavailable("owner_lexical_store_unavailable") from None
    _receipt("200", "matched" if results else "completed_empty", len(results))
    return results
