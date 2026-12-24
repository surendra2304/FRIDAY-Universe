"""Real typed gateway requests under synthetic execute; no provider/DB calls."""
import asyncio
import time
from types import SimpleNamespace

import pytest

from app.providers.base import ProviderMessage, ProviderRequest, ProviderResponse
from app.providers.gateway import ModelGateway
from app.providers.errors import TimeoutError as ProviderTimeoutError


def _request(model="gemini-3.8-flash", **updates):
    fields = dict(
        messages=[ProviderMessage(role="user", content="synthetic fixture")],
        system_instruction="fixture instruction", model=model, temperature=0.2,
        max_tokens=42, response_schema={"type": "object", "properties": {"x": {"type": "string"}}},
        extra_params={"timeout": 2.0, "nested": {"labels": ["fixture"]}},
        deadline_monotonic=time.monotonic() + 1.5,
    )
    fields.update(updates)
    return ProviderRequest(**fields)


def _answer(provider, model):
    return ProviderResponse(content='{"x":"fixture"}', provider=provider,
                            model=model, completion_tokens=4)


@pytest.mark.asyncio
@pytest.mark.parametrize("model,expected", [
    ("gemini-3.8-flash", {"groq": "openai/gpt-oss-120b", "gemini": "gemini-3.8-flash"}),
    ("openai/gpt-oss-120b", {"groq": "openai/gpt-oss-120b", "gemini": "gemini-3.8-flash"}),
])
async def test_typed_racers_deep_isolate_remapped_and_unmapped_payloads(model, expected):
    request = _request(model)
    original = request.model_dump()
    entered = asyncio.Event()
    mutated = asyncio.Event()
    seen = {}

    async def execute(provider, attempt, **kwargs):
        assert kwargs["stage_name"] == "fixture"
        seen[provider] = attempt
        assert attempt.model == expected[provider]
        assert attempt.deadline_monotonic == original["deadline_monotonic"]
        assert 0 < attempt.extra_params["timeout"] <= 1.5
        assert attempt.response_schema == original["response_schema"]
        assert attempt.extra_params["nested"] == {"labels": ["fixture"]}
        assert attempt.messages[0].content == "synthetic fixture"
        assert attempt.system_instruction == "fixture instruction"
        assert attempt.max_tokens == 42 and attempt.temperature == 0.2
        if len(seen) == 2:
            entered.set()
        await entered.wait()
        if provider == "groq":
            attempt.response_schema["properties"]["x"]["type"] = "number"
            attempt.extra_params["nested"]["labels"].append("changed")
            attempt.messages[0].content = "changed"
            mutated.set()
            await asyncio.Future()  # healthy sibling wins and drains us
        await mutated.wait()
        assert attempt.response_schema == original["response_schema"]
        assert attempt.extra_params["nested"] == original["extra_params"]["nested"]
        assert attempt.messages[0].content == "synthetic fixture"
        return _answer(provider, attempt.model)

    gateway = SimpleNamespace(execute=execute)
    result = await ModelGateway.execute_speculative(
        gateway, ["groq", "gemini"], request, stage_name="fixture", timeout=10,
    )
    assert result.provider == "gemini"
    assert request.model_dump() == original
    assert seen["groq"] is not seen["gemini"] and all(x is not request for x in seen.values())


@pytest.mark.asyncio
async def test_single_provider_preserves_explicit_model_and_caller_fields():
    request = _request("custom-explicit", extra_params={"timeout": 0.8, "nested": {"labels": ["fixture"]}})
    original = request.model_dump()

    async def execute(provider, attempt, **kwargs):
        assert provider == "local" and attempt.model == "custom-explicit"
        assert attempt.response_schema == original["response_schema"]
        assert 0 < attempt.extra_params["timeout"] <= 0.8
        assert attempt.deadline_monotonic <= time.monotonic() + 0.8
        attempt.extra_params["nested"]["labels"].append("changed")
        return _answer(provider, attempt.model)

    result = await ModelGateway.execute_speculative(SimpleNamespace(execute=execute), ["local"], request, timeout=3)
    assert result.model == "custom-explicit"
    assert request.model_dump() == original


@pytest.mark.asyncio
@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan"), True])
async def test_invalid_explicit_race_budget_does_not_dispatch(timeout):
    async def never(*_, **__):
        pytest.fail("invalid timeout must not dispatch")
    with pytest.raises(ValueError):
        await ModelGateway.execute_speculative(SimpleNamespace(execute=never), ["local"], _request(), timeout=timeout)


@pytest.mark.asyncio
async def test_expired_inherited_deadline_prevents_race_and_actual_inner_entry():
    request = _request(deadline_monotonic=time.monotonic() - 1)
    original = request.model_dump()
    async def never(*_, **__):
        pytest.fail("expired deadline must not dispatch")
    with pytest.raises(ProviderTimeoutError):
        await ModelGateway.execute_speculative(SimpleNamespace(execute=never), ["local", "other"], request)
    # Actual gateway inner path checks inherited deadline before any provider
    # import or limiter acquisition, regardless of a generous relative timeout.
    with pytest.raises(ProviderTimeoutError):
        await ModelGateway._execute_inner(SimpleNamespace(), "local", request)
    assert request.model_dump() == original


@pytest.mark.asyncio
@pytest.mark.parametrize("providers", [["local"], ["local", "other"]])
async def test_race_deadline_bounds_hung_siblings_and_drains_them(providers):
    active, cleaned = set(), set()
    request = _request(deadline_monotonic=time.monotonic() + 0.5)
    original = request.model_dump()

    async def execute(provider, attempt, **kwargs):
        active.add(provider)
        try:
            await asyncio.Future()
        finally:
            cleaned.add(provider)

    start = time.monotonic()
    with pytest.raises(ProviderTimeoutError):
        await ModelGateway.execute_speculative(SimpleNamespace(execute=execute), providers, request, timeout=10)
    assert time.monotonic() - start < 2.0
    assert active == cleaned == set(providers)
    assert request.model_dump() == original


def test_huge_deadline_typed():
    from app.providers.gateway import _finite_number
    assert _finite_number(10**400) is False
    assert _finite_number(1.0) is True
