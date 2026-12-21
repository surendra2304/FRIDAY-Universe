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
