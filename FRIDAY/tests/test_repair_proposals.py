import subprocess
import tempfile
from pathlib import Path

import pytest

from friday.autonomous.repair_proposals import (
    RepairProposalStore,
    choose_isolated_tests,
    create_proposal_from_diagnosed_fault,
)

OWNER_KEY = "stage8-owner-key"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-b", "main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test")
    (root / "app.py").write_text("def value():\n    return 1\n", encoding="utf-8")
    (root / "tests").mkdir()
    (root / "tests" / "test_app.py").write_text("from app import value\n\ndef test_value():\n    assert value() == 1\n", encoding="utf-8")
    _git(root, "add", ".")
    _git(root, "commit", "-m", "initial")
    return root


@pytest.fixture
def store(tmp_path: Path) -> RepairProposalStore:
    return RepairProposalStore(tmp_path / "proposals.db", owner_key=OWNER_KEY)


def test_propose_only_does_not_apply(store, repo):
    diff = """--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 hello
+proposed only
"""
    (repo / "README.md").write_text("hello\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-m", "add readme")
    record = store.create_proposal(
        fault_evidence={"fault": "example", "source": "test"},
        target_file="README.md",
        unified_diff=diff,
        rationale="harmless proposal",
    )
    assert record.status == "PROPOSED"
    assert "proposed only" not in (repo / "README.md").read_text()
    read_back = store.get(record.proposal_id)
    assert read_back is not None
    assert read_back.status == "PROPOSED"


def test_fault_driven_proposal(store):
    fault = {
        "fault_id": "fault-123",
        "source": "friday.log",
        "summary": "repeated provider 503",
        "evidence": {"line": "Gemini provider error (service_error): 503 UNAVAILABLE"},
    }
    diff = """--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 hello
+fault driven
"""
    record = create_proposal_from_diagnosed_fault(
        store,
        fault,
        target_file="README.md",
        unified_diff=diff,
        rationale="from real fault",
    )
    assert record.status == "PROPOSED"
    assert record.fault_evidence["fault_id"] == "fault-123"
    assert record.fault_evidence["source"] == "friday.log"
    read_back = store.get(record.proposal_id)
    assert read_back.fault_evidence["summary"] == "repeated provider 503"


def test_automatic_test_choice_records_command(store, repo):
    diff = """--- a/app.py
+++ b/app.py
@@ -1,2 +1,3 @@
 def value():
+    # harmless
     return 1
"""
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="app.py",
        unified_diff=diff,
    )
    tested = store.test_in_isolation(record.proposal_id, repo_path=repo)
    assert tested.status == "TESTED_PASS"
    assert tested.isolated_test is not None
    assert tested.isolated_test["command"].endswith(" -m pytest -q tests/test_app.py") or "pytest -q tests/test_app.py" in tested.isolated_test["command"]
    assert "test_app.py" in tested.isolated_test["command"]
    assert tested.isolated_test["chosen_tests"] == ["tests/test_app.py"]
    assert tested.isolated_test["used_fallback"] is False
    assert "app.py" in tested.isolated_test["touched_files"]


def test_automatic_test_choice_fallback(store, tmp_path):
    repo = tmp_path / "repo2"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test")
    (repo / "README.md").write_text("hello\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-m", "initial")
    diff = """--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 hello
+change
"""
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff=diff,
    )
    tested = store.test_in_isolation(record.proposal_id, repo_path=repo, test_command=None)
    assert tested.isolated_test["used_fallback"] is True
    assert tested.isolated_test["chosen_tests"] == []
    assert tested.isolated_test["command"].endswith(" -m pytest -q")


def test_approval_only_with_owner_key(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
    )
    with pytest.raises(PermissionError):
        store.approve(record.proposal_id, "surendra", owner_key="wrong-key")
    with pytest.raises(PermissionError):
        store.approve(record.proposal_id, "surendra", owner_key=None)
    approved = store.approve(record.proposal_id, "surendra", owner_key=OWNER_KEY)
    assert approved.status == "APPROVED"
    assert approved.approval is not None
    assert approved.approval["approver"] == "surendra"
    assert approved.approval["deployment_triggered"] is False
    assert "manual" in approved.approval["deployment_note"] or "hand" in approved.approval["deployment_note"]


def test_reject_never_deploys(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
    )
    with pytest.raises(PermissionError):
        store.reject(record.proposal_id, "not safe", owner_key="wrong-key")
    rejected = store.reject(record.proposal_id, "not safe", owner_key=OWNER_KEY)
    assert rejected.status == "REJECTED"
    result = store.deploy(record.proposal_id, human_confirmed=True)
    assert result["allowed"] is False
    assert result["deployed"] is False
    assert store.get(record.proposal_id).status == "REJECTED"


def test_approval_does_not_deploy(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
    )
    store.approve(record.proposal_id, "surendra", owner_key=OWNER_KEY)
    result = store.deploy(record.proposal_id)
    assert result["allowed"] is False
    assert result["deployed"] is False
    assert store.get(record.proposal_id).status == "APPROVED"
    assert store.get(record.proposal_id).deployed is False


