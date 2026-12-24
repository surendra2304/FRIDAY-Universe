"""Instant Answer Fast-Path API for Inference.

Delivers explicitly labelled local identity or speculative model responses.
Live operational answers require independently retrieved evidence.
"""

import json
import time
from contextlib import aclosing
from typing import Any

from fastapi import APIRouter, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.providers.base import ProviderMessage, ProviderRequest
from app.providers.gateway import model_gateway
from app.utils.ids import generate_task_id
from app.utils.logger import logger

instant_router = APIRouter(prefix="/v1/instant", tags=["Instant Ultra-Low Latency Answers"])


class InstantRequest(BaseModel):
    """Payload for instant ultra-low latency queries."""

    prompt: str = Field(..., description="The user or agent query")
    caller_id: str = Field(default="human", description="Calling identity (e.g. human, friday, forge, sentinel)")
    no_cache: bool = Field(default=False, description="Bypass local identity shortcut; generated responses are not cached")
    max_tokens: int = Field(default=1024, ge=50, le=4096, description="Max tokens")


class InstantResponse(BaseModel):
    """Standardized response returned in sub-millisecond or sub-second time."""

    answer: str
    latency_ms: float
    source: str  # "instant_grounding", "speculative_lpu", "fallback"
    # ``provider``/``model`` describe what ACTUALLY served the text. ``speculative_race``
    # carries the race bookkeeping separately, so a caller can see which candidate won
    # the race and whether the answer was in fact served locally after a fallback,
    # without the two facts being conflated into a vendor name that never ran.
    provider: str
    model: str
    task_id: str
    cached: bool
    speculative_race: dict[str, Any] | None = None
    evidence_class: str
    answer_status: str


_SYSTEM_INSTRUCTION = (
    "You are Inference, the FRIDAY Universe inference engine. Be direct and concise. "
    "This request has no live operational evidence or tools attached. Do not invent current "
    "service health, portfolio values, agent activity, model availability, results or counts. "
    "When current facts require independent data, say that you cannot verify them here."
)


def _identity_answer(req: InstantRequest) -> str | None:
    # A static service identity is configuration, never a health observation.
    # Only exact benign identity questions may bypass the model. Do not use
    # substring matching or the legacy cache's approximate/shared keys.
    if not req.no_cache and req.prompt.strip().casefold().rstrip("?").strip() in {
        "who are you", "what is inference",
    }:
        return "I am Inference, the FRIDAY Universe inference engine."
    return None


@instant_router.post("/ask", response_model=InstantResponse, status_code=status.HTTP_200_OK)
async def instant_ask(req: InstantRequest) -> InstantResponse:
    """Instant identity or fresh speculative model answer (not live evidence)."""
    start = time.perf_counter()
    task_id = generate_task_id()

    grounded = _identity_answer(req)
    if grounded is not None:
        return InstantResponse(
            answer=grounded,
            latency_ms=round((time.perf_counter() - start) * 1000.0, 3),
            source="instant_grounding",
            provider="local_grounding",
            model="instant-knowledge-core",
            task_id=task_id,
            cached=False,
            evidence_class="local_service_identity",
            answer_status="identity",
        )

    # Legacy MultiLevelCache aliases across callers and prompt normalisation;
    # caller_id is request-supplied, not an authenticated principal. Do not
    # read or store generated answers here until an authoritative cache scope
    # is available. This also preserves max_tokens and exact prompt semantics.
    # Speculative Fastest-Provider Racing (Groq + Gemini Flash)
    prov_req = ProviderRequest(
        messages=[ProviderMessage(role="user", content=req.prompt)],
        system_instruction=_SYSTEM_INSTRUCTION,
        model="openai/gpt-oss-120b",
        temperature=0.3,
        max_tokens=req.max_tokens,
    )

    try:
        race_resp = await model_gateway.execute_speculative(
            ["groq", "gemini"], prov_req, stage_name="instant_race"
        )
        lat_ms = round((time.perf_counter() - start) * 1000.0, 2)
        race = (race_resp.raw_response or {}).get("speculative_race", {}) or {}
        # Report the provider that produced the content, never the raced candidate's
        # label. Measured before this fix: the local rig answered
        # ("GATEWAY: Served capability 'general' from the self-hosted tier") while the
        # response advertised provider="groq" / model="gemini-3.8-flash" — a vendor that
        # never ran. Anything billing or routing on this field was being told a fiction.
        served_by = race_resp.provider
        if not race_resp.content.strip() or not served_by or not race_resp.model:
            raise RuntimeError("no attributable answer content")
        # Never infer successful grounding from provider text. The actual
        # serving provider is authoritative, not a candidate race label.
        # Do not relay arbitrary provider raw metadata as an authoritative receipt.
        local_fallback = race.get("winner") in {"groq", "gemini"} and race["winner"] != served_by
        race = ({
            "winner": race["winner"], "served_by": served_by,
            "fell_back": local_fallback,
            "competitors": [p for p in ("groq", "gemini") if p in race.get("competitors", [])],
            "elapsed_seconds": race.get("elapsed_seconds") if type(race.get("elapsed_seconds")) in (int, float) else None,
        } if race.get("winner") in {"groq", "gemini"} else {})
        answer_status = (
            "completion_reported" if race_resp.finish_reason == "stop"
            else "partial" if race_resp.finish_reason == "length"
            else "completion_unverified"
        )

        return InstantResponse(
            answer=race_resp.content,
            latency_ms=lat_ms,
            source="speculative_lpu_local_fallback" if local_fallback else "speculative_lpu",
            provider=served_by,
            model=race_resp.model,
            task_id=task_id,
            cached=False,
            speculative_race=race or None,
            evidence_class="generated_answer_unverified",
            answer_status=answer_status,
        )
    except Exception as exc:
        logger.warning("Speculative race failed in instant_ask: %s", type(exc).__name__)
        lat_ms = round((time.perf_counter() - start) * 1000.0, 2)
        # Do not claim verification that never happened: this string is returned when no
        # model answered at all, and the previous wording ("Verified operational status
        # active") asserted a check that was never performed.
        fallback = (
            "No instant answer available (no attributable inference response)."
        )
        return InstantResponse(
            answer=fallback,
            latency_ms=lat_ms,
            source="fallback",
            provider="local_fallback",
            model="fallback-core",
            task_id=task_id,
            cached=False,
            evidence_class="unavailable",
            answer_status="unavailable",
        )


