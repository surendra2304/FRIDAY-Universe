"""Operator-only, one-shot OpenRouter free-model diagnostic; not mounted in the app.

Caller must independently verify the credential's workspace uses the shared
free endpoint, with no applicable BYOK/private endpoint or billable addons.
Never expose this helper as a generic public provider route.
"""
from __future__ import annotations

import asyncio
import json
import math
import time
from dataclasses import dataclass
from typing import Any

import httpx

MODEL = "nvidia/nemotron-3.5-lightning:free"
# OpenRouter's official dated model page redirects to the same free variant.
SERVED_MODELS = frozenset({MODEL, "nvidia/nemotron-3.5-lightning-20260807:free"})
ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
MAX_RESPONSE = 65536
MAX_TOKENS = 256
DEADLINE = 18.0


@dataclass(frozen=True)
class ProbeReceipt:
    status: str
    requested_model: str = MODEL
    served_model: str | None = None
    served_provider: str | None = None
    finish_reason: str | None = None
    cost_credits: float | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    answer_verified: bool = False
    elapsed_seconds: float | None = None
    http_status: int | None = None


def _payload() -> dict[str, Any]:
    return {
        "model": MODEL,
        "messages": [{"role": "user", "content": "What is 6 times 7? Reply with digits only."}],
        "stream": False,
        "temperature": 0,
        "max_tokens": MAX_TOKENS,
        "provider": {"only": ["nvidia"], "allow_fallbacks": False,
                     "max_price": {"prompt": 0, "completion": 0, "request": 0}},
        "plugins": [],
    }


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def _reject_constant(value: str) -> None:
    raise ValueError("nonfinite JSON constant")


def _receipt(body: bytes, elapsed: float) -> ProbeReceipt:
    try:
        data = json.loads(body, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
        if not isinstance(data, dict) or data.get("error") is not None:
            raise ValueError("invalid completion")
        model, provider = data.get("model"), data.get("provider")
        if not isinstance(model, str) or model not in SERVED_MODELS:
            return ProbeReceipt("MODEL_UNVERIFIED", elapsed_seconds=elapsed, http_status=200)
        if not isinstance(provider, str) or provider.casefold() != "nvidia":
            return ProbeReceipt("PROVIDER_UNVERIFIED", elapsed_seconds=elapsed, http_status=200)
        usage = data.get("usage")
        if not isinstance(usage, dict):
            return ProbeReceipt("COST_UNVERIFIED", elapsed_seconds=elapsed, http_status=200)
        cost = usage.get("cost")
        # Do not treat absent usage, Boolean false, textual zero, or NaN as zero.
        if type(cost) not in (int, float) or not math.isfinite(cost) or cost != 0:
            return ProbeReceipt("COST_UNVERIFIED", elapsed_seconds=elapsed, http_status=200)
        # A returned BYOK flag must prove shared, not separately billed capacity.
        if usage.get("is_byok") is not False:
            return ProbeReceipt("SHARED_CAPACITY_UNVERIFIED", elapsed_seconds=elapsed, http_status=200)
        p, c, total = (usage.get(k) for k in ("prompt_tokens", "completion_tokens", "total_tokens"))
        if any(type(n) is not int or n <= 0 for n in (p, c, total)) or p + c != total or c > MAX_TOKENS:
            return ProbeReceipt("USAGE_UNVERIFIED", elapsed_seconds=elapsed, http_status=200)
        choices = data.get("choices")
        if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
            raise ValueError("invalid choices")
        choice = choices[0]
        msg = choice.get("message")
        if choice.get("finish_reason") != "stop" or not isinstance(msg, dict):
            return ProbeReceipt("INCOMPLETE", elapsed_seconds=elapsed, http_status=200)
        content = msg.get("content")
        if msg.get("role") != "assistant" or msg.get("tool_calls") or msg.get("function_call") or not isinstance(content, str):
            return ProbeReceipt("INCOMPLETE", elapsed_seconds=elapsed, http_status=200)
        # No provider content or raw errors are returned, even on wrong answer.
        answer_ok = content.strip() == "42"
        return ProbeReceipt("VERIFIED" if answer_ok else "WRONG_ANSWER",
                            served_model=model, served_provider="NVIDIA",
                            finish_reason="stop", cost_credits=0.0,
                            prompt_tokens=p, completion_tokens=c, answer_verified=answer_ok,
                            elapsed_seconds=elapsed, http_status=200)
    except (ValueError, TypeError, OverflowError, UnicodeError, RecursionError):
        return ProbeReceipt("MALFORMED", elapsed_seconds=elapsed, http_status=200)


async def run_probe(api_key: str, *, shared_capacity_policy_verified: bool = False,
                    transport: httpx.AsyncBaseTransport | None = None) -> ProbeReceipt:
    """Exactly one fixed provider POST. No key selection/fallback, logging or retries.

    The policy flag is a caller-provided precondition, not an account attestation.
    Omit it unless workspace routing/credentials/addon policy has been independently
    verified through an authorized operator surface. The fake transport is test-only.
    """
    if shared_capacity_policy_verified is not True:
        return ProbeReceipt("ACCOUNT_POLICY_UNVERIFIED")
    if not isinstance(api_key, str) or not api_key or len(api_key) > 1024 or any(ch.isspace() for ch in api_key):
        return ProbeReceipt("CREDENTIAL_UNAVAILABLE")
    started = time.monotonic()
    async def _request_once() -> ProbeReceipt:
        async with httpx.AsyncClient(
            transport=transport, follow_redirects=False, trust_env=False,
            timeout=httpx.Timeout(DEADLINE, connect=5.0),
        ) as client:
            async with client.stream(
                "POST", ENDPOINT, json=_payload(),
                headers={"Authorization": "Bearer " + api_key,
                         "Accept": "application/json",
                         "Accept-Encoding": "identity"},
            ) as response:
                if response.status_code != 200:
                    return ProbeReceipt("HTTP_REJECTED", http_status=response.status_code,
                                        elapsed_seconds=round(time.monotonic()-started, 3))
                if response.headers.get("content-encoding", "identity").casefold() != "identity":
                    return ProbeReceipt("ENCODING_REJECTED", http_status=200)
                if response.headers.get("content-type", "").split(";")[0].strip().casefold() != "application/json":
                    return ProbeReceipt("CONTENT_TYPE_REJECTED", http_status=200)
                body = bytearray()
                async for chunk in response.aiter_raw(chunk_size=4096):
                    if len(body) + len(chunk) > MAX_RESPONSE:
                        return ProbeReceipt("OVERSIZE", http_status=200)
                    body.extend(chunk)
                return _receipt(bytes(body), round(time.monotonic()-started, 3))
    try:
        return await asyncio.wait_for(_request_once(), timeout=DEADLINE)
    except (asyncio.TimeoutError, TimeoutError, httpx.TimeoutException):
        return ProbeReceipt("TIMEOUT", elapsed_seconds=round(time.monotonic()-started, 3))
    except Exception:
        # No raw exception or headers/body may be logged or disclosed.
        return ProbeReceipt("TRANSPORT_UNAVAILABLE", elapsed_seconds=round(time.monotonic()-started, 3))
