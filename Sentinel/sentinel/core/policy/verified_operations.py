"""Verified Sentinel policy decisions with tamper-evident audit read-back.

This module keeps policy decisions explicit and auditable. A decision is never
reported as allowed unless the policy check succeeds and the required input is
present. Missing or failed checks are reported as ``unknown``.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any

UTC = timezone.utc

BLOCKED_ACTIONS = {
    "block",
    "blocked",
    "delete",
    "delete_audit",
    "disable_audit",
    "exfiltrate",
    "shutdown",
    "bypass_policy",
}
REVIEW_ACTIONS = {
    "review",
    "needs_review",
    "deploy",
    "grant_access",
    "modify_policy",
    "change_risk_gate",
}


def _decision_value(result: str) -> str:
    return {
        "allowed": "ALLOWED",
        "blocked": "BLOCKED",
        "needs_review": "NEEDS_REVIEW",
        "unknown": "UNKNOWN",
    }.get(result, "UNKNOWN")


def decide_policy(
    *,
    action: Any,
    service: Any,
    audit_logger: Any,
    rule: str | None = None,
    reason: str | None = None,
) -> dict[str, Any]:
    """Evaluate one policy decision and record it in the audit log."""
    audit_id = f"policy-verify-{uuid.uuid4()}"
    timestamp = datetime.now(UTC).isoformat()

    if action is None or service is None:
        missing = "action" if action is None else "service"
        result = "unknown"
        rule = "input_validation"
        reason = f"required input is missing: {missing}"
    else:
        action_text = str(action).strip()
        service_text = str(service).strip()
        if not action_text or not service_text:
            missing = "action" if not action_text else "service"
            result = "unknown"
            rule = "input_validation"
            reason = f"required input is missing: {missing}"
        elif rule is None or reason is None:
            lowered = action_text.lower()
            if lowered in BLOCKED_ACTIONS or "block" in lowered:
                result = "blocked"
                rule = "blocked_actions"
                reason = "action is blocked by policy"
            elif lowered in REVIEW_ACTIONS or "review" in lowered:
                result = "needs_review"
                rule = "human_review_required"
                reason = "action requires review"
            else:
                result = "allowed"
                rule = "default_allow"
                reason = "action is allowed by policy"

    allowed = result == "allowed"
    audit_details = {
        "result": result,
        "rule": rule,
        "reason": reason,
        "action": action,
        "service": service,
        "timestamp": timestamp,
    }

    try:
        entry = audit_logger.log_event(
            entry_id=audit_id,
            event_type="POLICY_VERIFY",
            actor="sentinel",
            action_type=str(action) if action is not None else "unknown",
            scope_policy=rule,
            decision=_decision_value(result),
            target=str(service) if service is not None else None,
            details=audit_details,
        )
        timestamp = getattr(entry, "timestamp", timestamp)
        audit_details["timestamp"] = timestamp
    except Exception:
        return {
            "result": "unknown",
            "allowed": False,
            "rule": "audit_logging",
            "reason": "policy audit logging failed",
            "audit_id": audit_id,
            "action": action,
            "service": service,
            "timestamp": timestamp,
        }

    return {
        "result": result,
        "allowed": allowed,
        "rule": rule,
        "reason": reason,
        "audit_id": audit_id,
        "action": action,
        "service": service,
        "timestamp": timestamp,
    }


def read_audit_entry(audit_logger: Any, audit_id: str) -> dict[str, Any] | None:
    """Read one audit entry by its stable id."""
    log_path = getattr(audit_logger, "log_path", None)
    if not log_path or not os.path.exists(log_path):
        return None
    try:
        with open(log_path, encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if entry.get("entry_id") == audit_id:
                    details = entry.get("details") or {}
                    return {
                        "audit_id": entry.get("entry_id"),
                        "timestamp": entry.get("timestamp"),
                        "action": details.get("action", entry.get("action_type")),
                        "service": details.get("service", entry.get("target")),
                        "rule": details.get("rule", entry.get("scope_policy")),
                        "reason": details.get("reason"),
                        "result": details.get("result", entry.get("decision", "").lower()),
                        "decision": entry.get("decision"),
                    }
    except OSError:
        return None
    return None
