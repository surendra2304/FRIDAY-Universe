"""Propose-only self-repair proposals.

FRIDAY may propose a patch, but it never applies one to the running system here.
A proposal carries the fault evidence, the file it would change, and a unified
diff as text. The diff is applied only in an isolated copy for testing. Sentinel
records the policy decision, and a human must approve before any deploy step.
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import sys
import subprocess
import tempfile
import urllib.request
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

UTC = timezone.utc


def _utcnow() -> str:
    return datetime.now(UTC).isoformat()


def _truncate(text: str, limit: int = 4000) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... truncated {len(text) - limit} chars"


@dataclass
class RepairProposal:
    proposal_id: str
    created_at: str
    fault_evidence: dict[str, Any]
    target_file: str
    unified_diff: str
    rationale: str
    proposed_by: str = "friday"
    status: str = "PROPOSED"
    isolated_test: dict[str, Any] | None = None
    sentinel_audit_id: str | None = None
    sentinel_result: str | None = None
    sentinel_rule: str | None = None
    sentinel_reason: str | None = None
    approval: dict[str, Any] | None = None
    rejection_reason: str | None = None
    cancelled_at: str | None = None
    transitions: list[dict[str, Any]] = field(default_factory=list)
    deployed: bool = False
    notification_id: str | None = None
    notification_sent_at: str | None = None
    approve_action_token: str | None = None
    reject_action_token: str | None = None
    action_expires_at: str | None = None
    action_used: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "proposal_id": self.proposal_id,
            "created_at": self.created_at,
            "fault_evidence": self.fault_evidence,
            "target_file": self.target_file,
            "unified_diff": self.unified_diff,
            "rationale": self.rationale,
            "proposed_by": self.proposed_by,
            "status": self.status,
            "isolated_test": self.isolated_test,
            "sentinel_audit_id": self.sentinel_audit_id,
            "sentinel_result": self.sentinel_result,
            "sentinel_rule": self.sentinel_rule,
            "sentinel_reason": self.sentinel_reason,
            "approval": self.approval,
            "rejection_reason": self.rejection_reason,
            "cancelled_at": self.cancelled_at,
            "transitions": self.transitions,
            "deployed": self.deployed,
            "notification_id": self.notification_id,
            "notification_sent_at": self.notification_sent_at,
            "approve_action_token": self.approve_action_token,
            "reject_action_token": self.reject_action_token,
            "action_expires_at": self.action_expires_at,
            "action_used": self.action_used,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "RepairProposal":
        return cls(
            proposal_id=str(raw["proposal_id"]),
            created_at=str(raw["created_at"]),
            fault_evidence=dict(raw.get("fault_evidence") or {}),
            target_file=str(raw.get("target_file") or ""),
            unified_diff=str(raw.get("unified_diff") or ""),
            rationale=str(raw.get("rationale") or ""),
            proposed_by=str(raw.get("proposed_by") or "friday"),
            status=str(raw.get("status") or "PROPOSED"),
            isolated_test=raw.get("isolated_test"),
            sentinel_audit_id=raw.get("sentinel_audit_id"),
            sentinel_result=raw.get("sentinel_result"),
            sentinel_rule=raw.get("sentinel_rule"),
            sentinel_reason=raw.get("sentinel_reason"),
            approval=raw.get("approval"),
            rejection_reason=raw.get("rejection_reason"),
            cancelled_at=raw.get("cancelled_at"),
            transitions=list(raw.get("transitions") or []),
            deployed=bool(raw.get("deployed", False)),
            notification_id=raw.get("notification_id"),
            notification_sent_at=raw.get("notification_sent_at"),
            approve_action_token=raw.get("approve_action_token"),
            reject_action_token=raw.get("reject_action_token"),
            action_expires_at=raw.get("action_expires_at"),
            action_used=bool(raw.get("action_used", False)),
        )


class RepairProposalStore:
    """Durable store for propose-only repair proposals."""

    def __init__(self, db_path: str | Path | None = None, owner_key: str | None = None) -> None:
        if db_path is None:
            db_path = os.environ.get(
                "FRIDAY_REPAIR_PROPOSALS_DB",
                str(Path.home() / ".friday" / "repair_proposals.db"),
            )
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.owner_key = owner_key if owner_key is not None else os.environ.get("FRIDAY_REPAIR_OWNER_KEY")
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS repair_proposals (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    record_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def _transition(self, record: RepairProposal, step: str, outcome: str, detail: str = "", **extra: Any) -> dict[str, Any]:
        transition = {
            "transition_id": f"transition_{uuid.uuid4().hex[:12]}",
            "timestamp": _utcnow(),
            "step": step,
            "outcome": outcome,
            "detail": detail,
            **extra,
        }
        record.transitions.append(transition)
        return transition

    def _save(self, record: RepairProposal) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO repair_proposals (id, created_at, status, record_json)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    created_at=excluded.created_at,
                    status=excluded.status,
                    record_json=excluded.record_json
                """,
                (record.proposal_id, record.created_at, record.status, json.dumps(record.to_dict(), sort_keys=True)),
            )
            conn.commit()

    def create_proposal(
        self,
        *,
        fault_evidence: dict[str, Any],
        target_file: str,
        unified_diff: str,
        rationale: str = "",
        proposed_by: str = "friday",
    ) -> RepairProposal:
        if not target_file.strip():
            raise ValueError("target_file is required")
        if not unified_diff.strip():
            raise ValueError("unified_diff is required")
        record = RepairProposal(
            proposal_id=f"repair_proposal_{uuid.uuid4().hex[:12]}",
            created_at=_utcnow(),
            fault_evidence=dict(fault_evidence or {}),
            target_file=target_file.strip(),
            unified_diff=unified_diff,
            rationale=rationale.strip(),
            proposed_by=proposed_by.strip() or "friday",
        )
        self._transition(record, "propose", "ACCEPTED", "proposal filed; no code was applied")
        self._save(record)
        return record

    def get(self, proposal_id: str) -> RepairProposal | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT record_json FROM repair_proposals WHERE id = ?",
                (proposal_id,),
            ).fetchone()
        if row is None:
            return None
        return RepairProposal.from_dict(json.loads(row["record_json"]))

    def list_proposals(self) -> list[RepairProposal]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT record_json FROM repair_proposals ORDER BY created_at"
            ).fetchall()
        return [RepairProposal.from_dict(json.loads(row["record_json"])) for row in rows]

    def test_in_isolation(
        self,
        proposal_id: str,
        *,
        repo_path: str | Path,
        test_command: str | None = None,
        timeout_seconds: int = 120,
    ) -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")
        if record.status in {"APPROVED", "REJECTED", "CANCELLED"}:
            raise ValueError(f"proposal is already {record.status.lower()}")

        repo = Path(repo_path).resolve()
        if not repo.is_dir():
            raise ValueError("repo_path must be a directory")

        touched_files = _touched_files(record.unified_diff)
        if test_command is None or not str(test_command).strip():
            test_command, chosen_tests, used_fallback = choose_isolated_tests(record.unified_diff, repo)
        else:
            chosen_tests = []
            used_fallback = False
        if not str(test_command).strip():
            raise ValueError("test_command is required")

        with tempfile.TemporaryDirectory(prefix="repair_proposal_") as temp_name:
            temp_repo = Path(temp_name) / "repo"
            shutil.copytree(repo, temp_repo, dirs_exist_ok=True)
            diff_path = Path(temp_name) / "proposal.diff"
            diff_path.write_text(record.unified_diff, encoding="utf-8")

            apply_result = subprocess.run(
                ["git", "apply", "--check", str(diff_path)],
                cwd=temp_repo,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )
            if apply_result.returncode != 0:
                test_result = {
                    "passed": False,
                    "returncode": apply_result.returncode,
                    "command": f"git apply --check {diff_path.name}",
                    "chosen_tests": chosen_tests,
                    "used_fallback": used_fallback,
                    "touched_files": touched_files,
                    "stdout": _truncate(apply_result.stdout),
                    "stderr": _truncate(apply_result.stderr),
                    "ran_at": _utcnow(),
                }
                record.status = "TESTED_FAIL"
                record.isolated_test = test_result
                self._transition(record, "isolated_test", "REFUSED", "diff did not apply in isolation", evidence=test_result)
                self._save(record)
                return record

            apply_result = subprocess.run(
                ["git", "apply", str(diff_path)],
                cwd=temp_repo,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )
            if apply_result.returncode != 0:
                test_result = {
                    "passed": False,
                    "returncode": apply_result.returncode,
                    "command": f"git apply {diff_path.name}",
                    "chosen_tests": chosen_tests,
                    "used_fallback": used_fallback,
                    "touched_files": touched_files,
                    "stdout": _truncate(apply_result.stdout),
                    "stderr": _truncate(apply_result.stderr),
                    "ran_at": _utcnow(),
                }
                record.status = "TESTED_FAIL"
                record.isolated_test = test_result
                self._transition(record, "isolated_test", "REFUSED", "diff apply failed in isolation", evidence=test_result)
                self._save(record)
                return record

            run_result = subprocess.run(
                test_command,
                shell=True,
                cwd=temp_repo,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )
            test_result = {
                "passed": run_result.returncode == 0,
                "returncode": run_result.returncode,
                "command": test_command,
                "chosen_tests": chosen_tests,
                "used_fallback": used_fallback,
                "touched_files": touched_files,
                "stdout": _truncate(run_result.stdout),
                "stderr": _truncate(run_result.stderr),
                "ran_at": _utcnow(),
            }

        if test_result["passed"]:
            record.status = "TESTED_PASS"
            outcome = "ACCEPTED"
            detail = "isolated test passed"
        else:
            record.status = "TESTED_FAIL"
            outcome = "REFUSED"
            detail = "isolated test failed"
        record.isolated_test = test_result
        self._transition(record, "isolated_test", outcome, detail, evidence=test_result)
        self._save(record)
        return record

    def record_sentinel_decision(
        self,
        proposal_id: str,
        *,
        decider: Callable[[], dict[str, Any]] | None = None,
        sentinel_base_url: str = "http://127.0.0.1:8008",
        sentinel_api_key: str | None = None,
        action: str = "deploy",
        service: str = "friday",
        timeout_seconds: int = 10,
        notifications: Any = None,
        action_base_url: str = "",
    ) -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")

        if decider is None:
            api_key = sentinel_api_key or os.environ.get("SENTINEL_API_KEY", "")
            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["X-API-Key"] = api_key
            body = json.dumps({"action": action, "service": service}).encode("utf-8")
            request = urllib.request.Request(
                sentinel_base_url.rstrip("/") + "/v1/policy/verify",
                data=body,
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
                decision = json.loads(response.read().decode("utf-8"))
        else:
            decision = decider()

        record.sentinel_audit_id = decision.get("audit_id")
        record.sentinel_result = decision.get("result")
        record.sentinel_rule = decision.get("rule")
        record.sentinel_reason = decision.get("reason")
        if record.sentinel_result == "needs_review":
            record.status = "SENTINEL_NEEDS_REVIEW"
            outcome = "ACCEPTED"
            detail = "Sentinel recorded a review decision"
        elif record.sentinel_result == "blocked":
            record.status = "SENTINEL_BLOCKED"
            outcome = "REFUSED"
            detail = "Sentinel blocked the proposal"
        else:
            record.status = "SENTINEL_DECIDED"
            outcome = "ACCEPTED"
            detail = "Sentinel recorded a policy decision"
        if record.sentinel_result == "needs_review" and not record.notification_sent_at:
            now = _utcnow()
            from datetime import timedelta
            expiry = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
            record.approve_action_token = f"approve_{uuid.uuid4().hex}"
            record.reject_action_token = f"reject_{uuid.uuid4().hex}"
            record.action_expires_at = expiry
            record.action_used = False
            approve_url = f"{action_base_url.rstrip('/')}/api/repair-proposals/{record.proposal_id}/actions/approve?token={record.approve_action_token}"
            reject_url = f"{action_base_url.rstrip('/')}/api/repair-proposals/{record.proposal_id}/actions/reject?token={record.reject_action_token}"
            test_result = "not run"
            if isinstance(record.isolated_test, dict):
                test_result = "PASS" if record.isolated_test.get("passed") else "FAIL"
            message = (
                f"FRIDAY found a fault: {record.fault_evidence.get('summary') or record.fault_evidence.get('fault_id')}. "
                f"File: {record.target_file}. "
                f"Change: {record.rationale or 'proposed patch'}. "
                f"Isolated test: {test_result}. "
                f"Proposal id: {record.proposal_id}. "
                f"Approve: {approve_url} Reject: {reject_url}"
            )
            metadata = {
                "proposal_id": record.proposal_id,
                "fault_id": record.fault_evidence.get("fault_id"),
                "target_file": record.target_file,
                "approve_url": approve_url,
                "reject_url": reject_url,
                "expires_at": expiry,
            }
            if notifications is not None and hasattr(notifications, "post_notification"):
                record.notification_id = notifications.post_notification(
                    message=message,
                    category="repair_proposal",
                    severity="warning",
                    metadata=metadata,
                )
            record.notification_sent_at = now

        self._transition(
            record,
            "sentinel_decision",
            outcome,
            detail,
            evidence={
                "audit_id": record.sentinel_audit_id,
                "result": record.sentinel_result,
                "rule": record.sentinel_rule,
                "reason": record.sentinel_reason,
            },
        )
        self._save(record)
        return record

    def approve(self, proposal_id: str, approver: str, owner_key: str | None = None) -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")
        if record.status == "REJECTED":
            raise ValueError("rejected proposal cannot be approved")
        if record.status == "CANCELLED":
            raise ValueError("cancelled proposal cannot be approved")
        expected_key = self.owner_key
        supplied_key = owner_key if owner_key is not None else None
        if not expected_key or supplied_key != expected_key:
            raise PermissionError("owner key is required to approve a repair proposal")
        record.approval = {
            "approver": approver.strip(),
            "approved_at": _utcnow(),
            "approval_id": f"approval_{uuid.uuid4().hex[:12]}",
            "deployment_triggered": False,
            "deployment_note": "approval does not deploy; manual deploy required",
        }
        record.status = "APPROVED"
        self._transition(record, "approve", "ACCEPTED", "human approval recorded", evidence=record.approval)
        self._save(record)
        return record

    def reject(self, proposal_id: str, reason: str = "", owner_key: str | None = None) -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")
        expected_key = self.owner_key
        supplied_key = owner_key if owner_key is not None else None
        if not expected_key or supplied_key != expected_key:
            raise PermissionError("owner key is required to reject a repair proposal")
        record.status = "REJECTED"
        record.rejection_reason = reason.strip() or "rejected by human"
        self._transition(record, "reject", "ACCEPTED", record.rejection_reason)
        self._save(record)
        return record

    def cancel(self, proposal_id: str, reason: str = "") -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")
        record.status = "CANCELLED"
        record.cancelled_at = _utcnow()
        self._transition(record, "cancel", "ACCEPTED", reason.strip() or "cancelled")
        self._save(record)
        return record

    def delete(self, proposal_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM repair_proposals WHERE id = ?", (proposal_id,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def _action_valid(self, record: RepairProposal, token: str, expected_token: str | None) -> None:
        if not expected_token or token != expected_token:
            raise PermissionError("invalid or unknown action token")
        if record.action_used:
            raise PermissionError("action already used")
        if record.status != "SENTINEL_NEEDS_REVIEW":
            raise ValueError("proposal is already decided")
        if record.action_expires_at:
            try:
                expires = datetime.fromisoformat(str(record.action_expires_at).replace("Z", "+00:00"))
            except ValueError as exc:
                raise ValueError("invalid action expiry") from exc
            if datetime.now(timezone.utc) > expires:
                raise PermissionError("action expired")

    def approve_from_notification(self, proposal_id: str, action_token: str) -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")
        self._action_valid(record, action_token, record.approve_action_token)
        approved = self.approve(proposal_id, "surendra", owner_key=self.owner_key)
        approved.action_used = True
        approved.approve_action_token = None
        approved.reject_action_token = None
        self._save(approved)
        return approved

    def reject_from_notification(self, proposal_id: str, action_token: str, reason: str = "rejected via notification") -> RepairProposal:
        record = self.get(proposal_id)
        if record is None:
            raise ValueError(f"unknown proposal: {proposal_id}")
        self._action_valid(record, action_token, record.reject_action_token)
        rejected = self.reject(proposal_id, reason, owner_key=self.owner_key)
        rejected.action_used = True
        rejected.approve_action_token = None
        rejected.reject_action_token = None
        self._save(rejected)
        return rejected

    def deploy(self, proposal_id: str, *, human_confirmed: bool = False) -> dict[str, Any]:
        record = self.get(proposal_id)
        if record is None:
            return {"allowed": False, "reason": "unknown proposal", "deployed": False}
        if record.status == "REJECTED":
            result = {"allowed": False, "reason": "rejected proposal can never deploy", "deployed": False}
            self._transition(record, "deploy", "REFUSED", result["reason"])
            self._save(record)
            return result
        if record.status != "APPROVED":
            result = {"allowed": False, "reason": "proposal is not approved", "deployed": False}
            self._transition(record, "deploy", "REFUSED", result["reason"])
            self._save(record)
            return result
        if not human_confirmed:
            result = {
                "allowed": False,
                "reason": "explicit human confirmation is required; FRIDAY does not deploy",
                "deployed": False,
            }
            self._transition(record, "deploy", "REFUSED", result["reason"])
            self._save(record)
            return result
        record.status = "READY_FOR_MANUAL_DEPLOY"
        record.deployed = False
        self._transition(record, "deploy", "ACCEPTED", "approved for manual deploy only; no deployment executed")
        self._save(record)
        return {
            "allowed": True,
            "reason": "approved for manual deploy only; FRIDAY does not deploy",
            "deployed": False,
            "proposal_id": proposal_id,
        }


def _touched_files(unified_diff: str) -> list[str]:
    touched: list[str] = []
    for line in unified_diff.splitlines():
        if line.startswith("+++ ") or line.startswith("--- "):
            path = line[6:].strip()
            if path and path != "/dev/null":
                if path.startswith("b/") or path.startswith("a/"):
                    path = path[2:]
                if path not in touched:
                    touched.append(path)
    return touched


def choose_isolated_tests(unified_diff: str, repo_path: str | Path) -> tuple[str, list[str], bool]:
    repo = Path(repo_path)
    touched = _touched_files(unified_diff)
    chosen: list[str] = []
    for relative in touched:
        if not relative.endswith(".py"):
            continue
        stem = Path(relative).stem
        candidates = []
        direct = repo / "tests" / f"test_{stem}.py"
        if direct.is_file():
            candidates.append(direct)
        tests_dir = repo / "tests"
        if tests_dir.is_dir():
            for path in tests_dir.glob(f"*{stem}*.py"):
                if path not in candidates:
                    candidates.append(path)
        for candidate in candidates:
            rel = candidate.relative_to(repo).as_posix()
            if rel not in chosen:
                chosen.append(rel)
    if chosen:
        return f"{sys.executable} -m pytest -q " + " ".join(chosen), chosen, False
    return f"{sys.executable} -m pytest -q", [], True


def create_proposal_from_diagnosed_fault(
    store: "RepairProposalStore",
    fault: dict[str, Any],
    *,
    target_file: str,
    unified_diff: str,
    rationale: str = "",
    proposed_by: str = "friday",
) -> RepairProposal:
    if not isinstance(fault, dict):
        raise ValueError("fault must be a mapping")
    if not (fault.get("fault_id") or fault.get("source")):
        raise ValueError("fault must contain fault_id or source")
    if not (fault.get("summary") or fault.get("evidence")):
        raise ValueError("fault must contain summary or evidence")
    fault_evidence = {
        "fault_id": fault.get("fault_id"),
        "source": fault.get("source"),
        "summary": fault.get("summary"),
        "detected_at": fault.get("detected_at") or _utcnow(),
        "evidence": fault.get("evidence", {}),
    }
    return store.create_proposal(
        fault_evidence=fault_evidence,
        target_file=target_file,
        unified_diff=unified_diff,
        rationale=rationale,
        proposed_by=proposed_by,
    )
