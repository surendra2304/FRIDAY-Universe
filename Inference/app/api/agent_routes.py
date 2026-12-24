"""Universal Inter-Agent Fast Gateway API for FRIDAY Universe Ecosystem Agents.

Enables ultra-low latency intelligence sharing, decision consultation, and real-time streaming
for FRIDAY, FORGE, SENTINEL, STRATEX, NEXUS, MEMORA, and INTELX.
"""

import json
import hashlib
import re
import time
from contextlib import aclosing
from typing import Any, Literal

from fastapi import APIRouter, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from app.inference_runtime.response_cache import ContextClass
from app.performance_cache import as_answer_pair, perf_cache
from app.providers.base import ProviderMessage, ProviderRequest
from app.providers.errors import TimeoutError as ProviderTimeoutError
from app.providers.gateway import model_gateway
from app.providers.unified_manager import (
    UnifiedExecutionRequest,
    response_cache,
    unified_provider_manager,
)
from app.utils.logger import logger

agent_router = APIRouter(prefix="/v1/agent", tags=["Universal Inter-Agent Intelligence"])

CallerAgent = Literal[
    "friday",
    "forge",
    "sentinel",
    "stratex",
    "trading_bot",
    "nexus",
    "memora",
    "intelx",
    "futuris",
    "cortex",
    "general",
]

TaskType = Literal[
    "code",
    "architecture",
    "security",
    "market",
    "debugging",
    "review",
    "general",
]


