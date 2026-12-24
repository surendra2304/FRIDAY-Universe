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


async def _events(no_cache=True, prompt="synthetic"):
    response = await route.instant_stream(route.InstantRequest(prompt=prompt, no_cache=no_cache))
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
    assert asyncio.run(_events(no_cache=False, prompt="Who are you?")) == [
        {"token": "I am Inference, the FRIDAY Universe inference engine.", "done": True, "source": "instant_grounding",
         "evidence_class": "local_service_identity", "answer_status": "identity"},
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


@pytest.mark.asyncio
async def test_actual_instant_ask_never_uses_legacy_shared_or_canned_answers(auth, monkeypatch):
    from httpx import ASGITransport, AsyncClient
    from app.main import app
    from app.providers.base import ProviderResponse
    from app.performance_cache import perf_cache

    def forbidden(*args, **kwargs):
        pytest.fail("instant generated answers must not use legacy shared cache or canned operational facts")
    for method in ("get_grounded_answer", "get_query", "set_query"):
        monkeypatch.setattr(perf_cache, method, forbidden)

    calls = []
    async def execute(providers, request, stage_name):
        assert providers == ["groq", "gemini"]
        assert stage_name == "instant_race"
        assert "no live operational evidence" in request.system_instruction
        calls.append((request.messages[0].content, request.max_tokens))
        return ProviderResponse(content=f"synthetic fresh answer {len(calls)}",
                                model="fixture-model", provider="fixture", completion_tokens=4)
    monkeypatch.setattr(route.model_gateway, "execute_speculative", execute)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver", headers=auth) as client:
        entries = [
            ("status", "alpha", 50),
            ("health", "alpha", 50),
            ("what is friday universe", "alpha", 50),
            ("who are you and what is the portfolio", "alpha", 50),
            ("what is inference in statistics", "alpha", 50),
            ("my report", "alpha", 50),
            ("my report", "beta", 50),
            ("my report", "beta", 200),
            ("my report!", "beta", 200),
            ("MY REPORT", "beta", 200),
        ]
        for n, (prompt, caller, bound) in enumerate(entries, 1):
            response = await client.post("/v1/instant/ask", json={
                "prompt": prompt, "caller_id": caller, "max_tokens": bound,
            })
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["answer"] == f"synthetic fresh answer {n}"
            assert body["evidence_class"] == "generated_answer_unverified"
            assert not body["cached"]
        identity = await client.post("/v1/instant/ask", json={"prompt": "Who are you?"})
        assert identity.json()["evidence_class"] == "local_service_identity"
        assert identity.json()["answer_status"] == "identity"
        fresh = await client.post("/v1/instant/ask", json={"prompt": "Who are you?", "no_cache": True})
        assert fresh.json()["answer"] == "synthetic fresh answer 11"
    assert calls == [(prompt, bound) for prompt, _, bound in entries] + [("Who are you?", 1024)]


@pytest.mark.asyncio
@pytest.mark.parametrize("content,finish,expected", [
    ("answer", "stop", "completion_reported"),
    ("truncated", "length", "partial"),
    ("answer", None, "completion_unverified"),
    ("   ", "stop", "unavailable"),
])
async def test_actual_instant_ask_distinguishes_completion_from_live_evidence(auth, monkeypatch, content, finish, expected):
    from httpx import ASGITransport, AsyncClient
    from app.main import app
    from app.providers.base import ProviderResponse

    async def execute(*args, **kwargs):
        return ProviderResponse(content=content, model="fixture-model", provider="fixture",
                                finish_reason=finish, completion_tokens=4,
                                raw_response={"speculative_race": {"winner": "groq", "served_by": "wrong"}})
    monkeypatch.setattr(route.model_gateway, "execute_speculative", execute)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver", headers=auth) as client:
        response = await client.post("/v1/instant/ask", json={"prompt": "synthetic"})
    assert response.status_code == 200
    result = response.json()
    assert result["answer_status"] == expected
    assert result["cached"] is False
    if expected == "unavailable":
        assert result["evidence_class"] == "unavailable"
    else:
        assert result["evidence_class"] == "generated_answer_unverified"
        assert result["provider"] == "fixture"
        assert result["speculative_race"]["served_by"] == "fixture"


@pytest.mark.asyncio
async def test_actual_instant_failure_does_not_echo_private_prompt_or_error(auth, monkeypatch, caplog):
    from httpx import ASGITransport, AsyncClient
    from app.main import app

    async def fail(*args, **kwargs):
        raise RuntimeError("SYNTHETIC_PRIVATE_ERROR")
    monkeypatch.setattr(route.model_gateway, "execute_speculative", fail)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver", headers=auth) as client:
        result = await client.post("/v1/instant/ask", json={"prompt": "SYNTHETIC_PRIVATE_PROMPT"})
    assert result.status_code == 200
    assert result.json()["evidence_class"] == "unavailable"
    assert "SYNTHETIC_PRIVATE" not in result.text
    assert "SYNTHETIC_PRIVATE_ERROR" not in caplog.text


@pytest.mark.parametrize("prompt", ["status", "health", "what is friday universe", "what is inference in statistics"])
def test_stream_does_not_return_canned_operational_claim(monkeypatch, prompt):
    gateway = _Gateway({"groq": ["fresh fixture"], "gemini": []})
    monkeypatch.setattr(route, "model_gateway", gateway)
    events = asyncio.run(_events(no_cache=False, prompt=prompt))
    assert gateway.calls == ["groq"]
    assert events[0]["token"] == "fresh fixture"
    assert events[-1]["answer_status"] == "transport_ended"
    assert all(event["evidence_class"] == "generated_answer_unverified" for event in events)


@pytest.mark.asyncio
@pytest.mark.parametrize("after_text", [True, False])
async def test_actual_gemini_adapter_retry_never_splices_answer(monkeypatch, after_text):
    """Use real Gemini SSE parsing inside the actual instant entrypoint."""
    from types import SimpleNamespace
    import httpx
    from app.providers import gemini

    monkeypatch.setattr(gemini, "settings", SimpleNamespace(get_provider_keys=lambda _: [], GEMINI_FLASH_THINKING_BUDGET=0))
    provider = gemini.GeminiProvider(api_key="fixture-a,fixture-b")
    calls, closed = [], []

    def frame(text):
        return ("data: " + json.dumps({"candidates": [{"content": {"parts": [{"text": text}]}}]})
                + "\n\n").encode()

    class FixtureStream(httpx.AsyncByteStream):
        def __init__(self, index):
            self.index = index
        async def __aiter__(self):
            if self.index == 0:
                if after_text:
                    yield frame("first fixture")
                raise httpx.ReadError("fixture interrupted")
            yield frame("replacement fixture")
            yield b"data: [DONE]\n\n"
        async def aclose(self):
            closed.append(self.index)

    def handle(request):
        assert request.url.host == "generativelanguage.googleapis.com"
        calls.append(request.headers.get("x-goog-api-key"))
        return httpx.Response(200, stream=FixtureStream(len(calls) - 1))

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle), trust_env=False) as client:
        async def shared_client():
            return client
        monkeypatch.setattr(gemini, "get_shared_client", shared_client)

        # First provider fails before any text, then the real Gemini adapter
        # receives the same instant request; no real network/provider is used.
        async def stream(name, request, stage_name):
            if name == "groq":
                raise RuntimeError("fixture primary unavailable")
            assert name == "gemini"
            async for token in provider.stream(request):
                yield token

        monkeypatch.setattr(route, "model_gateway", SimpleNamespace(stream=stream))
        events = await _events()

    terminal = [event for event in events if event.get("done")]
    assert len(terminal) == 1 and terminal[0] == events[-1]
    assert "".join(event.get("token", "") for event in events) == (
        "first fixture" if after_text else "replacement fixture")
    assert calls == (["fixture-a"] if after_text else ["fixture-a", "fixture-b"])
    assert closed == ([0] if after_text else [0, 1])
    if after_text:
        assert terminal[0]["answer_status"] == "partial"
        assert terminal[0]["partial"] is True
    else:
        assert terminal[0]["answer_status"] == "transport_ended"
    assert "fixture interrupted" not in str(events)


