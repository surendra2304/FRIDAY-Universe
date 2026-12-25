"""FRIDAY streaming bounds and grounded terminal receipts, no network or store."""
import asyncio
import json
import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

import app.providers
from app.api import friday_routes as routes
from app.providers import gateway as gateway_module
from app.providers import token_compression
from app.providers.base import ProviderMessage, ProviderRequest
from app.providers.errors import TimeoutError as ProviderTimeoutError


@pytest.fixture
def stream_fixture(monkeypatch):
    calls, closed = [], []
    mode = SimpleNamespace(value="fast")

    class Limiter:
        async def acquire(self):
            return None

        release = Mock()

    limiter = Limiter()
    gateway = object.__new__(gateway_module.ModelGateway)
    gateway.key_pools = {}
    gateway.rate_limiters = {"groq": limiter}
    gateway.health_tracker = Mock()

    class Provider:
        async def stream(self, request):
            calls.append((request.deadline_monotonic, time.monotonic(), request.extra_params.copy()))
            try:
                if mode.value == "partial":
                    yield "first token"
                if mode.value in {"slow", "partial", "late"}:
                    try:
                        await asyncio.sleep(0.5)
                    except asyncio.CancelledError:
                        if mode.value != "late":
                            raise
                        # A misbehaving adapter that swallows cancellation must
                        # not allow late content to become accepted evidence.
                        yield "late token"
                        return
                yield "answer"
            finally:
                closed.append(True)

    monkeypatch.setattr(app.providers, "get_provider", Mock(return_value=Provider()))
    monkeypatch.setattr(gateway_module, "provider_has_credentials", lambda _: True)
    monkeypatch.setattr(gateway_module, "groq_prompt_over_limit", lambda _: False)
    monkeypatch.setattr(gateway_module, "_quota_record", Mock())
    monkeypatch.setattr(gateway_module.settings, "REQUEST_TIMEOUT", 60.0)
    monkeypatch.setattr(token_compression, "compress_provider_request", lambda request: request)
    monkeypatch.setattr(routes, "model_gateway", gateway)
    specialist = SimpleNamespace(id="fixture", model_provider="groq",
                                 model_name="fixture-model", system_instructions="Synthetic")
    monkeypatch.setattr(routes, "orchestrator", SimpleNamespace(
        router=SimpleNamespace(detect_domain_specialist=lambda _: specialist.id),
        registry=SimpleNamespace(get_agent=lambda _: specialist),
    ))
    monkeypatch.setattr(routes.perf_cache, "get_query", Mock(side_effect=AssertionError("no stream cache read")))
    monkeypatch.setattr(routes.perf_cache, "set_query", Mock(side_effect=AssertionError("no stream cache write")))
    return gateway, limiter, mode, calls, closed


@pytest.mark.parametrize(
    "extra,mode,expected,count,partial",
    [
        ({}, "fast", "transport_ended", 1, False),
        ({"max_budget": .01}, "fast", "budget_unsupported", 0, False),
        ({"max_budget": 0}, "fast", "budget_unsupported", 0, False),
        ({"max_budget": None}, "fast", "transport_ended", 1, False),
        ({"max_latency": True}, "fast", 422, 0, False),
        ({"max_latency": 0}, "fast", 422, 0, False),
        ({"max_latency": -1}, "fast", 422, 0, False),
        ({"max_latency": "5"}, "fast", 422, 0, False),
        ({"max_budget": True}, "fast", 422, 0, False),
        ({"max_budget": -1}, "fast", 422, 0, False),
        ({"max_budget": "0"}, "fast", 422, 0, False),
        ({"max_latency": .1}, "slow", "provider_timeout", 1, False),
        ({"max_latency": .1}, "partial", "provider_timeout", 1, True),
        ({"max_latency": .1}, "late", "provider_timeout", 1, False),
        ({"context_data": {"private": "fixture-only"}}, "fast", "context_unsupported", 0, False),
        ({"require_evidence": True}, "fast", "evidence_unavailable", 0, False),
        ({"max_latency": None}, "fast", "transport_ended", 1, False),
    ],
)
def test_mounted_friday_stream_bounds(stream_fixture, extra, mode, expected, count, partial):
    gateway, limiter, script, calls, closed = stream_fixture
    script.value = mode
    app = FastAPI()
    app.include_router(routes.friday_router)
    app.dependency_overrides[routes.verify_friday_api_key] = lambda: True
    with TestClient(app) as client:
        resp = client.post("/v1/friday/stream", json={
            "question": "synthetic request", "require_evidence": False, **extra,
        })
    assert len(calls) == count
    assert len(closed) == count
    assert limiter.release.call_count == count
    if expected == 422:
        assert resp.status_code == 422
        return
    assert resp.status_code == 200
    events = [json.loads(line[6:]) for line in resp.text.splitlines() if line.startswith("data: ")]
    terminal, = [event for event in events if event.get("done") is True]
    assert (terminal.get("code") or terminal["answer_status"]) == expected
    if expected == "provider_timeout":
        assert terminal["partial"] is partial
        assert terminal["answer_status"] == ("partial" if partial else "unavailable")
        assert "late token" not in resp.text
    if count == 0:
        assert len(events) == 1 and terminal["evidence_class"] == "unavailable"
    elif mode == "fast":
        # Explicit null inherits the gateway budget rather than the schema default.
        deadline, started, _ = calls[0]
        budget = 60.0 if extra.get("max_latency", 5.0) is None else 5.0
        assert 0 < deadline - started <= budget
        assert deadline - started > budget - 1.0