class AgentAssistRequest(BaseModel):
    """Universal assistance request model for all peer agents."""

    caller_agent: CallerAgent = Field(default="general", description="Calling agent identity")
    task_type: TaskType = Field(default="general", description="Domain of requested assistance")
    prompt: str = Field(..., min_length=1, description="Query, task, or directive")
    context: dict[str, Any] = Field(default_factory=dict, description="Structured contextual parameters")
    fast_lane: bool = Field(default=True, description="Enable ultra-low latency routing")
    speculative: bool = Field(default=False, description="Enable concurrent speculative provider race")
    no_cache: bool = Field(default=False, description="Bypass L1 cache for non-deterministic inference")
    cache_scope: Literal["private", "public"] = Field(default="private", description="Explicit public-only opt-in; contextual or personalised requests remain uncached")
    max_tokens: int = Field(default=1500, ge=50, le=8192, description="Max output tokens")
    temperature: float = Field(default=0.2, ge=0.0, le=2.0, description="Sampling temperature")

    @field_validator("prompt")
    @classmethod
    def prompt_must_contain_non_whitespace(cls, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("prompt must contain non-whitespace text")
        return prompt


class AgentAssistResponse(BaseModel):
    """Standardized ultra-fast response for peer agents."""

    status: Literal["success", "cache_hit", "fallback_success", "degraded"]
    caller_agent: str
    agent_role: str
    response: str
    provider_used: str
    model_used: str
    latency_ms: float
    cache_hit: bool
    token_usage: dict[str, int] = Field(default_factory=dict)
    error: str | None = None
    answer_status: Literal["completed", "partial", "completion_unverified", "unavailable"] = "unavailable"
    evidence_class: Literal["generated_answer_unverified", "unavailable"] = "unavailable"
    original_status: Literal["success", "fallback_success"] | None = None
    finish_reason: str | None = None
    served_by_provider: str | None = None
    served_by_policy: bool = False
    fallback_reason: str | None = None


# In-memory latency and performance metrics per caller agent
_agent_telemetry: dict[str, dict[str, Any]] = {}


def _record_telemetry(caller: str, latency_ms: float, is_cache_hit: bool) -> None:
    if caller not in _agent_telemetry:
        _agent_telemetry[caller] = {
            "total_requests": 0,
            "cache_hits": 0,
            "total_latency_ms": 0.0,
            "avg_latency_ms": 0.0,
            "min_latency_ms": float("inf"),
            "max_latency_ms": 0.0,
        }
    entry = _agent_telemetry[caller]
    entry["total_requests"] += 1
    if is_cache_hit:
        entry["cache_hits"] += 1
    entry["total_latency_ms"] += latency_ms
    entry["avg_latency_ms"] = round(entry["total_latency_ms"] / entry["total_requests"], 2)
    entry["min_latency_ms"] = round(min(entry["min_latency_ms"], latency_ms), 3)
    entry["max_latency_ms"] = round(max(entry["max_latency_ms"], latency_ms), 2)


_ROLE_MAP: dict[tuple[str, str], str] = {
    ("forge", "code"): "code_generator",
    ("forge", "architecture"): "system_architect",
    ("forge", "review"): "code_reviewer",
    ("forge", "debugging"): "code_generator",
    ("sentinel", "security"): "security_analyst",
    ("stratex", "market"): "trading_analyst",
    ("trading_bot", "market"): "trading_analyst",
    ("nexus", "architecture"): "system_architect",
    ("memora", "general"): "system_architect",
    ("cortex", "general"): "system_architect",
}


class ResearchPlanRequest(BaseModel):
    """Ask Inference which scientific skills a research task needs."""

    caller_agent: CallerAgent = Field(default="general")
    task: str = Field(..., min_length=3)
    limit: int = Field(default=3, ge=1, le=8)


@agent_router.post("/research-plan", status_code=status.HTTP_200_OK)
async def research_plan_endpoint(req: ResearchPlanRequest) -> dict[str, Any]:
    """Research-skill routing for peer agents before they spend model tokens.

    FRIDAY, IntelX, Cortex and Sentinel call this to learn which procedures,
    databases and validation checks a research task requires.
    """
    from app.scientific_service import get_service

    started = time.perf_counter()
    plan = get_service().plan(req.task, limit=req.limit)
    plan["caller_agent"] = req.caller_agent
    plan["latency_ms"] = round((time.perf_counter() - started) * 1000, 3)
    _record_telemetry(req.caller_agent, plan["latency_ms"], False)
    return plan


def _assist_role(req: AgentAssistRequest) -> str:
    return _ROLE_MAP.get((req.caller_agent, req.task_type), {
        "security": "security_analyst", "market": "trading_analyst", "review": "code_reviewer",
        "debugging": "code_generator", "code": "system_architect", "architecture": "system_architect",
        "general": "system_architect",
    }[req.task_type])


def _assist_provenance(meta: dict[str, Any]) -> bool:
    """A cache entry must have an actual completed generation receipt."""
    return (
        meta.get("schema") == "agent-assist-completed-v2"
        and meta.get("original_status") in ("success", "fallback_success")
        and meta.get("finish_reason") == "stop"
        and isinstance(meta.get("provider"), str) and bool(meta["provider"].strip())
        and meta["provider"] not in {"none", "cache", "unknown"}
        and isinstance(meta.get("model"), str) and bool(meta["model"].strip())
        and meta["model"] not in {"none", "l1-cache", "unknown"}
        and type(meta.get("served_by_policy")) is bool
        and (meta.get("served_by_provider") is None or meta["served_by_provider"] == meta["provider"])
        and (meta.get("fallback_reason") is None or isinstance(meta["fallback_reason"], str))
        and isinstance(meta.get("token_usage"), dict)
        and all(isinstance(k, str) and type(v) is int and v >= 0 for k, v in meta["token_usage"].items())
    )


@agent_router.post("/assist", response_model=AgentAssistResponse, status_code=status.HTTP_200_OK)
async def agent_assist_endpoint(req: AgentAssistRequest):
    """Return generated assistance and its observed provider receipt, not verified external facts."""
    start_time = time.perf_counter()
    role = _assist_role(req)
    max_tokens = min(req.max_tokens, 75) if req.fast_lane else req.max_tokens
    # Caller identity is a request label, not a principal authentication proof.
    # Require explicit public opt-in and no contextual/personalised input before
    # allowing any cache access. Bind even public entries to exact caller and prompt.
    use_cache = (
        not req.no_cache and req.cache_scope == "public" and not req.context
        and response_cache.classify(context=req.context, prompt_text=req.prompt) is ContextClass.PUBLIC
        and not re.search(r"(?i)\b(?:password|passphrase|credential|secret|access[_ -]?token|api[_ -]?key|private[_ -]?key)\b|\b(?:sk-|ghp_|github_pat_)", req.prompt)
    )
    cache_mode = f"agent_assist_{req.caller_agent}_{req.task_type}"
    cache_extra = {
        "schema": "agent-assist-completed-v2",
        "caller_agent": req.caller_agent, "task_type": req.task_type,
        "exact_prompt_sha256": hashlib.sha256(req.prompt.encode("utf-8")).hexdigest(),
        "role": role, "max_tokens": max_tokens, "temperature": req.temperature,
        "fast_lane": req.fast_lane, "speculative": req.speculative,
    }
    if use_cache:
        cached_pair = as_answer_pair(perf_cache.get_query(
            req.prompt, mode=cache_mode, caller_id=req.caller_agent,
            extra=cache_extra, namespace="agent.assist.v2",
        ))
        if cached_pair:
            answer, meta = cached_pair
            if answer.strip() and _assist_provenance(meta):
                elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
                _record_telemetry(req.caller_agent, elapsed_ms, is_cache_hit=True)
                return AgentAssistResponse(
                    status="cache_hit", caller_agent=req.caller_agent, agent_role=role,
                    response=answer, provider_used=meta["provider"], model_used=meta["model"],
                    latency_ms=elapsed_ms, cache_hit=True, token_usage=meta["token_usage"],
                    answer_status="completed", evidence_class="generated_answer_unverified",
                    original_status=meta["original_status"], finish_reason=meta["finish_reason"],
                    served_by_provider=meta.get("served_by_provider"),
                    served_by_policy=meta["served_by_policy"], fallback_reason=meta.get("fallback_reason"),
                )

    exec_req = UnifiedExecutionRequest(
        provider="auto", agent_role=role, prompt=req.prompt, context=req.context,
        max_tokens=max_tokens, temperature=req.temperature, no_cache=True,
        fast_lane=req.fast_lane, speculative=req.speculative,
    )
    try:
        exec_res = await unified_provider_manager.execute(exec_req)
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
        _record_telemetry(req.caller_agent, elapsed_ms, is_cache_hit=False)
        logger.warning("agent/assist manager failed for %s: %s", req.caller_agent, type(exc).__name__)
        return AgentAssistResponse(
            status="degraded", caller_agent=req.caller_agent, agent_role=role,
            response="", provider_used="none", model_used="none", latency_ms=elapsed_ms,
            cache_hit=False, error="The inference manager could not complete the request.",
        )
    elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
    _record_telemetry(req.caller_agent, elapsed_ms, is_cache_hit=False)

    # A provider status is insufficient without nonblank answer and a serving
    # identity; discard a misleading nonempty result on an error status.
    provider, model = exec_res.provider_used, exec_res.model_used
    source_status = exec_res.status
    if (exec_res.degraded or source_status not in {"success", "fallback_success"}
            or exec_res.error or not isinstance(exec_res.content, str) or not exec_res.content.strip()
            or not isinstance(provider, str) or not provider.strip() or provider in {"none", "cache", "unknown"}
            or not isinstance(model, str) or not model.strip() or model in {"none", "l1-cache", "unknown"}):
        return AgentAssistResponse(
            status="degraded", caller_agent=req.caller_agent, agent_role=role,
            response="", provider_used="none", model_used="none", latency_ms=elapsed_ms,
            cache_hit=False, error=exec_res.error if exec_res.degraded and exec_res.error else "No verified provider answer was returned.",
        )

    meta = {
        "schema": "agent-assist-completed-v2", "provider": provider, "model": model,
        "original_status": source_status, "finish_reason": exec_res.finish_reason,
        "served_by_provider": exec_res.served_by_provider, "served_by_policy": exec_res.served_by_policy,
        "fallback_reason": exec_res.fallback_reason, "token_usage": exec_res.token_usage,
    }
    completed = _assist_provenance(meta)
    answer_status = "completed" if completed else (
        "partial" if exec_res.finish_reason in {"length", "max_tokens"} else "completion_unverified"
    )
    if use_cache and completed:
        # Bound stochastic opt-in cache; never store incomplete or degraded text.
        perf_cache.set_query(
            question=req.prompt, mode=cache_mode, value=(exec_res.content, meta),
            caller_id=req.caller_agent, ttl=300.0 if req.temperature > 0 else 600.0,
            extra=cache_extra, namespace="agent.assist.v2",
        )
    return AgentAssistResponse(
        status=source_status if completed else "degraded", caller_agent=req.caller_agent, agent_role=role,
        response=exec_res.content, provider_used=provider, model_used=model,
        latency_ms=elapsed_ms, cache_hit=False, token_usage=exec_res.token_usage,
        error=None if completed else "Provider answer completion was not verified.",
        answer_status=answer_status, evidence_class="generated_answer_unverified",
        original_status=source_status, finish_reason=exec_res.finish_reason,
        served_by_provider=exec_res.served_by_provider, served_by_policy=exec_res.served_by_policy,
        fallback_reason=exec_res.fallback_reason,
    )


@agent_router.post("/stream")
async def agent_stream_endpoint(req: AgentAssistRequest):
    """Universal SSE token streaming endpoint for all peer agents."""
    role = _ROLE_MAP.get((req.caller_agent.lower(), req.task_type.lower()), "system_architect")
    system_prompt = f"You are an AI specialist ({role}) providing assistance to {req.caller_agent.upper()}."

    prov_req = ProviderRequest(
        messages=[ProviderMessage(role="user", content=req.prompt)],
        system_instruction=system_prompt,
        model="openai/gpt-oss-120b",
        temperature=req.temperature,
        max_tokens=req.max_tokens,
    )

    async def _event_generator():
        emitted = False
        attempts = (
            ("groq", "openai/gpt-oss-120b", f"agent_stream_{req.caller_agent}"),
            ("gemini", "gemini-3.6-flash", f"agent_stream_{req.caller_agent}_fb"),
        )
        for provider, model, stage in attempts:
            try:
                # Keep the fallback request independent; a provider may mutate
                # its model request internally while streaming.
                attempt = prov_req.model_copy(deep=True, update={"model": model})
                async with aclosing(model_gateway.stream(provider, attempt, stage_name=stage)) as stream:
                    async for chunk in stream:
                        if not chunk or (not emitted and not chunk.strip()):
                            continue
                        emitted = True
                        yield f"data: {json.dumps({'token': chunk, 'done': False, 'provider': provider, 'evidence_class': 'generated_answer_unverified'})}\n\n"
                if not emitted:
                    raise RuntimeError("empty provider stream")
            except Exception as exc:
                logger.warning("Agent stream %s failed for %s: %s", provider, req.caller_agent, type(exc).__name__)
                if not emitted and provider == "groq":
                    continue
                error_code = "provider_timeout" if isinstance(exc, ProviderTimeoutError) else "provider_error"
                yield f"data: {json.dumps({'error': 'The provider could not complete the stream.', 'code': error_code, 'done': True, 'partial': emitted, 'provider': provider if emitted else None, 'evidence_class': 'generated_answer_unverified' if emitted else 'unavailable', 'answer_status': 'partial' if emitted else 'unavailable'})}\n\n"
                return
            else:
                # Transport exhaustion is not evidence of external fact accuracy
                # or a provider finish reason.
                yield f"data: {json.dumps({'token': '', 'done': True, 'provider': provider, 'evidence_class': 'generated_answer_unverified', 'answer_status': 'transport_ended'})}\n\n"
                return

    return StreamingResponse(
        _event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@agent_router.get("/stats", status_code=status.HTTP_200_OK)
async def agent_stats_endpoint():
    """Returns real-time latency statistics and cache hit rates partitioned by caller agent."""
    cache_stats = perf_cache.stats
    return {
        "agents": _agent_telemetry,
        "cache": cache_stats,
        "timestamp": time.time(),
    }
