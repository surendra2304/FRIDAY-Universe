"""UTP-196: call understanding and permission record stay separate.

A transcript is evidence of what was said, never the result. An
interpreted action becomes a tenant outcome only when it is
unambiguous (or clarified) AND a separate permission record for that
tenant and action grants it. Ambiguous understanding records no
outcome before clarification; a corrected understanding produces
exactly one action, or exactly one escalation when permission is
missing, denied, or for another tenant/action. Retries return the
same receipt; another tenant's records are never touched.
"""

from __future__ import annotations

import copy
from typing import Any


class CallPermissionLedger:
    """In-memory, tenant-scoped ledger (fixture-grade, no live writes)."""

    def __init__(self) -> None:
        self._pending: dict[tuple[str, str], dict[str, Any]] = {}
        self._receipts: dict[tuple[str, str], dict[str, Any]] = {}
        self._actions: dict[str, list[dict[str, Any]]] = {}

    # -- helpers -----------------------------------------------------
    @staticmethod
    def _clean(value):
        return value.strip() if isinstance(value, str) and value.strip() else None

    @classmethod
    def _key(cls, tenant_id: str, call_id: str) -> tuple[str, str]:
        tenant, call = cls._clean(tenant_id), cls._clean(call_id)
        if tenant is None or call is None:
            raise ValueError("tenant_id and call_id are required")
        return (tenant, call)

    @staticmethod
    def _permission_ok(permission, tenant_id: str, action: str) -> bool:
        if not isinstance(permission, dict):
            return False
        return (
            permission.get("status") == "granted"
            and CallPermissionLedger._clean(permission.get("tenant_id")) == tenant_id
            and CallPermissionLedger._clean(permission.get("action")) == action
        )

    def _finalize(self, tenant_id, call_id, action, permission, transcript):
        key = (tenant_id, call_id)
        if key in self._receipts:  # retry: same receipt, no second outcome
            return copy.deepcopy(self._receipts[key])
        granted = self._permission_ok(permission, tenant_id, action)
        kind = "action" if granted else "escalation"
        outcome = {"kind": kind, "action": action, "tenant_id": tenant_id,
                   "call_id": call_id}
        self._actions.setdefault(tenant_id, []).append(copy.deepcopy(outcome))
        receipt = {
            "receipt_id": f"{tenant_id}:{call_id}:receipt",
            "tenant_id": tenant_id,
            "call_id": call_id,
            "status": "action_recorded" if granted else "escalated",
            "outcome": outcome,
            "transcript_is_result": False,
            "transcript_evidence": transcript,
        }
        self._receipts[key] = receipt
        self._pending.pop(key, None)
        return copy.deepcopy(receipt)

    # -- public API --------------------------------------------------
    def submit(self, *, tenant_id, call_id, transcript,
               interpreted_action=None, candidates=(), ambiguous=False,
               permission=None):
        key = self._key(tenant_id, call_id)
        tenant_id, call_id = key
        interpreted_action = self._clean(interpreted_action)
        if key in self._receipts:
            return copy.deepcopy(self._receipts[key])
        candidates = list(candidates or ())
        is_ambiguous = bool(ambiguous) or len(candidates) > 1 \
            or not interpreted_action
        if is_ambiguous:
            pending = self._pending.setdefault(key, {
                "receipt_id": f"{tenant_id}:{call_id}:pending",
                "tenant_id": tenant_id,
                "call_id": call_id,
                "status": "needs_clarification",
                "outcome": None,
                "candidates": candidates,
                "transcript_is_result": False,
                "transcript_evidence": transcript,
            })
            return copy.deepcopy(pending)
        return self._finalize(tenant_id, call_id, interpreted_action,
                              permission, transcript)

    def clarify(self, *, tenant_id, call_id, corrected_action,
                permission=None):
        key = self._key(tenant_id, call_id)
        tenant_id, call_id = key
        corrected_action = self._clean(corrected_action)
        if key in self._receipts:
            return copy.deepcopy(self._receipts[key])
        if key not in self._pending:
            raise ValueError("no pending clarification for this tenant/call")
        if not corrected_action:
            raise ValueError("corrected_action is required")
        transcript = self._pending[key].get("transcript_evidence")
        return self._finalize(tenant_id, call_id, corrected_action,
                              permission, transcript)

    def actions_for(self, tenant_id: str) -> list[dict[str, Any]]:
        tenant = self._clean(tenant_id)
        return copy.deepcopy(self._actions.get(tenant, [])) if tenant else []

    def outcome_for(self, tenant_id: str, call_id: str):
        try:
            key = self._key(tenant_id, call_id)
        except ValueError:
            return None
        receipt = self._receipts.get(key)
        return copy.deepcopy(receipt["outcome"]) if receipt else None
