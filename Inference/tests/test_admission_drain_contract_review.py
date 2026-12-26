"""Network-free review of the unmounted ASGI drain primitive."""
import asyncio
import unittest
from app.middleware.drain_admission import DrainAdmissionGate



def _set(gate, closed):
    """Internal test helper: each request binds a freshly observed view."""
    before = gate.snapshot()
    transition = gate.compare_and_set_admission(
        expected_instance=before.process_instance,
        expected_generation=before.generation,
        closed=closed,
    )
    assert transition.reason in ("applied", "unchanged")
    return transition.snapshot


async def receive():
    return {"type": "http.disconnect"}


def sender(events):
    async def send(event):
        events.append(event)
    return send


class DrainContract(unittest.IsolatedAsyncioTestCase):
    async def test_stream_and_attached_work_are_counted_to_app_return(self):
        headers = asyncio.Event()
        finish_stream = asyncio.Event()
        attached = asyncio.Event()
        finish_attached = asyncio.Event()
        calls = []
        events = []
        async def app(scope, receive, send):
            calls.append(scope["type"])
            await send({"type": "http.response.start", "status": 200, "headers": []})
            headers.set()
            await finish_stream.wait()
            await send({"type": "http.response.body", "body": b"x"})
            attached.set()
            await finish_attached.wait()
        gate = DrainAdmissionGate(app)
        task = asyncio.create_task(gate({"type": "http"}, receive, sender(events)))
        try:
            await asyncio.wait_for(headers.wait(), 1)
            closed = _set(gate, True)
            self.assertEqual(closed.active_http, 1)
            self.assertFalse(closed.asgi_quiescent)
            rejected = []
            await gate({"type": "http"}, receive, sender(rejected))
            self.assertEqual(rejected[0]["status"], 503)
            self.assertIn((b"retry-after", b"5"), rejected[0]["headers"])
            self.assertEqual(calls, ["http"])
            finish_stream.set()
            await asyncio.wait_for(attached.wait(), 1)
            self.assertEqual(gate.snapshot().active_http, 1)
            finish_attached.set()
            await asyncio.wait_for(task, 1)
            final = gate.snapshot()
            self.assertTrue(final.asgi_quiescent)
            self.assertFalse(final.restart_authorized)
            self.assertEqual(final.background_coverage, "untracked")
        finally:
            finish_stream.set()
            finish_attached.set()
            await task

    async def test_cancellation_and_exception_never_leak_active_count(self):
        entered = asyncio.Event()
        async def app(scope, receive, send):
            if scope.get("fail"):
                raise RuntimeError("synthetic")
            entered.set()
            await asyncio.Event().wait()
        gate = DrainAdmissionGate(app)
        with self.assertRaises(RuntimeError):
            await gate({"type": "http", "fail": True}, receive, sender([]))
        self.assertEqual(gate.snapshot().active_http, 0)
        task = asyncio.create_task(gate({"type": "http"}, receive, sender([])))
        await asyncio.wait_for(entered.wait(), 1)
        self.assertEqual(_set(gate, True).active_http, 1)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertTrue(gate.snapshot().asgi_quiescent)

    async def test_websocket_existing_scope_counted_new_scope_denied(self):
        started = asyncio.Event()
        finish = asyncio.Event()
        async def app(scope, receive, send):
            started.set()
            await finish.wait()
        gate = DrainAdmissionGate(app)
        task = asyncio.create_task(gate({"type": "websocket"}, receive, sender([])))
        try:
            await asyncio.wait_for(started.wait(), 1)
            self.assertEqual(_set(gate, True).active_websocket, 1)
            rejected = []
            await gate({"type": "websocket"}, receive, sender(rejected))
            self.assertEqual(rejected, [{"type": "websocket.close", "code": 1013}])
            self.assertFalse(gate.snapshot().asgi_quiescent)
        finally:
            finish.set()
            await task
        self.assertTrue(gate.snapshot().asgi_quiescent)

    async def test_reopen_invalidates_generation_and_closed_is_idempotent(self):
        calls = []
        async def app(scope, receive, send):
            calls.append(scope["type"])
        gate = DrainAdmissionGate(app)
        self.assertFalse(gate.snapshot().asgi_quiescent)
        closed = _set(gate, True)
        self.assertEqual(closed.generation, _set(gate, True).generation)
        self.assertTrue(closed.asgi_quiescent)
        reopened = _set(gate, False)
        self.assertGreater(reopened.generation, closed.generation)
        self.assertFalse(reopened.asgi_quiescent)
        await gate({"type": "http"}, receive, sender([]))
        self.assertEqual(calls, ["http"])

    async def test_detached_work_still_explicitly_unknown(self):
        finished = asyncio.Event()
        tasks = []
        async def detached():
            await finished.wait()
        async def app(scope, receive, send):
            tasks.append(asyncio.create_task(detached()))
        gate = DrainAdmissionGate(app)
        await gate({"type": "http"}, receive, sender([]))
        try:
            snapshot = _set(gate, True)
            self.assertTrue(snapshot.asgi_quiescent)
            self.assertFalse(tasks[0].done())
            self.assertFalse(snapshot.restart_authorized)
            self.assertEqual(snapshot.background_coverage, "untracked")
        finally:
            finished.set()
            await tasks[0]

    async def test_lifespan_pass_through_never_counted(self):
        calls = []
        async def app(scope, receive, send):
            calls.append(scope["type"])
        gate = DrainAdmissionGate(app)
        _set(gate, True)
        await gate({"type": "lifespan"}, receive, sender([]))
        self.assertEqual(calls, ["lifespan"])
        self.assertTrue(gate.snapshot().asgi_quiescent)
