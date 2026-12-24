"""Catalogue metadata is configuration plus bounded observed completions, never live activity."""
import json
import time
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from app.api import v1_core_routes as core
from app.main import app


async def _get(auth, path):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver", headers=auth) as client:
        return await client.get(path)


def _response(**overrides):
    fields = {
        "model_used": "gemini-3.6-flash", "provider_used": "gemini",
        "served_by_provider": None, "status": "success", "degraded": False,
        "finish_reason": "stop", "content": "fixture answer",
        "token_usage": {"completion_tokens": 3},
    }
    return SimpleNamespace(**(fields | overrides))


@pytest.mark.asyncio
async def test_both_catalogues_are_the_same_configured_models_not_active_models(auth, monkeypatch):
    monkeypatch.setattr(core, "_CATALOGUE_COMPLETED_AT", {})
    monkeypatch.setattr(core, "custom_catalog_entries", lambda: [
        {"id": "fixture-custom", "owned_by": "custom:fixture", "provider": "custom:fixture"},
        {"id": "gemini-3.6-flash", "owned_by": "custom:duplicate", "provider": "custom:duplicate"},
        {"id": "auto", "owned_by": "custom:invalid", "provider": "custom:invalid"},
    ])

    async def never(*args, **kwargs):
        raise AssertionError("a catalogue read must not call any inference provider")
    monkeypatch.setattr(core.unified_provider_manager, "execute", never)
    monkeypatch.setattr(core.model_gateway, "stream", never)

    v1_response = await _get(auth, "/v1/models")
    op_response = await _get(auth, "/models")
    assert v1_response.status_code == op_response.status_code == 200
    v1, op = v1_response.json(), op_response.json()
    expected = {entry["id"] for entry in core.MODEL_CATALOG} | {"fixture-custom"}
    assert {row["id"] for row in v1["data"] if row["kind"] == "configured_model"} == expected
    assert {row["model"] for row in op["models"]} == expected
    assert len(v1["data"]) == len(expected) + 1  # auto is a selector, not a model
    assert op["count"] == len(expected)
    assert v1["metadata"] == op["metadata"]
    assert op["metadata"]["configured_model_count"] == len(expected)
    assert op["metadata"]["current_active_model_count"] is None
    assert op["metadata"]["models_with_recent_completed_response"] == 0
    assert all(row["completion_evidence"]["status"] == "unverified" for row in op["models"])
    assert all(row["completion_evidence"]["current_activity"] is None for row in op["models"])
    lite = next(row for row in op["models"] if row["model"] == "gemini-3.5-flash-lite")
    assert lite["context_window"] == core.MODEL_CONTEXT_WINDOWS[lite["model"]]
    assert "vision" not in lite["capabilities"]
    custom = next(row for row in op["models"] if row["model"] == "fixture-custom")
    assert custom["capability_evidence"] == "unverified"


@pytest.mark.parametrize("bad", [
    {"status": "cache_hit"}, {"degraded": True}, {"finish_reason": "length"},
    {"finish_reason": None}, {"content": "  "}, {"provider_used": "groq"},
    {"served_by_provider": "groq"}, {"model_used": "unconfigured"},
    {"token_usage": {"completion_tokens": 0}}, {"token_usage": {"completion_tokens": True}},
])
def test_noncomplete_or_cache_or_unattributed_results_never_count(monkeypatch, bad):
    monkeypatch.setattr(core, "_CATALOGUE_COMPLETED_AT", {})
    core._observe_catalogue_completion(_response(**bad), now=1000.0)
    assert core._CATALOGUE_COMPLETED_AT == {}


@pytest.mark.asyncio
async def test_read_routes_report_only_recent_completed_outcome_not_current_activity(auth, monkeypatch):
    now = time.time()
    monkeypatch.setattr(core, "_CATALOGUE_COMPLETED_AT", {})
    monkeypatch.setattr(core, "custom_catalog_entries", lambda: [])
    core._observe_catalogue_completion(_response(), now=now - 10)
    core._observe_catalogue_completion(_response(model_used="gemini-3.8-flash"),
                                       now=now - core._CATALOGUE_OBSERVATION_WINDOW_SECONDS - 10)
    core._observe_catalogue_completion(_response(model_used="gemini-3.5-flash-lite"), now=now + 1000)
    v1, op = (await _get(auth, "/v1/models")).json(), (await _get(auth, "/models")).json()
    assert v1["metadata"] == op["metadata"]
    assert v1["metadata"]["models_with_recent_completed_response"] == 1
    assert v1["metadata"]["current_active_model_count"] is None
    observed = {row["model"]: row["completion_evidence"] for row in op["models"]}
    assert observed["gemini-3.6-flash"]["status"] == "recent_completed_response_observed"
    assert observed["gemini-3.6-flash"]["observed_at"]
    assert observed["gemini-3.8-flash"]["status"] == "unverified"
    assert observed["gemini-3.5-flash-lite"]["status"] == "unverified"
    assert observed["gemini-3.6-flash"]["current_activity"] is None

