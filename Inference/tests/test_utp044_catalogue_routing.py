"""UTP-044: adaptive routing stays inside the verified catalogue.

Deterministic provider stubs record actual invocations; the response
and route receipt must agree with them. Simple -> fast tier, complex
-> quality tier, repetitions agree, fallback carries a typed reason
code naming the cause that was actually established, no eligible
model -> degraded 503 with no fabricated serving identity, streaming
chunks name the model that actually answers (not the requested
non-catalogue id).

The four cause combinations are exercised behaviourally through the
route (quarantined+degraded, not-in-catalogue+outside-serve,
catalogue+outside-serve, catalogue+degraded); the typed-code helper
is also pinned directly: a selection record speaks only through its
explicit ``selection_reason``, and with no established cause the code
is None, never a fabricated ``provider_fallback`` default.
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
CATALOGUE = "gemini-3.8-flash"
RETIRED = "llama-3.3-70b-versatile"
OUTSIDE = "outside/unknown-model"


def _response(req, *, degraded=False, model_used=None, fallback_reason=None):
    return UnifiedExecutionResponse(
        provider_used=req.provider,
        model_used=model_used or req.model,
        agent_role=req.agent_role or "system_architect",
        content="" if degraded else "answer",
        latency_ms=1.0,
        timestamp=1729000000.0,
        token_usage={"prompt_tokens": 6, "completion_tokens": 1, "total_tokens": 7},
        finish_reason="stop",
        status="degraded" if degraded else "completed",
        degraded=degraded,
        error="stub provider unavailable" if degraded else None,
        fallback_reason=fallback_reason,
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
        # Non-catalogue request: the established cause is named.
        assert (
            res.json()["provenance"]["fallback_reason_code"]
            == "requested_model_not_in_catalogue"
        )
    res = await _post(auth, _payload("```python\nprint(1)\n```"))
    assert res.status_code == 200, res.text
    assert res.json()["model"] == QUALITY
    # Receipt agrees with actual stub invocations; all advertised.
    assert calls == [FAST, FAST, QUALITY]
    assert set(calls) <= catalogue


@pytest.mark.asyncio
async def test_catalogue_degraded_retry_is_provider_degraded(
    auth, monkeypatch, catalogue
):
    calls = []

    async def stub(req):
        calls.append(req.model)
        return _response(req, degraded=len(calls) == 1)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model=CATALOGUE))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["model"] in catalogue
    assert body["model"] == calls[-1] != CATALOGUE
    provenance = body["provenance"]
    assert provenance["served_by_model"] == body["model"]
    assert provenance["fallback_reason_code"] == "provider_degraded"


@pytest.mark.asyncio
async def test_catalogue_outside_serve_retry_is_attempt_failed(
    auth, monkeypatch, catalogue
):
    calls = []

    async def stub(req):
        calls.append(req.model)
        if len(calls) == 1:
            # Non-degraded serve by a model outside the catalogue:
            # containment counts it as a failed attempt, not degraded.
            return _response(req, model_used=OUTSIDE)
        return _response(req)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model=CATALOGUE))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["model"] in catalogue
    assert body["model"] != OUTSIDE
    assert body["provenance"]["fallback_reason_code"] == "attempt_failed"


@pytest.mark.asyncio
async def test_not_in_catalogue_outside_serve_keeps_selection_cause(
    auth, monkeypatch, catalogue
):
    calls = []

    async def stub(req):
        calls.append(req.model)
        if len(calls) == 1:
            return _response(req, model_used=OUTSIDE)
        return _response(req)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?"))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["model"] in catalogue
    # The initial selection cause survives the successful retry.
    assert (
        body["provenance"]["fallback_reason_code"]
        == "requested_model_not_in_catalogue"
    )


@pytest.mark.asyncio
async def test_quarantined_degraded_retry_keeps_model_quarantined(
    auth, monkeypatch, catalogue
):
    tracker = v1.model_servability_tracker
    monkeypatch.setattr(
        tracker, "is_quarantined", lambda model, **kw: model == CATALOGUE
    )
    monkeypatch.setattr(tracker, "probe_due", lambda model, **kw: False)
    calls = []

    async def stub(req):
        calls.append(req.model)
        return _response(req, degraded=len(calls) == 1)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model=CATALOGUE))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["model"] in catalogue
    assert CATALOGUE not in calls  # redirected, never executed
    assert body["provenance"]["fallback_reason_code"] == "model_quarantined"


@pytest.mark.asyncio
async def test_no_eligible_model_is_degraded_503_without_fabricated_identity(
    auth, monkeypatch
):
    async def stub(req):
        return _response(req, degraded=True)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model=CATALOGUE))
    assert res.status_code == 503, res.text
    body = res.json()
    assert body["fallback_reason_code"] == "no_eligible_catalogue_model"
    assert body["requested_model"] == CATALOGUE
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
        json.loads(line[len("data: ") :])
        for line in res.text.splitlines()
        if line.startswith("data: {")
    ]
    assert chunks
    assert seen["model"] == FAST
    assert all(chunk["model"] == FAST for chunk in chunks)
    assert all(chunk["model"] != RETIRED for chunk in chunks)


@pytest.mark.asyncio
async def test_substitution_without_established_cause_reports_none(
    auth, monkeypatch, catalogue
):
    # Catalogue request served by a different catalogue model with no
    # selection, no failed attempt and no provider fallback reason:
    # provenance must not fabricate a provider_fallback cause.
    async def stub(req):
        return _response(req, model_used=FAST)

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model=CATALOGUE))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["model"] == FAST
    assert body["provenance"]["fallback_reason"] is None
    assert "fallback_reason" not in body["provenance"]
    assert body["provenance"]["fallback_reason_code"] is None


@pytest.mark.asyncio
async def test_provider_fallback_reason_establishes_provider_fallback(
    auth, monkeypatch, catalogue
):
    async def stub(req):
        return _response(
            req, model_used=FAST, fallback_reason="primary provider timed out"
            req, model_used=FAST, fallback_reason="credential=credential-marker-5143-do-not-echo"
        )

    monkeypatch.setattr(unified_provider_manager, "execute", stub)
    res = await _post(auth, _payload("Hello, how are you today?", model=CATALOGUE))
    assert res.status_code == 200, res.text
    assert res.json()["provenance"]["fallback_reason_code"] == "provider_fallback"
    assert "fallback_reason" not in res.json()["provenance"]
    assert "credential-marker-5143-do-not-echo" not in res.text


def test_fallback_reason_code_only_honours_explicit_selection_reason():
    code = v1._fallback_reason_code
    # Explicit, known reasons are honoured.
    assert code({"selection_reason": "model_quarantined"}) == "model_quarantined"
    assert (
        code({"selection_reason": "requested_model_not_in_catalogue"})
        == "requested_model_not_in_catalogue"
    )
    assert code({"selection_reason": "provider_degraded"}) == "provider_degraded"
    assert code({"selection_reason": "attempt_failed"}) == "attempt_failed"
    # A string selection containing the marker substring establishes
    # nothing (the old substring check labelled this quarantined).
    assert code("xx redirected_from_quarantined yy") is None
    # A dict without the explicit field establishes nothing (the old
    # presence check labelled this not-in-catalogue).
    assert code({"model": FAST, "redirected_from_quarantined": {}}) is None
    # Unknown / mistyped reasons establish nothing.
    assert code({"selection_reason": "something_else"}) is None
    assert code({"selection_reason": None}) is None
    assert code({"selection_reason": 42}) is None
    assert code(None) is None
    assert code(None, fallback_reason="") is None
    assert code(None, fallback_reason="   ") is None
    # Established attempt / provider causes.
    assert code(None, attempt_failed=True, degraded=True) == "provider_degraded"
    assert code(None, attempt_failed=True, degraded=False) == "attempt_failed"
    assert code(None, fallback_reason="primary down") == "provider_fallback"
    # Selection cause wins over attempt cause (preserved across retry).
    assert (
        code(
            {"selection_reason": "model_quarantined"},
            attempt_failed=True,
            degraded=True,
        )
        == "model_quarantined"
    )


def test_muse11_hostile_flags_typed_none():
    class _Hostile:
        def __bool__(self):
            raise KeyboardInterrupt
    assert v1._fallback_reason_code({}, attempt_failed=_Hostile()) is None
    assert v1._fallback_reason_code({}, attempt_failed=True, degraded=_Hostile()) == "attempt_failed"
