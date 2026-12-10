"""Full offline UTP-162: real gateway, cache and budget, local fake provider."""
from __future__ import annotations

import asyncio
import json
import socket
from unittest.mock import patch

from app.inference_runtime.contracts import Capability, CompletionRequest, CompletionResult, Message, ProviderEndpoint
from app.inference_runtime.gateway import HardenedGateway


class ProviderFixture:
    def __init__(self):
        self.release = asyncio.Event()
        self.started = asyncio.Event()
        self.events = []

    async def complete(self, request, endpoint, api_key):
        assert api_key is None
        self.events.append((request.request_id, "start"))
        self.started.set()
        try:
            await self.release.wait()
        except asyncio.CancelledError:
            self.events.append((request.request_id, "cancel"))
            raise
        self.events.append((request.request_id, "complete"))
        return CompletionResult("fixture answer", endpoint.provider, endpoint.model, 0.01, cost_usd=0.25)

    async def health(self):
        return True


def request(name):
    return CompletionRequest(
        model="local-model", messages=(Message("user", f"Local fixture {name}"),),
        tenant_id="local-test-tenant", request_id=name, cacheable=True, temperature=0,
        timeout_seconds=2.0,
    )


async def wait_for_both(gateway, provider):
    await asyncio.wait_for(provider.started.wait(), 1)
    for _ in range(100):
        if any(entry.waiters == 2 for entry in gateway.dedupe._tasks.values()):
            return
        await asyncio.sleep(0)
    raise AssertionError("both requests did not share the in-flight work")


async def cancel(*tasks):
    for t in tasks:
        t.cancel()
    assert all(isinstance(v, asyncio.CancelledError)
               for v in await asyncio.gather(*tasks, return_exceptions=True))


async def check():
    gateway = HardenedGateway()
    provider = ProviderFixture()
    gateway.register(ProviderEndpoint("recorded-provider", "local-model", frozenset({Capability.CHAT}),
                                      cost_per_1k_input=0.10, cost_per_1k_output=0.20), provider)
    both = request("single-waiter-leaves")
    before = gateway.budget.remaining(both.tenant_id)
    a, b = (asyncio.create_task(gateway.complete(both)) for _ in range(2))
    await wait_for_both(gateway, provider)
    await cancel(a)
    assert provider.events == [(both.request_id, "start")]
    provider.release.set()
    first = await b
    assert first.text == "fixture answer" and not first.cached
    assert provider.events[-1] == (both.request_id, "complete")
    assert abs(gateway.budget.remaining(both.tenant_id) - (before - 0.25)) < 1e-9
    assert (await gateway.complete(both)).cached

    provider.started.clear()
    provider.release.clear()
    gone = request("last-waiter-leaves")
    before_gone = gateway.budget.remaining(gone.tenant_id)
    c, d = (asyncio.create_task(gateway.complete(gone)) for _ in range(2))
    await wait_for_both(gateway, provider)
    await cancel(c, d)
    assert provider.events[-2:] == [(gone.request_id, "start"), (gone.request_id, "cancel")]
    assert not gateway.dedupe._tasks
    assert abs(gateway.budget.remaining(gone.tenant_id) - before_gone) < 1e-9

    provider.release.set()
    retried = await gateway.complete(gone)
    assert not retried.cached and retried.text == "fixture answer"
    assert provider.events[-2:] == [(gone.request_id, "start"), (gone.request_id, "complete")]
    assert abs(gateway.budget.remaining(gone.tenant_id) - (before_gone - 0.25)) < 1e-9
    assert (await gateway.complete(gone)).cached
    assert len(provider.events) == 6
    return {"task": "UTP-162", "execution": "full_named_offline_fixture",
            "provider_events": provider.events, "reservations_returned": True, "cache_checks": 3}


def deny(*args, **kwargs):
    raise AssertionError("network is not permitted in this fixture")


async def isolated():
    with patch.object(socket, "socket", deny), patch.object(socket, "create_connection", deny):
        return await asyncio.wait_for(check(), 5)


if __name__ == "__main__":
    print(json.dumps(asyncio.run(isolated())))
