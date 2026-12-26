"""Exact reviewed Inference ASGI producer → current FRIDAY typed reader.

Synthetic provider result fixtures only, network sockets disabled. No DB or
provider calls. The reader is loaded verbatim from exact active API commit.
"""
import importlib.util
import os
from pathlib import Path
from types import SimpleNamespace
import time

import httpx
import pytest
from app.api import v1_core_routes as core
from app.main import app
from app.providers.unified_manager import UnifiedExecutionResponse


def _reader(monkeypatch):
    path=Path(os.environ["FRIDAY_EXACT_READER"])
    spec=importlib.util.spec_from_file_location("exact_friday_reader_fixture", path)
    assert spec is not None and spec.loader is not None
    reader=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    transport=httpx.ASGITransport(app=app)
    def client_factory(**kwargs):
        return httpx.AsyncClient(transport=transport, **kwargs)
    monkeypatch.setattr(reader,"httpx",SimpleNamespace(
        AsyncClient=client_factory, Timeout=httpx.Timeout,
        TimeoutException=httpx.TimeoutException, TransportError=httpx.TransportError,
    ))
    return reader


def _fixture_response(**fields):
    defaults=dict(provider_used="groq",model_used="openai/gpt-oss-120b",
        agent_role="system_architect",latency_ms=1.0,timestamp=time.time(),
        token_usage={"prompt_tokens":4,"completion_tokens":2,"total_tokens":6},
        status="success",finish_reason="stop",content="synthetic answer")
    defaults.update(fields)
    return UnifiedExecutionResponse(**defaults)


@pytest.mark.asyncio
async def test_reviewed_catalogue_to_exact_active_friday_reader(auth, monkeypatch):
    reader=_reader(monkeypatch)
    fleet=SimpleNamespace(inference_url="http://fixture",inference_key=auth["X-INFERENCE-API-KEY"])
    monkeypatch.setattr(core,"_CATALOGUE_COMPLETED_AT",{})
    monkeypatch.setattr(core,"custom_catalog_entries",lambda:[])
    calls=[]
    state={}
    async def execute(request):
        calls.append((request.model, request.max_tokens))
        return _fixture_response(**state)
    monkeypatch.setattr(core.unified_provider_manager,"execute",execute)
    async def never_stream(*a,**k):
        raise AssertionError("unexpected stream/provider request")
    monkeypatch.setattr(core.model_gateway,"stream",never_stream)
    async def read(expected_count):
        before=len(calls)
        result=await reader.reply_single_read(fleet,"inference",True)
        assert len(calls)==before, "catalogue read must never invoke provider fixture"
        meta=result["metadata"]
        assert meta["specialist_result_confirmed"] is True
        assert meta["read_only"] is True and meta["method"]=="GET"
        assert meta["automatic_retry"] is False
        assert len(meta["http_receipts"])==1
        assert meta["http_receipts"][0]["endpoint"]=="/v1/models"
        assert meta["http_receipts"][0]["http_status"]==200
        assert f"Inference reported {expected_count} of {len(core.MODEL_CATALOG)} configured model(s)" in result["reply"]
        assert "Current active model count is unknown" in result["reply"]
        assert "Catalogue membership is not live provider serving proof" in result["reply"]
        return result
    await read(0)
    payload={"model":"openai/gpt-oss-120b","messages":[{"role":"user","content":"synthetic fixture"}],"max_tokens":16}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://fixture",headers=auth) as client:
        positive=await client.post("/v1/chat/completions",json=payload)
        assert positive.status_code==200, positive.status_code
        assert positive.json()["model"]=="openai/gpt-oss-120b"
        assert calls[0][0]=="openai/gpt-oss-120b"
        assert await read(1)
        core._CATALOGUE_COMPLETED_AT.clear()
        state.update(status="cache_hit")
        replay=await client.post("/v1/chat/completions",json=payload)
        assert replay.status_code==200
        await read(0)  # status=cache_hit must not become a serving observation
    # Expired or future observations cannot be recast as current activity.
    now=time.time()
    core._observe_catalogue_completion(_fixture_response(),now=now-core._CATALOGUE_OBSERVATION_WINDOW_SECONDS-10)
    await read(0)


@pytest.mark.asyncio
@pytest.mark.parametrize("detail", ["SYNTHETIC_INTERNAL_MARKER_NOT_FOR_CALLER", "SYNTHETIC_INTERNAL_MARKER_NOT_FOR_CALLER\u0000<fixture>"])
async def test_degraded_dto_error_stays_inside_route_boundary(auth, monkeypatch, detail):
    reader=_reader(monkeypatch)
    fleet=SimpleNamespace(inference_url="http://fixture",inference_key=auth["X-INFERENCE-API-KEY"])
    monkeypatch.setattr(core,"_CATALOGUE_COMPLETED_AT",{})
    monkeypatch.setattr(core,"custom_catalog_entries",lambda:[])
    async def execute(request):
        return _fixture_response(degraded=True,status="error",content="",finish_reason=None,
                     token_usage={},error=detail)
    monkeypatch.setattr(core.unified_provider_manager,"execute",execute)
    payload={"model":"openai/gpt-oss-120b","messages":[{"role":"user","content":"synthetic fixture"}],"max_tokens":16}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://fixture",headers=auth) as client:
        degraded=await client.post("/v1/chat/completions",json=payload)
    assert degraded.status_code==503
    assert degraded.json()["error"]["code"]=="provider_degraded"
    assert "choices" not in degraded.json()
    result=await reader.reply_single_read(fleet,"inference",True)
    assert result["metadata"]["specialist_result_confirmed"] is True
    assert "Inference reported 0 of" in result["reply"]
    assert "Current active model count is unknown" in result["reply"]
    assert "SYNTHETIC_INTERNAL_MARKER_NOT_FOR_CALLER" not in degraded.text, "DEGRADED_DTO_BOUNDARY_LEAK"


@pytest.mark.asyncio
async def test_exact_reader_denies_missing_service_authority_without_retry(auth,monkeypatch):
    reader=_reader(monkeypatch)
    fleet=SimpleNamespace(inference_url="http://fixture",inference_key="synthetic-invalid")
    async def never(*a,**k):
        raise AssertionError("denied typed read must not invoke provider fixture")
    monkeypatch.setattr(core.unified_provider_manager,"execute",never)
    result=await reader.reply_single_read(fleet,"inference",True)
    meta=result["metadata"]
    assert meta["specialist_result_confirmed"] is False
    assert meta["read_failure_kind"]=="authorization_denied"
    assert meta["read_only"] is True and meta["automatic_retry"] is False
    assert len(meta["http_receipts"])==1
    assert meta["http_receipts"][0]["http_status"] in (401,403)
    assert "synthetic-invalid" not in result["reply"]
