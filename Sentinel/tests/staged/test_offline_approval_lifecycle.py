"""Real local SQLAlchemy approval persistence and a benign counted no-op."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from sentinel.core.auth.approvals import ApprovalManager
from sentinel.core.gateway.models import ActionKind, ActionRequest, Actor, ApprovalStatus
from sentinel.storage.persistence.durable_store import SentinelPersistence


class DurableFixtureApprovals(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.url = f"sqlite:///{(Path(temp.name) / 'owned-approval-fixture.db').as_posix()}"
        self.effects = []
        blocker = patch.object(socket.socket, "connect", side_effect=AssertionError("network is disabled"))
        blocker.start()
        self.addCleanup(blocker.stop)

    def fixture(self, key="owned-action"):
        return ActionRequest(
            id=key, task_id="owned-review-task", actor=Actor(id="owned-fixture", tenant_id="own-fixture"),
            kind=ActionKind.EXECUTE, action_type="record_owned_fixture_note",
            parameters={"label": "owned local assessment"}, targets=(), requires_approval=True,
        )

    def effect(self, manager, action):
        approval = manager.consume(action)
        self.effects.append((approval.id, action.parameters["label"]))

    def test_approved_fixture_survives_close_and_is_consumed_once(self):
        action = self.fixture()
        with SentinelPersistence(self.url) as store:
            mgr = ApprovalManager(store)
            approval = mgr.request(action)
            self.assertEqual(approval.status, ApprovalStatus.PENDING)
            with self.assertRaises(PermissionError):
                self.effect(mgr, action)
            self.assertEqual(self.effects, [])
            self.assertEqual(mgr.decide(approval.id, approve=True).status, ApprovalStatus.APPROVED)
        with SentinelPersistence(self.url, create_schema=False) as store:
            mgr = ApprovalManager(store)
            self.assertEqual(store.get_approval(approval.id).status, ApprovalStatus.APPROVED)
            self.effect(mgr, action)
        with SentinelPersistence(self.url, create_schema=False) as store:
            self.assertEqual(store.get_approval(approval.id).status, ApprovalStatus.CONSUMED)
            with self.assertRaises(PermissionError):
                self.effect(ApprovalManager(store), action)
            self.assertEqual(store.count_approvals(), 1)
        self.assertEqual(self.effects, [(approval.id, "owned local assessment")])

    def test_changed_fixture_argument_stays_non_actionable(self):
        action = self.fixture("owned-alternate")
        with SentinelPersistence(self.url) as store:
            mgr = ApprovalManager(store)
            approval = mgr.request(action)
            mgr.decide(approval.id, approve=True)
        with SentinelPersistence(self.url, create_schema=False) as store:
            mgr = ApprovalManager(store)
            changed = replace(action, parameters={"label": "a different owned assessment"})
            with self.assertRaises(PermissionError):
                self.effect(mgr, changed)
            self.assertEqual(self.effects, [])
            self.assertEqual(store.get_approval(approval.id).status, ApprovalStatus.APPROVED)
            self.effect(mgr, action)
            self.assertEqual(len(self.effects), 1)

    def test_expired_rejected_and_unrecognized_stay_non_actionable(self):
        expired = self.fixture("owned-expiring")
        rejected = self.fixture("owned-denied")
        unknown = self.fixture("owned-unknown")
        with SentinelPersistence(self.url) as store:
            mgr = ApprovalManager(store)
            with patch("sentinel.core.auth.approvals.time.time", return_value=100):
                early = mgr.request(expired, ttl=1)
                mgr.decide(early.id, approve=True)
                no = mgr.request(rejected)
                mgr.decide(no.id, approve=False)
        with SentinelPersistence(self.url, create_schema=False) as store, patch(
            "sentinel.core.auth.approvals.time.time", return_value=102
        ):
            mgr = ApprovalManager(store)
            for item in (expired, rejected, unknown):
                with self.subTest(task=item.id), self.assertRaises(PermissionError):
                    self.effect(mgr, item)
        self.assertEqual(self.effects, [])

    def test_remount_preserves_original_approval_identity_and_operator_decision(self):
        action = self.fixture("owned-remount")
        with SentinelPersistence(self.url) as store:
            manager = ApprovalManager(store)
            original = manager.request(action, ttl=60)
            manager.decide(original.id, approve=True)
        with SentinelPersistence(self.url, create_schema=False) as store:
            manager = ApprovalManager(store)
            resumed = manager.request(action, ttl=120)
            self.assertEqual((resumed.id, resumed.nonce, resumed.expires_at),
                             (original.id, original.nonce, original.expires_at))
            self.assertEqual(resumed.status, ApprovalStatus.APPROVED)
            self.effect(manager, action)
            self.assertEqual(manager.decide(original.id, approve=True).status, ApprovalStatus.CONSUMED)
            self.assertEqual(manager.request(action).status, ApprovalStatus.CONSUMED)
            self.assertEqual(store.count_approvals(), 1)
        self.assertEqual(self.effects, [(original.id, "owned local assessment")])

    def test_separate_store_compare_update_preserves_an_operator_revocation(self):
        action = self.fixture("owned-revocation")
        with SentinelPersistence(self.url) as first, SentinelPersistence(self.url, create_schema=False) as second:
            primary, reviewer = ApprovalManager(first), ApprovalManager(second)
            approved = primary.decide(primary.request(action).id, approve=True)
            self.assertEqual(reviewer.decide(approved.id, approve=False).status, ApprovalStatus.REJECTED)
            # Check the defensive conditional write directly, without executing an action.
            self.assertFalse(first.transition_approval(
                approved, ApprovalStatus.CONSUMED, now=approved.expires_at - 1
            ))
            self.assertEqual(first.get_approval(approved.id).status, ApprovalStatus.REJECTED)
            self.assertEqual(primary.decide(approved.id, approve=True).status, ApprovalStatus.REJECTED)
            self.assertEqual(self.effects, [])

    def test_two_worker_processes_can_consume_one_approval_only_once(self):
        import json
        import os
        import subprocess
        import sys
        from time import monotonic, sleep

        local = Path(self.url.removeprefix("sqlite:///")).parent
        action = self.fixture("owned-concurrent-noop")
        with SentinelPersistence(self.url) as store:
            manager = ApprovalManager(store)
            issued = manager.request(action, ttl=60)
            manager.decide(issued.id, approve=True)

        # Both worker processes independently read the same approved record.
        # Hold them at the real transition boundary, then release both writes.
        worker = """
