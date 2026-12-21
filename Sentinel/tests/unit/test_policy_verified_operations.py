"""Verified Sentinel policy decisions and audit read-back."""

from __future__ import annotations

import os
import tempfile

from sentinel.audit.audit_logger import AuditLogger
from sentinel.core.policy.verified_operations import (
    decide_policy,
    read_audit_entry,
)


def _logger(path: str) -> AuditLogger:
    return AuditLogger(log_path=path, signing_key="test-signing-key-at-least-24")


def test_allowed_decision_and_audit_read_back():
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "audit.jsonl")
        logger = _logger(path)

        decision = decide_policy(action="read_status", service="stratex", audit_logger=logger)

        assert decision["result"] == "allowed"
        assert decision["allowed"] is True
        assert decision["rule"] == "default_allow"

        record = read_audit_entry(logger, decision["audit_id"])
        assert record is not None
        assert record["result"] == decision["result"]
        assert record["rule"] == decision["rule"]
        assert record["reason"] == decision["reason"]


def test_blocked_decision_and_audit_read_back():
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "audit.jsonl")
        logger = _logger(path)

        decision = decide_policy(action="delete", service="stratex", audit_logger=logger)

        assert decision["result"] == "blocked"
        assert decision["allowed"] is False
        assert decision["rule"] == "blocked_actions"

        record = read_audit_entry(logger, decision["audit_id"])
        assert record is not None
        assert record["result"] == "blocked"
        assert record["rule"] == "blocked_actions"


def test_missing_input_returns_unknown():
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "audit.jsonl")
        logger = _logger(path)

        decision = decide_policy(action=None, service="stratex", audit_logger=logger)

        assert decision["result"] == "unknown"
        assert decision["allowed"] is False
        assert "required input is missing" in decision["reason"]

        record = read_audit_entry(logger, decision["audit_id"])
        assert record is not None
        assert record["result"] == "unknown"


def test_audit_failure_returns_unknown():
    class FailingLogger:
        log_path = None

        def log_event(self, **kwargs):
            raise RuntimeError("boom")

    decision = decide_policy(action="read_status", service="stratex", audit_logger=FailingLogger())

    assert decision["result"] == "unknown"
    assert decision["allowed"] is False
    assert decision["reason"] == "policy audit logging failed"
