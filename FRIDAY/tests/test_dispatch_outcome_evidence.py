"""Isolated FRIDAY dispatch + task ledger regressions, using stubbed HTTP replies."""
import asyncio
import json
import unittest
from unittest.mock import patch

import httpx

from friday_core import universe_dispatch_bus as core
from friday_core.task_records import TaskRecordStore


class DispatchOutcomeEvidenceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.store = TaskRecordStore()
        self.bus = core.UniverseDispatchBus(task_records=self.store)
        for agent in ("Futuris", "IntelX", "VyralX"):
            self.bus.register_agent(
                agent, "https://" + agent.lower() + ".invalid",
                max_retries=0, action_path="/v1/task/execute",
            )
        self.calls = []
        self.reply = {}
        self.async_client = httpx.AsyncClient
        self.sync_client = httpx.Client
        self.transport = httpx.MockTransport(self.peer_response)

    def peer_response(self, request):
        body = json.loads(request.content)
        self.calls.append((request.url.host, body["task_id"]))
        code, payload = self.reply[request.url.host]
        return httpx.Response(code, json=payload)

    def fake_async_client(self, **kwargs):
        return self.async_client(transport=self.transport, trust_env=False)

    def test_sync_application_failure_is_not_completion(self):
        self.reply["futuris.invalid"] = (
            200, {"status": "failed", "error": "fixture observations unavailable"}
        )
        with self.sync_client(transport=self.transport, trust_env=False) as client:
            with patch.object(core, "_sync_client", return_value=client):
                receipt = self.bus.dispatch("Futuris", "summarize", {}, task_id="fixture-failed")
        self.assertEqual(receipt.status, "failed")
        self.assertEqual(receipt.error, "fixture observations unavailable")
        self.assertEqual(self.store.get("fixture-failed").status, "failed")
        self.assertEqual(core.UniverseDispatchBus(self.store).get_receipt("fixture-failed")["status"], "failed")
        self.assertEqual(self.calls, [("futuris.invalid", "fixture-failed")])
        self.assertFalse(self.bus.check_circuit("Futuris"))

    async def test_success_pending_and_explicit_failure_are_distinct(self):
        self.reply = {
            "futuris.invalid": (200, {"status": "failed", "error": "fixture observations unavailable"}),
            "intelx.invalid": (200, {"status": "completed", "result": "fixture research receipt"}),
            "vyralx.invalid": (202, {"id": "fixture-render"}),
        }
        with patch.object(core.httpx, "AsyncClient", side_effect=self.fake_async_client):
            done = await asyncio.gather(
                self.bus.dispatch_async("Futuris", "summarize", {}, task_id="fixture-failed"),
                self.bus.dispatch_async("IntelX", "research", {}, task_id="fixture-complete"),
                self.bus.dispatch_async("VyralX", "prepare", {}, task_id="fixture-pending"),
            )
        self.assertEqual([r.status for r in done], ["failed", "completed", "accepted"])
        self.assertEqual([self.store.get(r.task_id).status for r in done],
                         ["failed", "completed", "dispatched"])
        restored = core.UniverseDispatchBus(self.store)
        self.assertEqual(restored.get_receipt("fixture-complete")["result"], "fixture research receipt")
        self.assertEqual(len(self.calls), 3)
        self.assertFalse(self.bus.check_circuit("Futuris"))

    async def test_unavailable_transport_still_opens_only_its_own_circuit(self):
        self.reply = {
            "futuris.invalid": (503, {"error": "fixture service unavailable"}),
            "intelx.invalid": (200, {"result": "fixture research receipt"}),
        }
        with patch.object(core.httpx, "AsyncClient", side_effect=self.fake_async_client):
            for n in range(3):
                result = await self.bus.dispatch_async(
                    "Futuris", "summarize", {}, task_id=f"fixture-outage-{n}",
                )
                self.assertEqual(result.status, "failed")
                self.assertIn("HTTP 503", result.error)
            self.assertTrue(self.bus.check_circuit("Futuris"))
            self.assertFalse(self.bus.check_circuit("IntelX"))
            result = await self.bus.dispatch_async(
                "IntelX", "research", {}, task_id="fixture-research",
            )
        self.assertEqual(result.status, "completed")
        self.assertEqual(len(self.calls), 4)
