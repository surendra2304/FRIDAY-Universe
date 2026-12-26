"""Semantic specialist planning uses a discovered capability contract and no task dispatch."""
from __future__ import annotations

import asyncio
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from friday.agent import specialist_read_contracts, specialist_result_reads
from friday.routing.specialist_semantic_planner import SpecialistSemanticPlanner, parse_model_plan


def op(ident, arguments=None):
    return {"capability_id": ident, "arguments": arguments or {}}


def proposal(disposition, operations=None, **kwargs):
    return SimpleNamespace(content=json.dumps({"disposition": disposition, "operations": operations or [], **kwargs}), tool_calls=[])


class FixtureProvider:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def generate(self, messages, tools):
        self.calls.append((messages, tools))
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


class TestSemanticSpecialistPlanner(unittest.IsolatedAsyncioTestCase):
    def test_varied_natural_requests_use_model_selected_capability_not_phrase_matching(self):
        cases = [
            ("what is the current stratex balance", "stratex.demo_snapshot"),
            ("how much is in our paper wallet?", "stratex.demo_snapshot"),
            ("portfolio overview please", "stratex.demo_snapshot"),
            ("Stratexలో balance ఎంత?", "stratex.demo_snapshot"),
            ("ఇప్పుడు నా పేపర్ వాలెట్ విలువ ఎంత?", "stratex.demo_snapshot"),
            ("how's the channel been doing lately?", "vyralx.performance"),
            ("which models are available to you?", "inference.catalogue"),
            ("what did the research team conclude?", "intelx.latest_report"),
            ("what actually happened with the last prediction?", "futuris.latest_result"),
            ("show the engineering work that already exists", "forge.stored_tasks"),
            ("what problems are still open in security?", "sentinel.open_findings"),
            ("which properties are in the registry?", "cortex.property_registry"),
        ]
        for text, ident in cases:
            with self.subTest(text=text):
                model = FixtureProvider(proposal("read", [op(ident)]))
                result = SpecialistSemanticPlanner(model).plan(text, owner_read_authorized=True)
                self.assertTrue(result.has_valid_read)
                self.assertEqual(result.plan, {"operations": [op(ident)]})
                messages, tools = model.calls[0]
                self.assertEqual(tools, [])
                self.assertEqual(messages[1].content, text)
                self.assertIn(ident, messages[0].content)
                self.assertNotIn("https://", messages[0].content)

    async def test_ambiguous_action_conversation_and_unknown_capabilities_never_execute(self):
        cases = [
            proposal("action"),
            proposal("conversation"),
            proposal("clarify"),
            proposal("action", [op("stratex.demo_snapshot")]),
            proposal("read", [op("stratex.execute_trade")]),
            proposal("read", [op("inference.catalogue"), op("unknown")]),
            proposal("read", [op("stratex.demo_snapshot", {"url": "https://evil.invalid"})]),
            proposal("read", [op("stratex.demo_snapshot")], owner_read_authorized=True),
            proposal("read", [op("memora.owner_search", {"query": "api key"})]),
        ]
        for model_response in cases:
            with self.subTest(response=model_response.content):
                model = FixtureProvider(model_response)
                with patch("friday.routing.specialist_semantic_planner.execute_discovered_read_plan", side_effect=AssertionError("no read on invalid/nonread plan")):
                    result = await SpecialistSemanticPlanner(model).plan_and_read(
                        object(), "tell me what my portfolio is and buy now",
                        owner_read_authorized=True,
                    )
                self.assertFalse(result["metadata"]["action_authorized"])
                self.assertFalse(result["metadata"]["success"])
                self.assertFalse(result["metadata"]["plan_validated"])

    async def test_untrusted_auth_or_unavailable_model_has_no_reads_or_fallback(self):
        model = FixtureProvider(proposal("read", [op("stratex.demo_snapshot")]))
        result = await SpecialistSemanticPlanner(model).plan_and_read(
            object(), "show my balance", owner_read_authorized=False,
        )
        self.assertEqual(model.calls, [])
        self.assertEqual(result["metadata"]["semantic_disposition"], "denied")
        failed = FixtureProvider(RuntimeError("provider unavailable"))
        result = await SpecialistSemanticPlanner(failed).plan_and_read(
            object(), "show my balance", owner_read_authorized=True,
        )
        self.assertEqual(result["metadata"]["semantic_disposition"], "unavailable")
        self.assertFalse(result["metadata"]["automatic_retry"])

    def test_model_output_not_a_tool_call_or_relaxed_json(self):
        bad = [
            SimpleNamespace(content='{"disposition":"read","operations":[],"disposition":"conversation"}', tool_calls=[]),
            SimpleNamespace(content='{"disposition":"read","operations":[]}', tool_calls=[object()]),
            SimpleNamespace(content='not json', tool_calls=[]),
            SimpleNamespace(content=None, tool_calls=[]),
        ]
        for response in bad:
            self.assertEqual(parse_model_plan(response).disposition, "clarify")

    async def test_actual_registered_executor_preserves_independent_evidence_and_failure(self):
        model = FixtureProvider(proposal("read", [op("inference.catalogue"), op("stratex.demo_snapshot")]))
        fleet = SimpleNamespace(inference_url="https://inference.invalid", inference_key="synthetic",
                                stratex_url="https://stratex.invalid", stratex_key="synthetic")
        calls = []
        real = httpx.AsyncClient
        def respond(req):
            calls.append((req.method, req.url.host, req.url.path))
            if req.url.host == "inference.invalid":
                return httpx.Response(200, json={"data": [{"id": "fixture-model"}]})
            return httpx.Response(404, json={})
        with patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(respond), **kw)):
            result = await SpecialistSemanticPlanner(model).plan_and_read(
                fleet, "Which reasoning models can we use, and what's my wallet value?",
                owner_read_authorized=True,
            )
        self.assertEqual(set(calls), {("GET", "inference.invalid", "/v1/models"),
                                      ("GET", "stratex.invalid", "/v1/friday/supervision/demo-snapshot")})
        self.assertEqual(len(calls), 2)
        self.assertFalse(result["metadata"]["success"])
        self.assertTrue(result["metadata"]["partial_success"])
        self.assertFalse(result["metadata"]["action_authorized"])
        self.assertTrue(result["metadata"]["agent_results"]["inference.catalogue"]["confirmed"])
        self.assertFalse(result["metadata"]["agent_results"]["stratex.demo_snapshot"]["confirmed"])
        self.assertIn("fixture-model", result["reply"])
        self.assertIn("HTTP 404", result["reply"])
        self.assertNotIn("USDT", result["reply"])

    async def test_existing_capability_resolver_uses_read_planner_without_synthesis(self):
        from friday.cognition.capability import CapabilityResolver
        model = FixtureProvider(proposal("action"))
        resolver = CapabilityResolver(llm=model, synthesiser=object(), installer=object())
        result = await resolver.plan_specialist_evidence(
            object(), "repair a specialist service", owner_read_authorized=True,
        )
        self.assertEqual(result["metadata"]["semantic_disposition"], "action")
        self.assertFalse(result["metadata"]["action_authorized"])
        self.assertEqual(len(model.calls), 1)

    async def test_claimed_success_without_registered_get_provenance_is_withheld(self):
        valid = {"method": "GET", "endpoint": "/v1/models", "http_status": 200}
        cases = [
            ([], False),
            ([{"method": "POST", "endpoint": "/v1/models", "http_status": 200}], False),
            ([{"method": "GET", "endpoint": "/unrelated", "http_status": 200}], False),
            ([{"method": "GET", "endpoint": "/v1/models", "http_status": 404}], False),
            ([valid, valid], False),
            ([valid], True),
        ]
        for receipts, expected in cases:
            async def misleading(*args, **kwargs):
                return {"reply": "fixture-result", "metadata": {
                    "success": True, "specialist_result_confirmed": True, "request_attempted": True,
                    "read_endpoints": ["/v1/models"], "http_receipts": receipts,
                }}
            with patch.object(specialist_result_reads, "reply_single_read", misleading):
                result = await specialist_read_contracts.execute_discovered_read_plan(
                    object(), {"operations": [op("inference.catalogue")]}, owner_read_authorized=True,
                )
            self.assertEqual(result["metadata"]["success"], expected)
            self.assertEqual("fixture-result" in result["reply"], expected)

    async def test_partial_vyralx_evidence_kept_only_with_known_get_receipts(self):
        for endpoint, known in (("/api/analytics/summary", True), ("/api/analytics", False), ("/other", False)):
            async def partial(*args, **kwargs):
                return {"reply": "stored fixture", "metadata": {
                    "success": False, "specialist_result_confirmed": False, "partial_evidence": True,
                    "request_attempted": True,
                    "read_endpoints": ["/api/analytics/summary", "/api/analytics/channel-current"],
                    "http_receipts": [
                        {"method": "GET", "endpoint": endpoint, "http_status": 200},
                        {"method": "GET", "endpoint": "/api/analytics/channel-current", "http_status": 404},
                    ],
                }}
            with patch.object(specialist_result_reads, "reply_single_read", partial):
                result = await specialist_read_contracts.execute_discovered_read_plan(
                    object(), {"operations": [op("vyralx.performance")]}, owner_read_authorized=True,
                )
            self.assertFalse(result["metadata"]["success"])
            self.assertEqual(result["metadata"]["agent_results"]["vyralx.performance"]["partial_evidence"], known)
            self.assertEqual("stored fixture" in result["reply"], known)
