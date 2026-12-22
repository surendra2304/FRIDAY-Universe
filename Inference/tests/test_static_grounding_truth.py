"""Actual instant and FRIDAY entry points cannot claim live facts from static text."""
import json
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import instant_routes, friday_routes
from app.core.security import verify_friday_api_key
from app.performance_cache import perf_cache


@pytest.fixture
def client(monkeypatch):
    perf_cache.clear()
    app=FastAPI()
    app.include_router(instant_routes.instant_router)
    app.include_router(friday_routes.friday_router)
    # Synthetic caller only; this suite tests response evidence, not credentials.
    app.dependency_overrides[verify_friday_api_key]=lambda: "synthetic-caller"
    async def forbidden(*args,**kwargs):
        pytest.fail("unexpected provider invocation for a static reference")
    async def forbidden_stream(*args,**kwargs):
        pytest.fail("unexpected provider stream for a static reference")
        yield ""  # async generator signature
    monkeypatch.setattr(instant_routes.model_gateway,"execute_speculative",forbidden)
    monkeypatch.setattr(instant_routes.model_gateway,"stream",forbidden_stream)
    monkeypatch.setattr(friday_routes.unified_provider_manager,"execute",forbidden)
    try:
        yield TestClient(app)
    finally:
        perf_cache.clear()


@pytest.mark.parametrize("question",["health","status","current health","are you healthy?"])
def test_instant_health_is_unverified_not_healthy(client,question):
    response=client.post("/v1/instant/ask",json={"prompt":question})
    assert response.status_code==200
    body=response.json()
    assert body["source"]=="instant_grounding"
    assert "not verified" in body["answer"]
    assert "/health" in body["answer"] and "/ready" in body["answer"]
    assert "Inference is healthy" not in body["answer"]
    assert "pre-warmed" not in body["answer"]


def test_instant_health_stream_and_ping_do_not_fake_probe(client):
    response=client.post("/v1/instant/stream",json={"prompt":"health"})
    assert response.status_code==200
    frames=[json.loads(line.removeprefix("data: ")) for line in response.text.splitlines() if line.startswith("data: ")]
    assert len(frames)==1 and frames[0]["done"] is True
    assert "not verified" in frames[0]["token"]
    ping=client.post("/v1/instant/ask",json={"prompt":"ping"}).json()
    assert "does not verify" in ping["answer"]
    assert "0.05ms" not in ping["answer"]


def test_friday_static_response_has_no_invented_evidence_model_or_tokens(client):
    response=client.post("/v1/friday/ask",json={"question":"status"})
    assert response.status_code==200,response.text
    body=response.json()
    assert body["mode_used"]=="instant_grounding"
    assert body["confidence"]==0.0 and body["key_evidence"]==[]
    assert body["agents_used"]==[] and body["models_used"]==[] and body["total_tokens"]==0
    assert body["latency_seconds"]>=0.0
    provenance=body["provenance"]
    assert provenance["evidence_class"]=="static_reference"
    assert provenance["live_verified"] is False and provenance["provider_called"] is False
    assert provenance["confidence_class"]=="not_measured"
    assert "not verified" in body["answer"]
    topology=client.post("/v1/friday/ask",json={"question":"what is Friday Universe"}).json()
    assert "Cortex" in topology["answer"] and "VyralX" in topology["answer"]
    assert "NEXUS" not in topology["answer"]
    assert "not proof of current deployment" in topology["answer"]
    assert topology["models_used"]==[] and topology["key_evidence"]==[]


@pytest.mark.parametrize("prompt",[
    "what is inference and verify its current status",
    "Do not tell me what is inference; check its provider",
])
def test_compound_or_negated_prompt_is_not_shadowed_by_static_match(client,monkeypatch,prompt):
    calls=[]
    async def synthetic_race(candidates,request,stage_name):
        calls.append(request.messages[0].content)
        return SimpleNamespace(content="synthetic provider answer",raw_response={},provider="fixture",model="fixture-model")
    monkeypatch.setattr(instant_routes.model_gateway,"execute_speculative",synthetic_race)
    response=client.post("/v1/instant/ask",json={"prompt":prompt})
    assert response.status_code==200
    body=response.json()
    assert body["answer"]=="synthetic provider answer"
    assert body["source"]=="speculative_lpu" and body["cached"] is False
    assert calls==[prompt]


def test_context_and_explicit_no_cache_keep_normal_route(client,monkeypatch):
    calls=[]
    async def synthetic_execute(request):
        calls.append(request.context)
        return SimpleNamespace(degraded=False,error=None,content="synthetic context-specific answer",
                    finish_reason="stop",token_usage={"total_tokens":7},
                    provider_used="fixture",model_used="fixture-model")
    monkeypatch.setattr(friday_routes.unified_provider_manager,"execute",synthetic_execute)
    result=client.post("/v1/friday/ask",json={"question":"status","context_data":{"fixture":"new context"}})
    assert result.status_code==200,result.text
    assert result.json()["mode_used"]=="fast"
    assert result.json()["answer"]=="synthetic context-specific answer"
    assert calls==[{"fixture":"new context"}]
    result=client.post("/v1/friday/ask",json={"question":"status","no_cache":True})
    assert result.status_code==200 and len(calls)==2
    assert result.json()["mode_used"]=="fast"
