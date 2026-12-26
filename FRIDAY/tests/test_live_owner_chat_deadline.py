"""Regression tests for chat deadline, cancellation and revision truthfulness."""
import asyncio
import time
from types import SimpleNamespace
from unittest.mock import patch

import unittest
from friday.api.chat_budget import ChatDeadline, ChatDisconnected, run_bounded
from friday.autonomous.owner_capabilities import match_revision_request, revision_reply


class TestChatBudget(unittest.IsolatedAsyncioTestCase):
    async def test_completion_returns_read_only_result(self):
        async def read():
            await asyncio.sleep(.005)
            return {"reply": "verified"}
        assert await run_bounded(read(), timeout=.2) == {"reply": "verified"}


    async def test_hanging_write_is_not_replayed_even_if_cancellation_delayed(self):
        called = []
        release = asyncio.Event()
        async def write():
            called.append("dispatch")
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                await release.wait()
                called.append("late receipt")
        start = time.monotonic()
        with self.assertRaises(ChatDeadline):
            await run_bounded(write(), timeout=.025)
        assert time.monotonic() - start < .2
        assert called == ["dispatch"]
        # Another read can complete without waiting for the abandoned operation.
        assert await run_bounded(asyncio.sleep(.001, result="hello"), timeout=.2) == "hello"
        release.set()
        await asyncio.sleep(.01)
        assert called == ["dispatch", "late receipt"]


    async def test_disconnect_cancels_once(self):
        started = asyncio.Event()
        cancelled = asyncio.Event()
        async def operation():
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancelled.set()
                raise
        async def disconnected():
            await started.wait()
            return True
        with self.assertRaises(ChatDisconnected):
            await run_bounded(operation(), timeout=1, disconnected=disconnected)
        await asyncio.wait_for(cancelled.wait(), timeout=.2)


    async def test_external_cancel_requests_child_cancellation(self):
        started, cancelled = asyncio.Event(), asyncio.Event()
        async def operation():
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                cancelled.set()
        request = asyncio.create_task(run_bounded(operation(), timeout=10))
        await started.wait()
        request.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await request
        await asyncio.wait_for(cancelled.wait(), timeout=.2)


    async def test_revision_read_only_and_checkout_not_deployment(self):
        assert match_revision_request("FRIDAY, tell me the exact running Git commit and branch. Read-only, do not change anything.")
        assert not match_revision_request("Git commit and push my changes")
        assert not match_revision_request("Switch to git branch main")
        sha = "a" * 40
        with patch("friday.autonomous.owner_capabilities.subprocess.run", side_effect=[
            SimpleNamespace(stdout=sha + "\n"), SimpleNamespace(stdout="main\n"),
        ]) as git:
            result = await revision_reply()
        assert sha in result["reply"] and "Local branch: main" in result["reply"]
        assert "Running process/deployed revision: unavailable" in result["reply"]
        assert result["metadata"]["deployed_revision_verified"] is False
        assert git.call_count == 2
        assert all(call.kwargs["timeout"] == 4 for call in git.call_args_list)


    async def test_revision_missing_checkout(self):
        with patch("friday.autonomous.owner_capabilities.subprocess.run", side_effect=OSError):
            result = await revision_reply()
        assert "could not be verified" in result["reply"]
        assert not result["metadata"]["deployed_revision_verified"]

class TestChatHttp(unittest.TestCase):
    def test_hanging_chat_and_next_message(self):
        from fastapi.testclient import TestClient
        from friday.api import server
        calls = []
        async def execute(req, **kwargs):
            calls.append(req.command)
            if req.command == "hang":
                await asyncio.Event().wait()
            return {"reply": "hello"}
        with patch.object(server, "execute_command", side_effect=execute), patch.object(server, "_chat_timeout_seconds", return_value=.025):
            client = TestClient(server.app)
            response = client.post("/api/chat", json={"message": "hang"})
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.json()["metadata"]["outcome_unknown"])
            self.assertFalse(response.json()["metadata"]["automatic_retry"])
            response = client.post("/api/chat", json={"message": "hello"})
            self.assertEqual(response.json()["reply"], "hello")
        self.assertEqual(calls, ["hang", "hello"])
