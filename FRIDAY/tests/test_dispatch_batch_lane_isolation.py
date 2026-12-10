"""Local FRIDAY batch route must not strand independent specialist work."""

import json
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import unittest
from unittest.mock import patch

from fastapi import FastAPI
import httpx

from friday_core import universe_dispatch_bus as dispatch
from friday_core.task_records import TaskRecordStore


@contextmanager
def _owned_peers():
    requests = []

    class Peer(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, body.get("synthetic")))
            outcome = json.dumps({"status": "completed", "result": f"fixture:{self.path}"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(outcome)))
            self.end_headers()
            self.wfile.write(outcome)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Peer) as server:
        listener = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        listener.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", requests
        finally:
            server.shutdown()
            listener.join(timeout=2)


class BatchLaneIsolation(unittest.IsolatedAsyncioTestCase):
    async def test_open_circuit_skips_only_the_blocked_specialist(self):
        lanes = ("inference", "memora", "stratex", "futuris", "intelx",
                 "forge", "sentinel", "cortex", "vyralx")
        app = FastAPI()
        app.include_router(dispatch.router)

        with _owned_peers() as (url, requests):
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://local-friday"
            ) as api:
                for blocked in (lanes[0], lanes[4]):
                    with self.subTest(blocked=blocked):
                        requests.clear()
                        store = TaskRecordStore()
                        bus = dispatch.UniverseDispatchBus(task_records=store)
                        tasks = []
                        for lane in lanes:
                            config = bus.register_agent(
                                lane, url, action_path=f"/fixture/{lane}",
                                timeout_sec=2.0, max_retries=0,
                            )
                            config.circuit_open = lane == blocked
                            tasks.append({
                                "agent": lane, "action": "fixture_summary",
                                "task_id": f"owned-{lane}", "payload": {"synthetic": True},
                            })
                        with patch.object(dispatch, "engine", bus):
                            single = await api.post(
                                "/dispatch/send",
                                params={"agent": blocked, "action": "fixture_summary"},
                                json={"synthetic": True},
                            )
                            self.assertEqual(single.status_code, 503)
                            batch = await api.post("/dispatch/batch", json=tasks)
                            self.assertEqual(batch.status_code, 200, batch.text)
                            outcomes = batch.json()["receipts"]
                            self.assertEqual([r["agent"] for r in outcomes], list(lanes))
                            for outcome in outcomes:
                                lane, task_id = outcome["agent"], outcome["task_id"]
                                persisted = await api.get(f"/dispatch/receipts/{task_id}")
                                if lane == blocked:
                                    self.assertEqual(outcome["status"], "not_dispatched")
                                    self.assertIn("Circuit open", outcome["error"])
                                    self.assertEqual(persisted.status_code, 404)
                                else:
                                    self.assertEqual(outcome["status"], "completed")
                                    self.assertEqual(outcome["result"], f"fixture:/fixture/{lane}")
                                    self.assertEqual(persisted.status_code, 200)
                                    self.assertEqual(store.get(task_id).status, "completed")
                        self.assertCountEqual(requests, [
                            (f"/fixture/{lane}", True) for lane in lanes if lane != blocked
                        ])
