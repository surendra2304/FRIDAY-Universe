"""Instant SSE integrity via synthetic gateway; no provider or private records."""
import asyncio
import json

import pytest

from app.api import instant_routes as route


class _Gateway:
    def __init__(self, plans):
        self.plans = plans
        self.calls = []
        self.closed = []

    async def stream(self, provider, request, stage_name):
        self.calls.append(provider)
        try:
            for chunk in self.plans[provider]:
                if isinstance(chunk, Exception):
                    raise chunk
                yield chunk
        finally:
            self.closed.append(provider)


def _error():
    return RuntimeError("SYNTHETIC_PRIVATE_SENTINEL")


async def _events(no_cache=True):
    response = await route.instant_stream(route.InstantRequest(prompt="synthetic", no_cache=no_cache))
    return [json.loads(part.removeprefix("data: ").strip()) async for part in response.body_iterator]


@pytest.mark.parametrize("primary,fallback,calls,answer,error,partial", [
    (["one", " two"], [], ["groq"], "one two", False, False),
    (["one", _error()], ["second"], ["groq"], "one", True, True),
    ([_error()], ["second"], ["groq", "gemini"], "second", False, False),
    ([], ["second"], ["groq", "gemini"], "second", False, False),
    (["", " "], ["second"], ["groq", "gemini"], "second", False, False),
    ([], [], ["groq", "gemini"], "", True, False),
    ([_error()], [_error()], ["groq", "gemini"], "", True, False),
    ([_error()], ["second", _error()], ["groq", "gemini"], "second", True, True),
])
def test_stream_never_merges_partial_answers(monkeypatch, primary, fallback, calls, answer, error, partial):
    gateway = _Gateway({"groq": primary, "gemini": fallback})
    monkeypatch.setattr(route, "model_gateway", gateway)
    events = asyncio.run(_events())
    terminal = [event for event in events if event.get("done")]
    assert len(terminal) == 1
    assert terminal[0] == events[-1]
    assert bool(terminal[0].get("error")) is error
    assert bool(terminal[0].get("partial")) is partial
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in str(events)
    assert gateway.calls == calls
    assert gateway.closed == calls
    assert "".join(event.get("token", "") for event in events) == answer


def test_grounded_stream_retains_single_terminal_no_provider(monkeypatch):
    gateway = _Gateway({})
    monkeypatch.setattr(route, "model_gateway", gateway)
    monkeypatch.setattr(route.perf_cache, "get_grounded_answer", lambda prompt: "grounded")
    assert asyncio.run(_events(no_cache=False)) == [
        {"token": "grounded", "done": True, "source": "instant_grounding"},
    ]
    assert gateway.calls == []


def test_client_disconnect_closes_active_stream_without_fallback(monkeypatch):
    gateway = _Gateway({"groq": ["one", "two"]})
    monkeypatch.setattr(route, "model_gateway", gateway)

    async def consume_first():
        response = await route.instant_stream(route.InstantRequest(prompt="synthetic", no_cache=True))
        iterator = response.body_iterator
        await anext(iterator)
        await iterator.aclose()

    asyncio.run(consume_first())
    assert gateway.calls == ["groq"]
    assert gateway.closed == ["groq"]
