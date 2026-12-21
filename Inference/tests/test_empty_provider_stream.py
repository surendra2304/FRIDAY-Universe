"""Text streams must not certify an empty provider response as an answer."""
import json

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import v1_core_routes as routes


def _frames(client):
    response = client.post("/chat/completions", json={
        "model": "auto",
        "messages": [{"role": "user", "content": "Synthetic test prompt"}],
        "stream": True,
    })
    assert response.status_code == 200, response.text  # SSE errors are in-band
    raw = [line.removeprefix("data: ") for line in response.text.splitlines() if line.startswith("data: ")]
    assert raw[-1] == "[DONE]" and raw.count("[DONE]") == 1
    return [json.loads(frame) for frame in raw[:-1]]


def test_provider_silence_is_not_a_completed_answer_and_next_request_recovers(monkeypatch):
    attempts = iter([[], [" ", "\n"], ["నమస్కారం", " ", "Surendra"]])

    async def stream(**kwargs):
        for text in next(attempts):
            yield text

    monkeypatch.setattr(routes.model_gateway, "stream", stream)
    app = FastAPI()
    app.post("/chat/completions")(routes.chat_completions)
    client = TestClient(app)
    for _ in range(2):
        frames = _frames(client)
        assert frames[-1]["error"]["code"] == "empty_completion"
        assert not any(first["finish_reason"] == "stop" for frame in frames for first in frame.get("choices", []))

    recovered = _frames(client)
    answer = "".join(chunk["delta"].get("content", "") for frame in recovered for chunk in frame["choices"])
    assert answer == "నమస్కారం Surendra"
    assert recovered[-1]["choices"][0]["finish_reason"] == "stop"


def test_stream_failure_after_partial_text_is_still_not_success(monkeypatch):
    async def stream(**kwargs):
        yield "partial answer"
        raise RuntimeError("internal provider exception")

    monkeypatch.setattr(routes.model_gateway, "stream", stream)
    app = FastAPI()
    app.post("/chat/completions")(routes.chat_completions)
    frames = _frames(TestClient(app))
    assert frames[0]["choices"][0]["delta"]["content"] == "partial answer"
    assert frames[-1]["error"]["code"] == "provider_error"
    assert "internal provider exception" not in str(frames)
    assert not any(first["finish_reason"] == "stop" for frame in frames for first in frame.get("choices", []))


def _nonstream_result(content, model="fixture-primary"):
    from types import SimpleNamespace

    return SimpleNamespace(
        degraded=False, model_used=model, content=content, error=None,
        token_usage={"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
        finish_reason="stop", provider_used="fixture", served_by_provider=None,
        served_by_policy=False, fallback_reason=None,
    )


def test_nonstream_blank_success_reports_unavailable_and_recovers(monkeypatch):
    attempts = iter([_nonstream_result(""), _nonstream_result(" \n"), _nonstream_result("నమస్కారం")])

    async def execute(request):
        return next(attempts)

    monkeypatch.setattr(routes.unified_provider_manager, "execute", execute)
    monkeypatch.setattr(routes, "_estimate_context_tokens", lambda _: 0)
    recorded = []
    monkeypatch.setattr(routes, "_CATALOG_PROVIDERS", {"fixture-primary": "groq"})
    monkeypatch.setattr(routes.model_servability_tracker, "record_serve", recorded.append)
    app = FastAPI()
    app.post("/chat/completions")(routes.chat_completions)
    client = TestClient(app)
    request = {"model": "auto", "messages": [{"role": "user", "content": "fixture"}]}
    for _ in range(2):
        response = client.post("/chat/completions", json=request)
        assert response.status_code == 503, response.text
        assert response.json()["error"]["code"] == "empty_completion"
        assert response.json()["retryable"] is True
    recovered = client.post("/chat/completions", json=request)
    assert recovered.status_code == 200
    assert recovered.json()["choices"][0]["message"]["content"] == "నమస్కారం"
    assert recorded == ["fixture-primary"]


def test_named_nonstream_model_can_use_bounded_retry_after_blank_answer(monkeypatch):
    calls = []
    outcomes = []

    async def execute(request):
        calls.append(request.model)
        if len(calls) == 1:
            return _nonstream_result(" \t")
        return _nonstream_result("Recovered text", "fixture-secondary")

    monkeypatch.setattr(routes.unified_provider_manager, "execute", execute)
    monkeypatch.setattr(routes, "_CATALOG_PROVIDERS", {"fixture-primary": "groq", "fixture-secondary": "groq"})
    monkeypatch.setattr(routes, "_provider_for_model", lambda _: "groq")
    monkeypatch.setattr(routes, "_is_custom_model", lambda _: False)
    monkeypatch.setattr(routes.model_servability_tracker, "is_quarantined", lambda _: False)
    monkeypatch.setattr(routes.model_servability_tracker, "record_outcome", lambda *args: outcomes.append(args))
    monkeypatch.setattr(routes, "_select_best_suitable", lambda *_args, **_kwargs: {
        "model": "fixture-secondary", "provider": "groq", "selected_as": "fixture",
        "downgrade": False, "downgrade_reason": "", "servability": "fixture",
        "quarantined_alternates": [], "probe": False,
    })
    app = FastAPI()
    app.post("/chat/completions")(routes.chat_completions)
    response = TestClient(app).post("/chat/completions", json={
        "model": "fixture-primary", "messages": [{"role": "user", "content": "fixture"}],
    })
    assert response.status_code == 200, response.text
    assert response.json()["choices"][0]["message"]["content"] == "Recovered text"
    assert calls == ["fixture-primary", "fixture-secondary"]
    assert outcomes == [("fixture-primary", "failed"), ("fixture-secondary", "served")]
