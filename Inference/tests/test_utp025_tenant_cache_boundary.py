from __future__ import annotations

import pytest

from app.inference_runtime.config import RuntimeConfig
from app.inference_runtime.contracts import (
    Capability,
    CompletionRequest,
    CompletionResult,
    Message,
    ProviderEndpoint,
)
from app.inference_runtime.gateway import HardenedGateway


class _Transport:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.outage = False

    async def complete(self, request, endpoint, api_key):
        self.calls.append(request.tenant_id)
        if self.outage:
            raise RuntimeError("simulated provider outage")
        return CompletionResult(
            text=f"summary[{request.tenant_id}]={request.context.get('summary')}",
            provider=endpoint.provider,
            model=endpoint.model,
            latency_seconds=0.01,
            total_tokens=4,
        )

    async def health(self):
        return not self.outage


def _gateway(transport: _Transport) -> HardenedGateway:
    gateway = HardenedGateway(
        RuntimeConfig(max_retries=0, request_timeout_seconds=2.0, default_budget_usd=10.0)
    )
    gateway.register(
        ProviderEndpoint(
            provider="fixture-provider",
            model="fixture-model",
            capabilities=frozenset({Capability.CHAT}),
        ),
        transport,
    )
    return gateway


def _request(tenant_id, summary, request_id) -> CompletionRequest:
    kwargs = dict(
        model="fixture-model",
        messages=(Message(role="user", content="Summarize the reporting strategy"),),
        temperature=0.0,
        timeout_seconds=5.0,
        request_id=request_id,
        cacheable=True,
        context={"tenant": tenant_id, "summary": summary},
    )
    if tenant_id is not None:
        kwargs["tenant_id"] = tenant_id
    return CompletionRequest(**kwargs)


@pytest.mark.asyncio
async def test_cache_and_outage_never_cross_tenant_boundary():
    transport = _Transport()
    gateway = _gateway(transport)

    alpha = await gateway.complete(_request("tenant-alpha", "ALPHA-ONLY", "a1"))
    beta = await gateway.complete(_request("tenant-beta", "BETA-ONLY", "b1"))
    assert alpha.text == "summary[tenant-alpha]=ALPHA-ONLY"
    assert beta.text == "summary[tenant-beta]=BETA-ONLY"
    assert transport.calls == ["tenant-alpha", "tenant-beta"]

    alpha_retry = await gateway.complete(_request("tenant-alpha", "ALPHA-ONLY", "a2"))
    beta_retry = await gateway.complete(_request("tenant-beta", "BETA-ONLY", "b2"))
    assert alpha_retry.cached and "ALPHA-ONLY" in alpha_retry.text
    assert beta_retry.cached and "BETA-ONLY" in beta_retry.text
    assert len(transport.calls) == 2

    transport.outage = True
    alpha_outage = await gateway.complete(_request("tenant-alpha", "ALPHA-ONLY", "a3"))
    assert alpha_outage.cached and "ALPHA-ONLY" in alpha_outage.text
    with pytest.raises(RuntimeError, match="simulated provider outage"):
        await gateway.complete(_request("tenant-gamma", "GAMMA-ONLY", "g1"))


@pytest.mark.asyncio
@pytest.mark.parametrize("tenant_id", [None, "", "   "])
async def test_missing_tenant_context_fails_closed_for_cacheable_requests(tenant_id):
    transport = _Transport()
    gateway = _gateway(transport)

    with pytest.raises(ValueError, match="tenant_id is required for cacheable requests"):
        await gateway.complete(_request(tenant_id, "MISSING", "m1"))
    assert transport.calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize("tenant_id", ["default", " System ", "DEFAULT"])
async def test_reserved_tenant_fails_closed(tenant_id):
    transport = _Transport()
    gateway = _gateway(transport)
    with pytest.raises(ValueError, match="tenant_id is required"):
        await gateway.complete(_request(tenant_id, "RESERVED", "r1"))
    assert transport.calls == []


@pytest.mark.asyncio
async def test_cacheable_string_false_not_cached():
    transport = _Transport()
    gateway = _gateway(transport)
    req = _request("tenant-alpha", "ALPHA-ONLY", "s1")
    object.__setattr__(req, "cacheable", "false")
    result = await gateway.complete(req)
    assert not result.cached
    assert transport.calls == ["tenant-alpha"]


@pytest.mark.asyncio
async def test_reserved_tenant_case_and_whitespace_variants_fail_closed():
    """UTP-025 regression: reserved identities stay rejected in any form."""
    for tenant_id in (" DEFAULT ", "System", "sYsTeM", None, 123):
        transport = _Transport()
        gateway = _gateway(transport)
        req = _request("tenant-alpha", "RESERVED", "r2")
        object.__setattr__(req, "tenant_id", tenant_id)
        with pytest.raises(ValueError, match="tenant_id is required"):
            await gateway.complete(req)
        assert transport.calls == []
