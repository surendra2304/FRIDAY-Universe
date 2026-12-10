"""Isolated FRIDAY dispatch + task ledger regressions, using stubbed HTTP replies."""
import asyncio
import json
import unittest
from unittest.mock import patch

import httpx

from friday_core import universe_dispatch_bus as core
from friday_core.task_records import TaskRecordStore
from friday_core.universe_task_router import UniverseTaskRouter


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

    async def test_identical_completion_redelivery_preserves_original_receipt(self):
        self.reply = {"vyralx.invalid": (202, {"id": "local-queued"})}
        with patch.object(core.httpx, "AsyncClient", side_effect=self.fake_async_client):
            accepted = await self.bus.dispatch_async(
                "VyralX", "prepare", {}, task_id="fixture-callback",
            )
        self.assertEqual(accepted.status, "accepted")
        finished = core.time.time() + 1
        with patch.object(core.time, "time", return_value=finished):
            self.bus.record_agent_completion("fixture-callback", "completed", "local result")
        original = self.bus.get_receipt("fixture-callback")
        history_len = len(self.store.get("fixture-callback").history)
        with patch.object(core.time, "time", return_value=finished + 1):
            self.bus.record_agent_completion("fixture-callback", "completed", "local result")
        self.assertEqual(self.bus.get_receipt("fixture-callback"), original)
        self.assertEqual(len(self.store.get("fixture-callback").history), history_len)
        self.assertEqual(self.calls, [("vyralx.invalid", "fixture-callback")])

    async def test_router_and_nine_mock_specialists_keep_independent_receipts(self):
        peers = ("Stratex", "VyralX", "Inference", "Memora", "IntelX",
                 "Futuris", "Forge", "Sentinel", "Cortex")
        router = UniverseTaskRouter(task_records=self.store)
        for peer in peers:
            router.register_agent(peer, ["fixture-" + peer.lower()])
            self.bus.register_agent(peer, "https://" + peer.lower() + ".invalid",
                                    max_retries=0, action_path="/v1/task/execute")
        for unavailable in ("Futuris", "VyralX"):
            self.reply = {
                peer.lower() + ".invalid": (
                    (503, {"error": "isolated test outage"}) if peer == unavailable
                    else (200, {"result": "fixture receipt for " + peer})
                )
                for peer in peers
            }
            tasks = [router.submit_task("read local fixture", ["fixture-" + p.lower()])
                     for p in peers]
            decisions = [router.route_task(t.task_id) for t in tasks]
            self.assertEqual([d.assigned_agent for d in decisions], list(peers))
            with patch.object(core.httpx, "AsyncClient", side_effect=self.fake_async_client):
                receipts = await asyncio.gather(*(
                    self.bus.dispatch_async(d.assigned_agent, "read_fixture", {},
                                            task_id=d.task_id)
                    for d in decisions
                ))
            fresh_bus = core.UniverseDispatchBus(self.store)
            for task, peer, receipt in zip(tasks, peers, receipts):
                expected = "failed" if peer == unavailable else "completed"
                self.assertEqual((receipt.task_id, receipt.agent, receipt.status),
                                 (task.task_id, peer, expected))
                record = self.store.get(task.task_id)
                self.assertEqual([event[2] for event in record.history],
                                 ["submitted", "assigned", "dispatched", expected])
                restored = fresh_bus.get_receipt(task.task_id)
                self.assertEqual((restored["agent"], restored["status"]), (peer, expected))
        self.assertEqual(len(self.calls), 18)
        self.assertEqual(len(set(self.calls)), 18)
