import subprocess
import tempfile
from pathlib import Path

import pytest

from friday.autonomous.repair_proposals import RepairProposalStore


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-b", "main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test")
    (root / "README.md").write_text("hello\n", encoding="utf-8")
    _git(root, "add", "README.md")
    _git(root, "commit", "-m", "initial")
    return root


@pytest.fixture
def store(tmp_path: Path) -> RepairProposalStore:
    return RepairProposalStore(tmp_path / "proposals.db")


def test_propose_only_does_not_apply(store, repo):
    diff = """--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 hello
+proposed only
"""
    record = store.create_proposal(
        fault_evidence={"fault": "example", "source": "test"},
        target_file="README.md",
        unified_diff=diff,
        rationale="harmless proposal",
    )
    assert record.status == "PROPOSED"
    assert "proposed only" not in (repo / "README.md").read_text()
    assert record.unified_diff == diff
    read_back = store.get(record.proposal_id)
    assert read_back is not None
    assert read_back.status == "PROPOSED"


def test_isolated_test_result(store, repo):
    diff = """--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 hello
+isolated
"""
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff=diff,
    )
    tested = store.test_in_isolation(
        record.proposal_id,
        repo_path=repo,
        test_command="python3 -c \"print('isolated ok')\"",
    )
    assert tested.status == "TESTED_PASS"
    assert tested.isolated_test is not None
    assert tested.isolated_test["passed"] is True
    assert "isolated ok" in tested.isolated_test["stdout"]
    assert "isolated" not in (repo / "README.md").read_text()
    read_back = store.get(record.proposal_id)
    assert read_back.status == "TESTED_PASS"


def test_sentinel_decision(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
    )

    def fake_decider():
        return {
            "result": "needs_review",
            "rule": "human_review_required",
            "reason": "action requires review",
            "audit_id": "audit_test_123",
        }

    decided = store.record_sentinel_decision(record.proposal_id, decider=fake_decider)
    assert decided.sentinel_result == "needs_review"
    assert decided.sentinel_rule == "human_review_required"
    assert decided.sentinel_audit_id == "audit_test_123"
    assert decided.status == "SENTINEL_NEEDS_REVIEW"
    read_back = store.get(record.proposal_id)
    assert read_back.sentinel_audit_id == "audit_test_123"


def test_deploy_blocked_without_approval(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
    )
    result = store.deploy(record.proposal_id)
    assert result["allowed"] is False
    assert result["deployed"] is False
    assert store.get(record.proposal_id).deployed is False


def test_rejected_never_deploys(store):
    record = store.create_proposal(
        fault_evidence={"fault": "example"},
        target_file="README.md",
        unified_diff="--- a/README.md\n+++ b/README.md\n@@ -1 +1,2 @@\n hello\n+change\n",
    )
    store.reject(record.proposal_id, "not safe")
    result = store.deploy(record.proposal_id, human_confirmed=True)
    assert result["allowed"] is False
    assert result["deployed"] is False
    assert store.get(record.proposal_id).status == "REJECTED"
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