def test_record_read_back_matches(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example", "count": 1},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
        rationale="read back",
    )
    original = record.to_dict()
    read_back = store.get(record.proposal_id).to_dict()
    assert read_back["proposal_id"] == original["proposal_id"]
    assert read_back["status"] == original["status"]
    assert read_back["created_at"] == original["created_at"]
    assert read_back["fault_evidence"] == original["fault_evidence"]
    assert read_back["unified_diff"] == original["unified_diff"]
    assert read_back["transitions"] == original["transitions"]


class FakeNotifications:
    def __init__(self):
        self.calls = []

    def post_notification(self, message, category, severity, metadata=None, notification_id=None):
        self.calls.append(
            {
                "message": message,
                "category": category,
                "severity": severity,
                "metadata": metadata or {},
            }
        )
        return f"notif_{len(self.calls)}"


def test_one_notification_per_proposal(store):
    diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n def value():\n+    # harmless\n     return 1\n"
    record = store.create_proposal(
        fault_evidence={"fault": "example", "summary": "test fault"},
        target_file="app.py",
        unified_diff=diff,
        rationale="harmless",
    )
    fake = FakeNotifications()
    decided = store.record_sentinel_decision(
        record.proposal_id,
        decider=lambda: {"result": "needs_review", "audit_id": "audit-1", "rule": "owner_review", "reason": "needs review"},
        notifications=fake,
        action_base_url="",
    )
    assert decided.status == "SENTINEL_NEEDS_REVIEW"
    assert len(fake.calls) == 1
    assert fake.calls[0]["metadata"]["proposal_id"] == record.proposal_id
    assert "fault" in fake.calls[0]["message"].lower() or "test fault" in fake.calls[0]["message"]
    # second call must not notify again
    store.record_sentinel_decision(
        record.proposal_id,
        decider=lambda: {"result": "needs_review", "audit_id": "audit-2", "rule": "owner_review", "reason": "needs review"},
        notifications=fake,
        action_base_url="",
    )
    assert len(fake.calls) == 1


def test_approve_from_notification(store):
    diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n def value():\n+    # harmless\n     return 1\n"
    record = store.create_proposal(
        fault_evidence={"fault": "example", "summary": "test fault"},
        target_file="app.py",
        unified_diff=diff,
    )
    fake = FakeNotifications()
    decided = store.record_sentinel_decision(
        record.proposal_id,
        decider=lambda: {"result": "needs_review", "audit_id": "audit-1", "rule": "owner_review", "reason": "needs review"},
        notifications=fake,
        action_base_url="",
    )
    token = decided.approve_action_token
    assert token is not None
    approved = store.approve_from_notification(record.proposal_id, token)
    assert approved.status == "APPROVED"
    assert approved.approval is not None
    assert approved.approval["deployment_triggered"] is False
    assert approved.action_used is True


def test_replay_refused(store):
    diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n def value():\n+    # harmless\n     return 1\n"
    record = store.create_proposal(
        fault_evidence={"fault": "example", "summary": "test fault"},
        target_file="app.py",
        unified_diff=diff,
    )
    fake = FakeNotifications()
    decided = store.record_sentinel_decision(
        record.proposal_id,
        decider=lambda: {"result": "needs_review", "audit_id": "audit-1", "rule": "owner_review", "reason": "needs review"},
        notifications=fake,
        action_base_url="",
    )
    token = decided.approve_action_token
    store.approve_from_notification(record.proposal_id, token)
    with pytest.raises((PermissionError, ValueError)):
        store.approve_from_notification(record.proposal_id, token)


def test_reject_from_notification(store):
    diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n def value():\n+    # harmless\n     return 1\n"
    record = store.create_proposal(
        fault_evidence={"fault": "example", "summary": "test fault"},
        target_file="app.py",
        unified_diff=diff,
    )
    fake = FakeNotifications()
    decided = store.record_sentinel_decision(
        record.proposal_id,
        decider=lambda: {"result": "needs_review", "audit_id": "audit-1", "rule": "owner_review", "reason": "needs review"},
        notifications=fake,
        action_base_url="",
    )
    token = decided.reject_action_token
    assert token is not None
    rejected = store.reject_from_notification(record.proposal_id, token, "not safe")
    assert rejected.status == "REJECTED"
    assert rejected.action_used is True
    deploy_result = store.deploy(record.proposal_id)
    assert deploy_result["allowed"] is False
    assert deploy_result["deployed"] is False


def test_wrong_token_refused(store):
    diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n def value():\n+    # harmless\n     return 1\n"
    record = store.create_proposal(
        fault_evidence={"fault": "example", "summary": "test fault"},
        target_file="app.py",
        unified_diff=diff,
    )
    fake = FakeNotifications()
    store.record_sentinel_decision(
        record.proposal_id,
        decider=lambda: {"result": "needs_review", "audit_id": "audit-1", "rule": "owner_review", "reason": "needs review"},
        notifications=fake,
        action_base_url="",
    )
    with pytest.raises(PermissionError):
        store.approve_from_notification(record.proposal_id, "wrong-token")