import json, sys
from pathlib import Path
from time import monotonic, sleep
from sentinel.core.auth.approvals import ApprovalManager
from sentinel.core.gateway.models import ActionKind, ActionRequest, Actor
from sentinel.storage.persistence.durable_store import SentinelPersistence

db, folder, worker_id = sys.argv[1:]
folder = Path(folder)
action = ActionRequest(id="owned-concurrent-noop", task_id="owned-review-task",
    actor=Actor(id="owned-fixture", tenant_id="own-fixture"), kind=ActionKind.EXECUTE,
    action_type="record_owned_fixture_note", parameters={"label": "owned local assessment"},
    targets=(), requires_approval=True)
with SentinelPersistence(db, create_schema=False) as store:
    transition = store.transition_approval
    def synchronized(*args, **kwargs):
        (folder / f"ready-{worker_id}").touch()
        until = monotonic() + 8
        while not (folder / "go").exists():
            if monotonic() >= until:
                raise TimeoutError("Fixture barrier never released")
            sleep(0.01)
        return transition(*args, **kwargs)
    store.transition_approval = synchronized
    try:
        result = ApprovalManager(store).consume(action)
    except PermissionError:
        print(json.dumps({"worker": worker_id, "result": "denied"}))
    else:
        (folder / f"note-{worker_id}").write_text(action.parameters["label"])
        print(json.dumps({"worker": worker_id, "result": "applied", "approval_id": result.id}))
"""
        env = {"PATH": os.environ.get("PATH", ""), "HOME": str(local),
               "PYTHONPATH": os.pathsep.join(path for path in sys.path if path),
               "APP_ENV": "testing"}
        children = [subprocess.Popen(
            [sys.executable, "-c", worker, self.url, str(local), str(index)],
            cwd=local, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
        ) for index in range(2)]
        try:
            until = monotonic() + 8
            while not all((local / f"ready-{index}").is_file() for index in range(2)):
                if monotonic() >= until or any(child.poll() is not None for child in children):
                    self.fail("Both isolated workers must reach the approval transition")
                sleep(0.01)
            (local / "go").touch()
            receipts = []
            for child in children:
                stdout, stderr = child.communicate(timeout=8)
                self.assertEqual(child.returncode, 0, stderr)
                receipts.append(json.loads(stdout.strip().splitlines()[-1]))
        finally:
            for child in children:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=3)

        self.assertCountEqual([r["result"] for r in receipts], ["applied", "denied"])
        self.assertEqual([r["approval_id"] for r in receipts if r["result"] == "applied"], [issued.id])
        self.assertEqual([p.read_text() for p in local.glob("note-*")], ["owned local assessment"])
        with SentinelPersistence(self.url, create_schema=False) as reopened:
            self.assertEqual(reopened.get_approval(issued.id).status, ApprovalStatus.CONSUMED)
            self.assertEqual(reopened.count_approvals(), 1)