@pytest.mark.asyncio
async def test_actual_nonstream_route_records_only_a_completed_fixture(auth, monkeypatch):
    from app.providers.unified_manager import UnifiedExecutionResponse
    monkeypatch.setattr(core, "_CATALOGUE_COMPLETED_AT", {})
    state = {"status": "success", "finish_reason": "stop", "content": "fixture answer"}
    async def execute(_request):
        return UnifiedExecutionResponse(
            provider_used="groq", model_used="openai/gpt-oss-120b", agent_role="system_architect",
            latency_ms=1.0, timestamp=time.time(), token_usage={"prompt_tokens": 4, "completion_tokens": 2},
            **state,
        )
    monkeypatch.setattr(core.unified_provider_manager, "execute", execute)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver", headers=auth) as client:
        payload = {"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": "fixture"}], "max_tokens": 16}
        response = await client.post("/v1/chat/completions", json=payload)
        assert response.status_code == 200
        assert core._CATALOGUE_COMPLETED_AT.get("openai/gpt-oss-120b")
        core._CATALOGUE_COMPLETED_AT.clear()
        state["status"] = "cache_hit"
        response = await client.post("/v1/chat/completions", json=payload)
        assert response.status_code == 200
        assert core._CATALOGUE_COMPLETED_AT == {}


class _StreamFixture:
    def __init__(self, chunks):
        self.chunks = chunks
        self.calls = []
        self.closed = False

    async def stream(self, provider, request, stage_name):
        self.calls.append((provider, request.model, stage_name))
        try:
            for chunk in self.chunks:
                if isinstance(chunk, Exception):
                    raise chunk
                yield chunk
        finally:
            self.closed = True


def _stream_request(model="auto"):
    return core.ChatCompletionRequest(
        model=model, messages=[{"role": "user", "content": "synthetic"}],
        max_tokens=16, stream=True,
    )


@pytest.mark.asyncio
async def test_v1_disconnect_closes_gateway_before_return(monkeypatch):
    gateway = _StreamFixture(["one", "two"])
    monkeypatch.setattr(core, "model_gateway", gateway)
    monkeypatch.setattr(core, "_CATALOGUE_COMPLETED_AT", {})
    response = await core.chat_completions(_stream_request())
    iterator = response.body_iterator
    await anext(iterator)
    await iterator.aclose()
    # Assert before loop exit/finalizer can quietly repair leaked generator.
    assert gateway.closed
    assert len(gateway.calls) == 1
    assert not core._CATALOGUE_COMPLETED_AT


@pytest.mark.asyncio
@pytest.mark.parametrize("chunks,expected_error,partial", [
    (["one", " two"], False, False),
    (["one", RuntimeError("SYNTHETIC_PRIVATE_SENTINEL")], True, True),
    (["", " "], True, False),
    ([RuntimeError("SYNTHETIC_PRIVATE_SENTINEL")], True, False),
])
async def test_v1_stream_is_not_observed_model_completion(monkeypatch, chunks, expected_error, partial):
    gateway = _StreamFixture(chunks)
    monkeypatch.setattr(core, "model_gateway", gateway)
    monkeypatch.setattr(core, "_CATALOGUE_COMPLETED_AT", {})
    response = await core.chat_completions(_stream_request())
    events = [part.removeprefix("data: ").strip() async for part in response.body_iterator]
    assert events[-1] == "[DONE]" and events.count("[DONE]") == 1
    payloads = [json.loads(event) for event in events[:-1]]
    assert gateway.calls == [("groq", "openai/gpt-oss-120b", "chat_stream")]
    assert gateway.closed
    assert not core._CATALOGUE_COMPLETED_AT
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in str(events)
    for item in payloads:
        assert item["provenance"]["requested_model"] == "auto"
        assert item["provenance"]["routed_model"] == "openai/gpt-oss-120b"
        assert item["provenance"]["served_model_verified"] is False
        if "choices" in item:
            assert item["model"] == "openai/gpt-oss-120b"
            assert item["choices"][0]["finish_reason"] is None
    if expected_error:
        assert payloads[-1]["error"]["code"] == "provider_error"
        assert payloads[-1]["partial"] is partial
        assert not any(item.get("stream_status") for item in payloads)
    else:
        assert payloads[-1]["stream_status"] == "transport_ended"
        assert not any(item.get("error") for item in payloads)
