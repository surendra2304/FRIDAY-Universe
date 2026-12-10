"""Exercise FRIDAY dispatch and receipt routes through a freshly reopened SQL ledger."""

from pathlib import Path
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
import httpx
from sqlalchemy import create_engine

_ROOT = Path(__file__).resolve().parents[1]
for _source in (_ROOT / "apps/core/src", _ROOT / "src"):
    if str(_source) not in sys.path:
        sys.path.insert(0, str(_source))

from friday.core.oracle import task_records_table
from friday_core.task_records import OracleTaskRecordStore
from friday_core import universe_dispatch_bus as dispatch


class DispatchReceiptDiskReopen(unittest.IsolatedAsyncioTestCase):
    async def test_completed_receipt_survives_fresh_store_and_pending_handoff_is_not_resent(self):
        with tempfile.TemporaryDirectory() as root, patch.object(
            socket.socket, "connect", side_effect=AssertionError("external sockets denied")
        ):
            url = f"sqlite:///{Path(root) / 'owned-dispatch-ledger.sqlite'}"
            original_engine = create_engine(url)
            original_client = httpx.AsyncClient
            requests = []

            def agent_response(request):
                self.assertEqual(request.url.host, "fixture-agent.invalid")
                requests.append(request.url.path)
                if request.url.path == "/queued":
                    return httpx.Response(202, json={"task_id": "fixture-peer-queued"})
                return httpx.Response(200, json={"status": "completed", "result": "owned report fixture"})

            def specialist_client(**kwargs):
                return original_client(transport=httpx.MockTransport(agent_response), **kwargs)

            try:
                task_records_table.create(original_engine)
                first = dispatch.UniverseDispatchBus(task_records=OracleTaskRecordStore(original_engine))
                first.register_agent("Fixture", "https://fixture-agent.invalid", action_path="/{action}", max_retries=0)
                with patch.object(dispatch.httpx, "AsyncClient", specialist_client):
                    complete = await first.dispatch_async("Fixture", "report", {}, task_id="owned-completed")
                    pending = await first.dispatch_async("Fixture", "queued", {}, task_id="owned-pending")
                self.assertEqual(complete.status, "completed")
                self.assertEqual(pending.status, "accepted")
                expected = first.get_receipt("owned-completed")
                self.assertEqual(expected["result"], "owned report fixture")
            finally:
                original_engine.dispose()

            reopened_engine = create_engine(url)
            try:
                reopened_store = OracleTaskRecordStore(reopened_engine)
                reopened = dispatch.UniverseDispatchBus(task_records=reopened_store)
                reopened.register_agent("Fixture", "https://fixture-agent.invalid", action_path="/{action}", max_retries=0)
                app = FastAPI()
                app.include_router(dispatch.router)
                with patch.object(dispatch, "engine", reopened), patch.object(
                    dispatch, "_sync_client", side_effect=AssertionError("no resend expected")
                ):
                    async with original_client(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as api:
                        retrieved = await api.get("/dispatch/receipts/owned-completed")
                        self.assertEqual(retrieved.status_code, 200)
                        self.assertEqual(retrieved.json(), expected)
                        self.assertEqual((await api.get("/dispatch/receipts/owned-pending")).status_code, 404)
                        self.assertEqual(reopened_store.get("owned-pending").status, "dispatched")
                    with patch.object(dispatch.httpx, "AsyncClient", specialist_client):
                        for task_id in ("owned-completed", "owned-pending"):
                            with self.assertRaises(HTTPException) as rejection:
                                await reopened.dispatch_async("Fixture", "report", {}, task_id=task_id)
                            self.assertEqual(rejection.exception.status_code, 409)
                            if task_id == "owned-pending":
                                self.assertIn("outcome is unknown", rejection.exception.detail)
                self.assertEqual(requests, ["/report", "/queued"])
                self.assertEqual([event[2] for event in reopened_store.get("owned-completed").history],
                                 ["submitted", "dispatched", "completed"])
            finally:
                reopened_engine.dispose()

    async def test_late_callback_preserves_authentication_and_first_terminal_receipt(self):
        with tempfile.TemporaryDirectory() as root, patch.object(
            socket.socket, "connect", side_effect=AssertionError("external sockets denied")
        ):
            url = f"sqlite:///{Path(root) / 'owned-callback-ledger.sqlite'}"
            original_client = httpx.AsyncClient
            first_engine = create_engine(url)
            requests = []

            def accept(request):
                requests.append(request.url.path)
                return httpx.Response(202, json={"task_id": "owned-peer-ref"})

            def peer_client(**kwargs):
                return original_client(transport=httpx.MockTransport(accept), **kwargs)

            def open_bus(database):
                bus = dispatch.UniverseDispatchBus(task_records=OracleTaskRecordStore(database))
                bus.register_agent("Fixture", "https://fixture-agent.invalid",
                                   action_path="/{action}", max_retries=0, api_key="fixture-owner-credential")
                return bus

            try:
                task_records_table.create(first_engine)
                first = open_bus(first_engine)
                first._task_records.create("only-assigned", owner_agent="Fixture")
                first._task_records.record_assignment("only-assigned", "Fixture")
                first._task_records.create("old-dispatch-without-binding", owner_agent="Fixture")
                first._task_records.record_dispatch("old-dispatch-without-binding")
                with patch.object(dispatch.httpx, "AsyncClient", peer_client):
                    for task_id in ("late-success", "late-failure"):
                        accepted = await first.dispatch_async("Fixture", "queued", {}, task_id=task_id)
                        self.assertEqual(accepted.status, "accepted")
            finally:
                first_engine.dispose()

            app = FastAPI()
            app.include_router(dispatch.router)
            path = "/dispatch/completions"
            good = {"X-Agent-Name": "Fixture", "X-API-Key": "fixture-owner-credential"}
            via_http = dict(task_id="late-success", status="completed", result="original fixture result")

            second_engine = create_engine(url)
            try:
                second = open_bus(second_engine)
                with patch.object(dispatch, "engine", second):
                    async with original_client(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as api:
                        denied = (
                            ({**good, "X-Agent-Name": "OtherFixture"}, 403),
                            ({"X-Agent-Name": "Fixture"}, 401),
                        )
                        for headers, expected in denied:
                            self.assertEqual((await api.post(path, json=via_http, headers=headers)).status_code, expected)
                            self.assertEqual(second._task_records.get("late-success").status, "dispatched")
                        for task_id in ("only-assigned", "old-dispatch-without-binding", "unknown-fixture"):
                            response = await api.post(path, json={**via_http, "task_id": task_id}, headers=good)
                            self.assertEqual(response.status_code, 404)
                        received = await api.post(path, json=via_http, headers=good)
                        self.assertEqual(received.status_code, 200)
                        self.assertEqual(received.json()["result"], "original fixture result")
                        failed = await api.post(path, json={"task_id": "late-failure", "status": "failed",
                                                           "error": "owned fixture stopped"}, headers=good)
                        self.assertEqual(failed.status_code, 200)
                        self.assertEqual(failed.json()["status"], "failed")
                success_receipt = second.get_receipt("late-success")
                failure_receipt = second.get_receipt("late-failure")
            finally:
                second_engine.dispose()

            third_engine = create_engine(url)
            try:
                third = open_bus(third_engine)
                with patch.object(dispatch, "engine", third):
                    async with original_client(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as api:
                        repeated = await api.post(path, json={**via_http, "status": "failed",
                                                              "error": "late contradictory fixture"}, headers=good)
                        self.assertEqual(repeated.status_code, 200)
                        self.assertEqual(repeated.json()["status"], "completed")
                self.assertEqual(third.get_receipt("late-success"), success_receipt)
                self.assertEqual(third.get_receipt("late-failure"), failure_receipt)
                for task_id, terminal in (("late-success", "completed"), ("late-failure", "failed")):
                    history = third._task_records.get(task_id).history
                    self.assertEqual([event[2] for event in history], ["submitted", "dispatched", terminal])
                self.assertEqual(requests, ["/queued", "/queued"])
            finally:
                third_engine.dispose()

    async def test_callback_on_second_bus_wins_over_first_bus_acceptance(self):
        # The two buses share the test store, not each other's receipt caches.
        from friday_core.task_records import TaskRecordStore
        store = TaskRecordStore()
        sender = dispatch.UniverseDispatchBus(task_records=store)
        callback = dispatch.UniverseDispatchBus(task_records=store)
        for bus in (sender, callback):
            bus.register_agent("Fixture", "https://fixture-agent.invalid", api_key="fixture-key")
        invoked = []

        async def complete_before_acceptance(envelope, config):
            invoked.append(envelope.task_id)
            callback.record_agent_completion(
                envelope.task_id, "completed", "early fixture result", credentials=("Fixture", "fixture-key"),
            )
            return dispatch.TaskReceipt(task_id=envelope.task_id, agent="Fixture", status="accepted")

        with patch.object(sender, "_dispatch_http", complete_before_acceptance):
            returned = await sender.dispatch_async("Fixture", "run", {}, task_id="owned-early-result")
        self.assertEqual(returned.status, "completed")
        self.assertEqual(returned.result, "early fixture result")
        self.assertEqual(invoked, ["owned-early-result"])
        self.assertEqual([step[2] for step in store.get("owned-early-result").history],
                         ["submitted", "dispatched", "completed"])