@pytest.mark.parametrize("primary,fallback,calls,answer,status,provider", [
    (["one", " two"], [], ["groq"], "one two", "transport_ended", "groq"),
    (["one", _error()], ["second"], ["groq"], "one", "partial", "groq"),
    ([_error()], ["second"], ["groq", "gemini"], "second", "transport_ended", "gemini"),
    ([], ["second"], ["groq", "gemini"], "second", "transport_ended", "gemini"),
    (["", " ", _error()], ["second"], ["groq", "gemini"], "second", "transport_ended", "gemini"),
    ([], [" ", ""], ["groq", "gemini"], "", "unavailable", None),
    ([_error()], ["second", _error()], ["groq", "gemini"], "second", "partial", "gemini"),
])
def test_peer_agent_stream_truthful_terminal(monkeypatch, caplog, primary, fallback, calls, answer, status, provider):
    from app.api import agent_routes as peer

    gateway = _Gateway({"groq": primary, "gemini": fallback})
    monkeypatch.setattr(peer, "model_gateway", gateway)

    async def consume():
        response = await peer.agent_stream_endpoint(peer.AgentAssistRequest(
            prompt="synthetic", caller_agent="forge", task_type="code",
        ))
        return [json.loads(part.removeprefix("data: ").strip()) async for part in response.body_iterator]

    events = asyncio.run(consume())
    terminal = [event for event in events if event.get("done")]
    assert len(terminal) == 1 and terminal[0] == events[-1]
    assert terminal[0]["answer_status"] == status
    assert terminal[0]["provider"] == provider
    assert bool(terminal[0].get("partial")) is (status == "partial")
    assert bool(terminal[0].get("error")) is (status != "transport_ended")
    assert terminal[0]["evidence_class"] == ("unavailable" if status == "unavailable" else "generated_answer_unverified")
    assert gateway.calls == gateway.closed == calls
    assert "".join(event.get("token", "") for event in events) == answer
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in str(events)
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in caplog.text


