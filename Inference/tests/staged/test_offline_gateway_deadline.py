"""Real local gateway with a deterministic, network-free provider."""
import asyncio
import socket
from time import monotonic
import unittest
from unittest.mock import patch

from app.inference_runtime.config import RuntimeConfig
from app.inference_runtime.contracts import (
    Capability, CompletionRequest, CompletionResult, Message, ProviderEndpoint,
)
from app.inference_runtime.errors import ProviderUnavailable
from app.inference_runtime.gateway import HardenedGateway


def no_network(*args, **kwargs):
    raise AssertionError("This fixture must not open a socket")


class Provider:
    def __init__(self):
        self.calls = 0
        self.cancelled = False

    async def complete(self, req, ep, key):
        assert key is None
        self.calls += 1
        if req.request_id == "slow":
            try:
                await asyncio.sleep(10)
            except asyncio.CancelledError:
                self.cancelled = True
                raise
        if req.request_id == "error":
            raise ValueError("fixture-provider-private-marker")
        return CompletionResult('{"answer": 38}', ep.provider, ep.model, 0.001)


class GatewayDeadline(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        network = patch.object(socket, "socket", no_network)
        network.start()
        self.addCleanup(network.stop)
        self.fake = Provider()
        self.gateway = HardenedGateway(RuntimeConfig(max_retries=2))
        self.gateway.register(
            ProviderEndpoint("fixture-provider", "fixture-model", frozenset({Capability.CHAT, Capability.JSON}), cost_per_1k_input=0.1),
            self.fake,
        )

    def request(self, name, structured=False):
        return CompletionRequest(
            "auto", (Message("user", "owned synthetic input"),),
            timeout_seconds=0.05, request_id=name,
            capabilities=frozenset({Capability.JSON if structured else Capability.CHAT}),
            response_schema={"type": "object", "required": ["answer"]} if structured else None,
        )

    async def test_real_route_reports_actual_model_for_plain_and_structured_calls(self):
        for structured in (False, True):
            result = await self.gateway.complete(self.request("normal", structured))
            self.assertEqual((result.provider, result.model), ("fixture-provider", "fixture-model"))
            self.assertEqual(result.text, '{"answer": 38}')
        self.assertEqual(self.fake.calls, 2)

    async def test_retry_budget_includes_backoff_and_cancels_the_provider(self):
        start = monotonic()
        with self.assertRaises(TimeoutError):
            await asyncio.wait_for(self.gateway.complete(self.request("slow")), 0.5)
        self.assertLess(monotonic() - start, 0.20)
        self.assertTrue(self.fake.cancelled)
        self.assertEqual(self.fake.calls, 1)
        self.assertEqual(self.gateway.budget.remaining("default"), self.gateway.budget.default)

    async def test_raw_provider_failure_does_not_escape_to_caller(self):
        with self.assertRaises(ProviderUnavailable) as failure:
            await self.gateway.complete(self.request("error"))
        self.assertEqual(str(failure.exception), "Inference provider request failed")
        self.assertIsNone(failure.exception.__context__)
        self.assertEqual(self.fake.calls, 1)