@instant_router.post("/stream")
async def instant_stream(req: InstantRequest):
    """Real-time SSE token stream delivering lowest Time-To-First-Token."""
    grounded = _identity_answer(req)
    if grounded is not None:
        async def _grounded_gen():
            yield f"data: {json.dumps({'token': grounded, 'done': True, 'source': 'instant_grounding', 'evidence_class': 'local_service_identity', 'answer_status': 'identity'})}\n\n"

        return StreamingResponse(_grounded_gen(), media_type="text/event-stream")

    prov_req = ProviderRequest(
        messages=[ProviderMessage(role="user", content=req.prompt)],
        system_instruction=_SYSTEM_INSTRUCTION,
        model="openai/gpt-oss-120b",
        temperature=0.3,
        max_tokens=req.max_tokens,
    )

    async def _event_gen():
        emitted = False
        try:
            async with aclosing(model_gateway.stream("groq", prov_req, stage_name="instant_stream")) as stream:
                async for chunk in stream:
                    if not chunk or (not emitted and not chunk.strip()):
                        continue
                    emitted = True
                    yield f"data: {json.dumps({'token': chunk, 'done': False, 'evidence_class': 'generated_answer_unverified'})}\n\n"
            if not emitted:
                raise RuntimeError("empty provider stream")
        except Exception as exc:
            logger.warning("Groq instant stream failed: %s", type(exc).__name__)
            if emitted:
                # Never splice a second answer into already-delivered text.
                yield f"data: {json.dumps({'error': 'Inference stream interrupted', 'done': True, 'partial': True, 'evidence_class': 'generated_answer_unverified', 'answer_status': 'partial'})}\n\n"
                return
        else:
            yield f"data: {json.dumps({'token': '', 'done': True, 'evidence_class': 'generated_answer_unverified', 'answer_status': 'transport_ended'})}\n\n"
            return

        # Only retry with a different provider before any answer was emitted.
        try:
            prov_req.model = "gemini-3.6-flash"
            async with aclosing(model_gateway.stream("gemini", prov_req, stage_name="instant_stream_fb")) as stream:
                async for chunk in stream:
                    if not chunk or (not emitted and not chunk.strip()):
                        continue
                    emitted = True
                    yield f"data: {json.dumps({'token': chunk, 'done': False, 'evidence_class': 'generated_answer_unverified'})}\n\n"
            if not emitted:
                raise RuntimeError("empty fallback stream")
            yield f"data: {json.dumps({'token': '', 'done': True, 'evidence_class': 'generated_answer_unverified', 'answer_status': 'transport_ended'})}\n\n"
        except Exception as exc:
            logger.warning("Gemini instant stream failed: %s", type(exc).__name__)
            yield f"data: {json.dumps({'error': 'Inference stream interrupted' if emitted else 'No inference stream available', 'done': True, 'partial': emitted, 'evidence_class': 'generated_answer_unverified' if emitted else 'unavailable', 'answer_status': 'partial' if emitted else 'unavailable'})}\n\n"

    return StreamingResponse(
        _event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
