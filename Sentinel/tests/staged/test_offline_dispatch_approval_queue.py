"""Exercise Sentinel's owner approval queue with a temporary store and no sends."""
from pathlib import Path
from types import SimpleNamespace
import json
import os
import socket
import tempfile
import unittest
from unittest.mock import patch

import sentinel.gatekeeper.approval_dispatcher as queue


class OfflineDispatcherApprovalQueue(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name) / "owned-approval-queue.json"
        self.now = 1_800_000_000.0
        for override in (
            patch.object(queue, "time", SimpleNamespace(time=lambda: self.now)),
            patch.object(queue.ApprovalDispatcher, "_instance", None),
            patch.dict(os.environ, {"SENTINEL_PENDING_APPROVALS_PATH": str(self.path)}, clear=True),
            patch.object(socket.socket, "connect", side_effect=AssertionError("external network denied")),
        ):
            override.start()
            self.addCleanup(override.stop)
        self.dispatch = self.reopen()

    def reopen(self):
        queue.ApprovalDispatcher._instance = None
        return queue.ApprovalDispatcher()

    @staticmethod
    def submit(dispatcher, ttl=10.0):
        return dispatcher.submit_approval(
            "Fixture", "Review owned rehearsal action", {"fixture": "alpha"},
            risk_level="GUARDED", timeout_sec=ttl,
        )

    async def test_interrupted_notification_still_restores_same_pending_identity_without_resend(self):
        observed = []

        def interrupted(pending):
            observed.append(pending.token)
            raise InterruptedError("owned notification fixture stopped")

        with patch.object(self.dispatch, "_dispatch_notifications", side_effect=interrupted) as sink:
            with self.assertRaises(InterruptedError):
                self.submit(self.dispatch)
            sink.assert_called_once()
        restored = self.reopen()
        with patch.object(restored, "_dispatch_notifications", side_effect=AssertionError("no resend")):
            pending = restored.get_approval(observed[0])
            self.assertIsNotNone(pending)
            self.assertEqual(pending.details, {"fixture": "alpha"})
            self.assertEqual(pending.status, queue.ApprovalStatus.PENDING)
            valid = restored.decide(pending.token, approve=True, reason="fixture decision")
            self.assertEqual(valid.request_id, pending.request_id)
            self.assertTrue(await restored.wait_for_decision(pending.token))
        later = self.reopen()
        self.assertTrue(await later.wait_for_decision(pending.token))
        self.now += 1
        repeated = later.decide(pending.token, approve=True, reason="must not overwrite")
        self.assertEqual(repeated.decided_at, valid.decided_at)
        self.assertEqual(repeated.decision_reason, "fixture decision")
        self.now += 9
        self.assertFalse(await later.wait_for_decision(pending.token))

    async def test_short_wait_leaves_pending_and_expired_or_denied_never_reopens(self):
        with patch.object(self.dispatch, "_dispatch_notifications"):
            denied = self.submit(self.dispatch, 30.0)
            pending = self.submit(self.dispatch)
        self.assertFalse(await self.dispatch.wait_for_decision(pending.token, timeout_sec=0.001))
        self.assertEqual(pending.status, queue.ApprovalStatus.PENDING)
        first_denial = self.dispatch.decide(denied.token, approve=False, reason="fixture denial")
        self.now += 10
        restored = self.reopen()
        self.assertEqual(restored.decide(pending.token, approve=True).status, queue.ApprovalStatus.EXPIRED)
        replay = restored.decide(denied.token, approve=True, reason="must not overwrite")
        self.assertEqual(replay.status, queue.ApprovalStatus.DENIED)
        self.assertEqual(replay.decided_at, first_denial.decided_at)
        self.assertFalse(await restored.wait_for_decision(pending.token))
        self.assertFalse(await restored.wait_for_decision(denied.token))

    async def test_explicit_revocation_within_window_stops_later_waits(self):
        with patch.object(self.dispatch, "_dispatch_notifications"):
            pending = self.submit(self.dispatch)
        self.dispatch.decide(pending.token, approve=True, reason="fixture accepted")
        self.now += 1
        revocation = self.reopen().decide(pending.token, approve=False, reason="fixture revoked")
        self.assertEqual(revocation.status, queue.ApprovalStatus.DENIED)
        self.assertFalse(await self.reopen().wait_for_decision(pending.token))

    async def test_nonfinite_deadline_rejected_on_submit_and_restore(self):
        with patch.object(self.dispatch, "_dispatch_notifications") as sink:
            for invalid in (float("nan"), float("inf"), 0.0, -1.0):
                with self.assertRaises(ValueError):
                    self.submit(self.dispatch, invalid)
            sink.assert_not_called()
            item = self.submit(self.dispatch)
        document = json.loads(self.path.read_text())
        document["pending"][0]["expires_at"] = "NaN"
        self.path.write_text(json.dumps(document))
        self.assertIsNone(self.reopen().get_approval(item.token))
