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