@pytest.mark.parametrize("field", ["max_latency", "max_budget"])
@pytest.mark.parametrize("bad", [True, False, -1, float("nan"), float("inf"), float("-inf"), "5"])
def test_stream_only_limit_is_strict(field, bad):
    with pytest.raises(ValidationError):
        routes.FridayStreamRequest(question="synthetic", **{field: bad})


def test_stream_limits_preserve_ask_and_debate_schema():
    assert routes.FridayStreamRequest(question="synthetic").max_latency == 5.0
    assert routes.FridayStreamRequest(question="synthetic", max_latency=None).max_latency is None
    assert routes.FridayStreamRequest(question="synthetic", max_budget=0).max_budget == 0.0
    with pytest.raises(ValidationError):
        routes.FridayStreamRequest(question="synthetic", max_latency=0)
    # No new constraints on the existing /ask and /debate input model.
    for field, legacy_value in [("max_latency", True), ("max_latency", 0),
                                ("max_budget", -1), ("max_budget", 0), ("max_budget", True)]:
        assert getattr(routes.FridayRequest(question="synthetic", **{field: legacy_value}), field) == float(legacy_value)


@pytest.mark.parametrize("case", ["expired", "request_tighter", "inherited_tighter"])
@pytest.mark.asyncio
async def test_gateway_honors_same_absolute_deadline_without_mutating_request(stream_fixture, case):
    gateway, limiter, script, calls, closed = stream_fixture
    now = time.monotonic()
    deadline = now - 1 if case == "expired" else now + (10 if case == "request_tighter" else .2)
    timeout = .2 if case == "request_tighter" else 10
    request = ProviderRequest(
        messages=[ProviderMessage(role="user", content="fixture")],
        model="fixture-model", deadline_monotonic=deadline, extra_params={"timeout": timeout},
    )
    if case == "expired":
        with pytest.raises(ProviderTimeoutError):
            async for _ in gateway.stream("groq", request):
                pytest.fail("expired request yielded a token")
        assert not calls and not closed and limiter.release.call_count == 0
    else:
        assert [token async for token in gateway.stream("groq", request)] == ["answer"]
        assert len(calls) == len(closed) == limiter.release.call_count == 1
        effective, started, _ = calls[0]
        assert effective <= deadline
        assert 0 < effective - started <= .2
    assert request.deadline_monotonic == deadline
    assert request.extra_params == {"timeout": timeout}


@pytest.mark.parametrize("deadline", [True, float("nan"), float("inf")])
@pytest.mark.asyncio
async def test_invalid_inherited_deadline_blocks_before_provider(stream_fixture, deadline):
    gateway, limiter, script, calls, closed = stream_fixture
    request = ProviderRequest.model_construct(
        messages=[ProviderMessage(role="user", content="fixture")],
        model="fixture-model", deadline_monotonic=deadline, extra_params={},
    )
    with pytest.raises(ValueError):
        async for _ in gateway.stream("groq", request):
            pytest.fail("invalid inherited deadline yielded a token")
    assert not calls and not closed and limiter.release.call_count == 0
