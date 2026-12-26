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

import copy, re, unicodedata
from typing import Any


def _credential_shaped(v):
    if type(v) is not str: return False
    import urllib.parse
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","ghu","ghs","ghr","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","xoxr","xoxs","eyj")): return True
    if skeleton in ("token","secret","key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

class CallPermissionLedger:
    """In-memory, tenant-scoped ledger (fixture-grade, no live writes)."""

    def __init__(self) -> None:
        self._pending: dict[tuple[str, str], dict[str, Any]] = {}
        self._receipts: dict[tuple[str, str], dict[str, Any]] = {}
        self._actions: dict[str, list[dict[str, Any]]] = {}

    # -- helpers -----------------------------------------------------
    @staticmethod
    def _norm(value):
        return value.strip() if isinstance(value, str) else value

    @classmethod
    def _key(cls, tenant_id: str, call_id: str) -> tuple[str, str]:
        tenant_id, call_id = cls._norm(tenant_id), cls._norm(call_id)
        if not isinstance(tenant_id, str) or not isinstance(call_id, str) or not tenant_id or not call_id or _credential_shaped(tenant_id) or _credential_shaped(call_id):
            raise ValueError("tenant_id and call_id are required")
        return (tenant_id, call_id)

    @staticmethod
    def _permission_ok(permission, tenant_id: str, action: str) -> bool:
        if not isinstance(permission, dict):
            return False
        norm = CallPermissionLedger._norm
        return (
            norm(permission.get("status")) == "granted"
            and norm(permission.get("tenant_id")) == norm(tenant_id)
            and norm(permission.get("action")) == norm(action)
            and bool(norm(tenant_id)) and bool(norm(action))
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
        tenant_id, call_id = self._norm(tenant_id), self._norm(call_id)
        interpreted_action = self._norm(interpreted_action)
        if _credential_shaped(interpreted_action):
            raise ValueError("interpreted_action must be a string")
        if _credential_shaped(transcript):
            transcript = None
        if interpreted_action is not None and not isinstance(interpreted_action, str):
            raise ValueError("interpreted_action must be a string")
        if candidates is not None and not isinstance(candidates, (list, tuple)):
            raise ValueError("candidates must be a sequence")
        key = self._key(tenant_id, call_id)
        if key in self._receipts:
            return copy.deepcopy(self._receipts[key])
        candidates = [self._norm(c) for c in (candidates or ()) if isinstance(c, str) and self._norm(c)]
        is_ambiguous = bool(ambiguous) or len(candidates) > 1 \
            or not interpreted_action
        if is_ambiguous:
            # Resubmission refreshes pending evidence; never serve stale
            # candidates/transcript from an earlier ambiguous submit.
            pending = self._pending[key] = {
                "receipt_id": f"{tenant_id}:{call_id}:pending",
                "tenant_id": tenant_id,
                "call_id": call_id,
                "status": "needs_clarification",
                "outcome": None,
                "candidates": candidates,
                "transcript_is_result": False,
                "transcript_evidence": transcript,
            }
            return copy.deepcopy(pending)
        return self._finalize(tenant_id, call_id, interpreted_action,
                              permission, transcript)

    def clarify(self, *, tenant_id, call_id, corrected_action,
                permission=None):
        tenant_id, call_id = self._norm(tenant_id), self._norm(call_id)
        corrected_action = self._norm(corrected_action)
        if _credential_shaped(corrected_action):
            raise ValueError("corrected_action must be a string")
        if not isinstance(corrected_action, str):
            raise ValueError("corrected_action must be a string")
        key = self._key(tenant_id, call_id)
        if key in self._receipts:
            return copy.deepcopy(self._receipts[key])
        if key not in self._pending:
            raise ValueError("no pending clarification for this tenant/call")
        if not corrected_action:
            raise ValueError("corrected_action is required")
        candidates = self._pending[key].get("candidates") or []
        if candidates and corrected_action not in candidates:
            raise ValueError("corrected_action is not a pending candidate")
        transcript = self._pending[key].get("transcript_evidence")
        return self._finalize(tenant_id, call_id, corrected_action,
                              permission, transcript)

    def actions_for(self, tenant_id: str) -> list[dict[str, Any]]:
        return copy.deepcopy(self._actions.get(self._norm(tenant_id), []))

    def outcome_for(self, tenant_id: str, call_id: str):
        receipt = self._receipts.get((self._norm(tenant_id), self._norm(call_id)))
        return copy.deepcopy(receipt["outcome"]) if receipt else None
