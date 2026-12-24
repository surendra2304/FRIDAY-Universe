"""UTP-217: one-time mock approval bound to the exact planned action.

A disposable, local-only fixture. A grant is created for one exact
action envelope (action id, actor, type and arguments, digested
canonically) with a bound expiry. Only an authorized fixture approver
can approve it, approval replay returns the same receipt without
creating a new grant or delivery, and only the exact still-valid
approved envelope can execute -- once. Changed arguments, an expired
envelope, an unrecognized grant and a mixed/unauthorized identity are
all clear no-ops. The executor is a typed no-op counter; there is no
external action and no outbound messenger. Audit records carry
fixture IDs and terminal states only, never argument payloads.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Iterable, Mapping


def action_digest(action: Mapping[str, Any]) -> str:
    """Canonical digest of the exact planned action envelope."""
    envelope = {
        "action_id": action.get("action_id"),
        "actor_id": action.get("actor_id"),
        "action_type": action.get("action_type"),
        "arguments": action.get("arguments") or {},
    }
    canonical = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


class NoOpCounter:
    """Typed no-op executor: counts executions, does nothing else."""

    def __init__(self) -> None:
        self.count = 0
        self.executed_action_ids: list[str] = []

    def execute(self, action_id: str) -> None:
        self.count += 1
        self.executed_action_ids.append(action_id)


class OneTimeApprovalStore:
    """Disposable approval store with a caller-supplied fake clock."""

    def __init__(self, authorized_approvers: Iterable[str]) -> None:
        self._authorized = set(authorized_approvers)
        self._grants: dict[str, dict[str, Any]] = {}
        self._approval_events: dict[str, dict[str, Any]] = {}
        self._seq = 0
        self.audit: list[dict[str, Any]] = []

    def _record(self, grant: Mapping[str, Any], state: str) -> None:
        self.audit.append(
            {
                "grant_id": grant.get("grant_id"),
                "action_id": grant.get("action_id"),
                "actor_id": grant.get("actor_id"),
                "approver_id": grant.get("approver_id"),
                "terminal_state": state,
            }
        )

    def create_grant(
        self, action: Mapping[str, Any], *, now: float, ttl_seconds: float
    ) -> dict[str, Any]:
        self._seq += 1
        grant_id = f"grant-{self._seq:04d}"
        grant = {
            "grant_id": grant_id,
            "action_id": action.get("action_id"),
            "actor_id": action.get("actor_id"),
            "digest": action_digest(action),
            "expires_at": now + ttl_seconds,
            "approver_id": None,
            "state": "pending",
        }
        self._grants[grant_id] = grant
        self._record(grant, "pending")
        return {"grant_id": grant_id, "expires_at": grant["expires_at"],
                "state": "pending"}

    def approve(
        self, grant_id: str, *, approver_id: str, event_id: str, now: float
    ) -> dict[str, Any]:
        # Replay of the same mock decision event: same receipt, no new
        # grant and no new delivery.
        if event_id in self._approval_events:
            receipt = dict(self._approval_events[event_id])
            receipt["replayed"] = True
            return receipt
        grant = self._grants.get(grant_id)
        if grant is None:
            receipt = {"grant_id": grant_id, "state": "unknown_grant",
                       "approved": False, "replayed": False}
        elif approver_id not in self._authorized:
            receipt = {"grant_id": grant_id, "state": "unauthorized_approver",
                       "approved": False, "replayed": False}
            self._record({**grant, "approver_id": approver_id},
                         "unauthorized_approver")
        elif now >= grant["expires_at"]:
            grant["state"] = "expired"
            receipt = {"grant_id": grant_id, "state": "expired",
                       "approved": False, "replayed": False}
            self._record(grant, "expired")
        elif grant["state"] != "pending":
            receipt = {"grant_id": grant_id, "state": grant["state"],
                       "approved": grant["state"] == "approved",
                       "replayed": False}
        else:
            grant["state"] = "approved"
            grant["approver_id"] = approver_id
            receipt = {"grant_id": grant_id, "state": "approved",
                       "approved": True, "replayed": False}
            self._record(grant, "approved")
        self._approval_events[event_id] = dict(receipt)
        return receipt

    def execute(
        self,
        grant_id: str,
        action: Mapping[str, Any],
        *,
        now: float,
        counter: NoOpCounter,
    ) -> dict[str, Any]:
        grant = self._grants.get(grant_id)
        if grant is None:
            return {"grant_id": grant_id, "executed": False,
                    "state": "unknown_grant"}
        if grant["state"] == "used":
            self._record(grant, "replay_rejected")
            return {"grant_id": grant_id, "executed": False,
                    "state": "already_used"}
        if grant["state"] != "approved":
            return {"grant_id": grant_id, "executed": False,
                    "state": grant["state"]}
        if now >= grant["expires_at"]:
            grant["state"] = "expired"
            self._record(grant, "expired")
            return {"grant_id": grant_id, "executed": False,
                    "state": "expired"}
        if action_digest(action) != grant["digest"]:
            # Changed arguments never carry the old approval forward,
            # and the attempt does not consume the grant.
            self._record(grant, "changed_action_rejected")
            return {"grant_id": grant_id, "executed": False,
                    "state": "changed_action"}
        grant["state"] = "used"
        counter.execute(str(grant["action_id"]))
        self._record(grant, "executed")
        return {"grant_id": grant_id, "executed": True, "state": "executed",
                "action_id": grant["action_id"]}
