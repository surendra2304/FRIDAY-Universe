"""FRIDAY's real local dispatch and callback routes with a synthetic peer."""
import json
import socket
import unittest
from unittest.mock import patch

from fastapi import FastAPI
import httpx

from friday_core import universe_dispatch_bus as core
from friday_core.task_records import TaskRecordStore


class EarlyTerminalCallback(unittest.IsolatedAsyncioTestCase):
    async def test_pending_replay_surfaces_unknown_without_contacting_peer(self):
        store = TaskRecordStore()
        store.create("fixture-pending", owner_agent="Fixture")
        store.record_dispatch("fixture-pending")
        bus = core.UniverseDispatchBus(task_records=store)
        bus.register_agent("Fixture", "http://owned-fixture.invalid")
        with patch.object(bus, "_dispatch_http", side_effect=AssertionError("no resend")) as transport:
            with self.assertRaises(core.HTTPException) as rejected:
                await bus.dispatch_async("Fixture", "noop", {}, task_id="fixture-pending")
            self.assertEqual(rejected.exception.status_code, 409)
            self.assertIn("outcome is unknown", rejected.exception.detail)
            transport.assert_not_called()
            self.assertEqual(store.get("fixture-pending").status, "dispatched")

    async def test_terminal_callback_before_acceptance_stays_visible(self):
        for terminal in ("completed", "failed"):
            with self.subTest(terminal=terminal):
                await self._run_scenario(terminal)

    async def _run_scenario(self, terminal):
        store = TaskRecordStore()
        bus = core.UniverseDispatchBus(task_records=store)
        bus.register_agent("Fixture", "http://owned-fixture.invalid", api_key="fixture-key",
                           action_path="/owned/noop", max_retries=0)
        app = FastAPI()
        app.include_router(core.router)
        client_class = httpx.AsyncClient
        posted = []

        async def simulate_peer(request):
            self.assertEqual(request.url.host, "owned-fixture.invalid")
            self.assertEqual(json.loads(request.content), {"kind": "synthetic-no-op"})
            posted.append(request)
            headers = {"X-Agent-Name": "Fixture", "X-API-Key": "fixture-key"}
            final = await client.post("/dispatch/completions", json={
                "task_id": "fixture-job", "status": terminal,
                "result": "fixture completed", "error": "fixture declined",
            }, headers=headers)
            self.assertEqual(final.status_code, 200)
            self.assertEqual(final.json()["status"], terminal)
            return httpx.Response(202, json={"task_id": "fixture-job"})

        async with client_class(transport=httpx.ASGITransport(app=app),
                                base_url="http://local-friday.invalid", trust_env=False) as client:
            with patch.object(core, "engine", bus), patch.object(
                core.httpx, "AsyncClient",
                side_effect=lambda **kwargs: client_class(transport=httpx.MockTransport(simulate_peer),
                                                           trust_env=False),
            ), patch.object(socket.socket, "connect", side_effect=AssertionError("offline fixture")):
                sent = await client.post("/dispatch/send", params={
                    "task_id": "fixture-job", "agent": "Fixture", "action": "noop",
                }, json={"kind": "synthetic-no-op"})
                self.assertEqual(sent.status_code, 200)
                self.assertEqual(sent.json()["status"], terminal)
                fresh = await client.get("/dispatch/receipts/fixture-job")
                self.assertEqual(fresh.json()["status"], terminal)
                duplicate = await client.post("/dispatch/completions", json={
                    "task_id": "fixture-job", "status": "completed", "result": "must not replace",
                }, headers={"X-Agent-Name": "Fixture", "X-API-Key": "fixture-key"})
                self.assertEqual(duplicate.json()["status"], terminal)
                self.assertEqual(duplicate.json()["result"], fresh.json()["result"])
                # The request ID is an identity, not authorization to re-run a task.
                # Use a new bus to confirm the existing task ledger is consulted.
                restored = core.UniverseDispatchBus(task_records=store)
                restored.register_agent("Fixture", "http://owned-fixture.invalid",
                                        action_path="/owned/noop", max_retries=0)
                with patch.object(core, "engine", restored):
                    replay = await client.post("/dispatch/send", params={
                        "task_id": "fixture-job", "agent": "Fixture", "action": "noop",
                    }, json={"kind": "synthetic-no-op"})
                    self.assertEqual(replay.status_code, 409)
                    recovered = await client.get("/dispatch/receipts/fixture-job")
                    self.assertEqual(recovered.json()["status"], terminal)

        self.assertEqual(len(posted), 1)
        record = store.get("fixture-job")
        self.assertEqual([entry[2] for entry in record.history], ["submitted", "dispatched", terminal])
