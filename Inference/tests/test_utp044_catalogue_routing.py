"""UTP-044: adaptive routing stays inside the verified catalogue.

Deterministic provider stubs record actual invocations; the response
and route receipt must agree with them. Simple -> fast tier, complex
-> quality tier, repetitions agree, fallback carries a typed reason
code and an advertised model, no eligible model -> degraded 503 with
no fabricated serving identity, streaming chunks name the model that
actually answers (not the requested non-catalogue id).
"""

from __future__ import annotations

import json

import pytest
from httpx import ASGITransport, AsyncClient

from app.api import v1_core_routes as v1
from app.main import app
from app.providers.unified_manager import (
    UnifiedExecutionResponse,
    unified_provider_manager,
)

FAST = "gemini-3.5-flash-lite"
QUALITY = "openai/gpt-oss-120b"
RETIRED = "llama-3.3-70b-versatile"


def _response(req, *, degraded=False):
    return UnifiedExecutionResponse(
        provider_used=req.provider,
        model_used=req.model,
        agent_role=req.agent_role or "system_architect",
        content="" if degraded else "answer",
        latency_ms=1.0,
        timestamp=1729000000.0,
        token_usage={"prompt_tokens": 6, "completion_tokens": 1, "total_tokens": 7},
        finish_reason="stop",
        status="degraded" if degraded else "completed",
        degraded=degraded,
        error="stub provider unavailable" if degraded else None,
    )


@pytest.fixture
def catalogue(monkeypatch):
    monkeypatch.setattr(v1, "_provider_available", lambda provider: True)
    return {entry["id"] for entry in v1.MODEL_CATALOG}


async def _post(auth, payload):
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://testserver", headers=auth
    ) as client:
        return await client.post("/v1/chat/completions", json=payload)


def _payload(text, model=RETIRED, **kw):
    return {
        "model": model,
        "messages": [{"role": "user", "content": text}],
        "max_tokens": 64,
        **kw,
    }


@pytest.mark.asyncio
async def test_simple_fast_complex_quality_and_repetitions_agree(
    auth, monkeypatch, catalogue
):
    calls = []

    async def stub(req):
        calls.append(req.model)
        return _response(req)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    for _ in range(2):
        res = await _post(auth, _payload("What is 347 + 589?"))
        assert res.status_code == 200, res.text
        assert res.json()["model"] == FAST
    res = await _post(auth, _payload("```python\nprint(1)\n```"))
    assert res.status_code == 200, res.text
    assert res.json()["model"] == QUALITY
    # Receipt agrees with actual stub invocations; all advertised.
    assert calls == [FAST, FAST, QUALITY]
    assert set(calls) <= catalogue


@pytest.mark.asyncio
async def test_fallback_is_catalogue_model_with_typed_reason(
    auth, monkeypatch, catalogue
):
    calls = []

    async def stub(req):
        calls.append(req.model)
        return _response(req, degraded=len(calls) == 1)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model="gemini-3.8-flash"))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["model"] in catalogue
    assert body["model"] == calls[-1] != "gemini-3.8-flash"
    provenance = body["provenance"]
    assert provenance["served_by_model"] == body["model"]
    assert provenance["fallback_reason_code"] == "provider_degraded"


@pytest.mark.asyncio
async def test_no_eligible_model_is_degraded_503_without_fabricated_identity(
    auth, monkeypatch
):
    async def stub(req):
        return _response(req, degraded=True)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model="gemini-3.8-flash"))
    assert res.status_code == 503, res.text
    body = res.json()
    assert body["fallback_reason_code"] == "no_eligible_catalogue_model"
    assert body["requested_model"] == "gemini-3.8-flash"
    assert "model" not in body
    assert "choices" not in body


@pytest.mark.asyncio
async def test_stream_chunks_name_the_model_that_answers(auth, monkeypatch):
    seen = {}

    async def fake_stream(provider, request, stage_name):
        seen["model"] = request.model
        yield "936"

    monkeypatch.setattr(v1.model_gateway, "stream", fake_stream)
    res = await _post(auth, _payload("What is 347 + 589?", stream=True))
    assert res.status_code == 200, res.text
    chunks = [
        json.loads(line[len("data: "):])
        for line in res.text.splitlines()
        if line.startswith("data: {")
    ]
    assert chunks
    assert seen["model"] == FAST
    assert all(chunk["model"] == FAST for chunk in chunks)
    assert all(chunk["model"] != RETIRED for chunk in chunks)


def test_m16_fallback_cause_source_contract():
    import pathlib
    src = pathlib.Path("Inference/app/api/v1_core_routes.py").read_text()
    assert "fallback_reason_code is None" in src
    assert '"attempt_failed"' in src