def test_peer_agent_disconnect_closes_active_stream_without_fallback(monkeypatch):
    from app.api import agent_routes as peer

    gateway = _Gateway({"groq": ["one", "two"]})
    monkeypatch.setattr(peer, "model_gateway", gateway)

    async def consume_first():
        response = await peer.agent_stream_endpoint(peer.AgentAssistRequest(prompt="synthetic"))
        iterator = response.body_iterator
        assert json.loads((await anext(iterator)).removeprefix("data: ").strip())["token"] == "one"
        await iterator.aclose()
        assert gateway.closed == ["groq"]  # must already be released, not eventual GC

    asyncio.run(consume_first())
    assert gateway.calls == ["groq"]


@pytest.mark.asyncio
async def test_actual_peer_stream_fallback_isolates_request_and_reports_serving_provider(auth, monkeypatch):
    from httpx import ASGITransport, AsyncClient
    from app.api import agent_routes as peer
    from app.main import app

    calls = []

    async def stream(provider, request, stage_name):
        calls.append((provider, request.model, request.messages[0].content))
        if provider == "groq":
            request.messages[0].content = "changed fixture"
            yield " "
            raise RuntimeError("empty fixture")
        yield "fresh reply"

    monkeypatch.setattr(peer, "model_gateway", type("Fixture", (), {"stream": staticmethod(stream)})())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver", headers=auth) as client:
        response = await client.post("/v1/agent/stream", json={"prompt": "synthetic", "caller_agent": "forge"})
    assert response.status_code == 200
    events = [json.loads(line.removeprefix("data: ")) for line in response.text.splitlines() if line.startswith("data: ")]
    assert calls == [
        ("groq", "openai/gpt-oss-120b", "synthetic"),
        ("gemini", "gemini-3.6-flash", "synthetic"),
    ]
    assert events[-1]["provider"] == "gemini"
    assert events[-1]["answer_status"] == "transport_ended"
    assert "".join(event.get("token", "") for event in events) == "fresh reply"
