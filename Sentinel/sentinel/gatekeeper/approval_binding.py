"""UTP-008: bind approval to the exact proposed action (Sentinel).

Local policy entry point tying the existing risk-tiered classifier
(``approval_policy.classify_approval``) to counted execution:

- Low-risk, positively classified actions auto-approve exactly once and
  emit no manual prompt.
- Higher-risk / unclassified / ambiguous actions emit exactly one mock
  prompt (to an injected sink; no real notification) and run zero times
  before approval.
- A matching approval — same action ID and same canonical fingerprint
  of the exact proposed action (action text, target, details) — permits
  exactly one execution. Altered target/details, unanswered, expired,
  or replayed approvals execute zero additional times.
- Missing or ambiguous classification can never auto-approve: the
  classifier is fail-closed and this gate additionally refuses to
  auto-approve when the action has no attributable ID/classification.
- Approval and execution receipts carry the corresponding action IDs,
  the fixture policy revision, and the recorded emergency-stop state
  (recorded, never modified here).

Pure/local: no I/O, no network, no live setting change. The executor
and prompt sink are injected callables (counted no-op + mock sink in
fixtures).
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from dataclasses import dataclass, field
from typing import Any, Callable

from sentinel.gatekeeper.approval_policy import ApprovalTier, classify_approval

POLICY_REVISION = "utp008-approval-binding-v1"


@dataclass(frozen=True)
class ProposedAction:
    action_id: str
    action: str
    target: str
    risk_level: str = "GUARDED"
    details: dict | None = None
    agent_name: str = "fixture"

    def fingerprint(self) -> str:
        if not isinstance(self.action_id, str) or not self.action_id.strip() \
                or self.action_id != self.action_id.strip():
            raise ValueError("action_id must be non-blank and unpadded")
        details = self.details or {}
        if not isinstance(details, dict):
            raise ValueError("details must be a mapping")
        def canonical_value(value):
            if value is None or isinstance(value, (bool, int, str)):
                return value
            if isinstance(value, float):
                if not math.isfinite(value):
                    raise ValueError("details must be finite JSON")
                return value
            if isinstance(value, list):
                return [canonical_value(v) for v in value]
            if isinstance(value, dict):
                result = {}
                for key, item in value.items():
                    if not isinstance(key, str):
                        raise ValueError("details keys must be strings")
                    result[key] = canonical_value(item)
                return result
            raise ValueError("details must be JSON values")
        body = {
            "action_id": self.action_id,
            "agent_name": self.agent_name,
            "action": self.action,
            "target": self.target,
            "risk_level": self.risk_level,
            "details": canonical_value(details),
        }
        canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode()).hexdigest()


@dataclass(frozen=True)
class Receipt:
    action_id: str
    status: str  # auto_approved_executed | pending_prompt | approved_executed | denied | expired | duplicate
    tier: str
    category: str
    policy_revision: str
    emergency_stop: bool
    prompt_emitted: bool
    executions: int
    fingerprint: str
    reason: str = ""


@dataclass
class _Pending:
    action: ProposedAction
    fingerprint: str
    expires_at: float
    tier: str
    category: str


class ApprovalBindingGate:
    """One gate instance = one versioned fixture policy + mock sink."""

    def __init__(
        self,
        *,
        executor: Callable[[ProposedAction], Any],
        prompt_sink: Callable[[dict], Any],
        policy_revision: str = POLICY_REVISION,
        emergency_stop: bool = False,
        ttl_seconds: float = 300.0,
        clock: Callable[[], float] = time.time,
    ):
        if not isinstance(policy_revision, str) or not policy_revision.strip():
            raise ValueError("policy_revision must be non-blank")
        if not isinstance(emergency_stop, bool):
            raise ValueError("emergency_stop must be bool")
        self._executor = executor
        self._prompt_sink = prompt_sink
        self.policy_revision = policy_revision.strip()
        self.emergency_stop = emergency_stop  # recorded only, never modified
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)):
            raise ValueError("ttl_seconds must be finite positive")
        try:
            import math
            if not math.isfinite(float(ttl_seconds)) or ttl_seconds <= 0:
                raise ValueError("ttl_seconds must be finite positive")
        except OverflowError:
            raise ValueError("ttl_seconds must be finite positive")
        self._ttl = ttl_seconds
        self._clock = clock
        self._pending: dict[str, _Pending] = {}
        self._executed: dict[str, Receipt] = {}
        self._prompted: set[str] = set()

    # -- internals -----------------------------------------------------
    def _receipt(self, action, status, tier, category, prompt, executions, reason=""):
        return Receipt(
            action_id=action.action_id, status=status, tier=tier, category=category,
            policy_revision=self.policy_revision, emergency_stop=self.emergency_stop,
            prompt_emitted=prompt, executions=executions,
            fingerprint=action.fingerprint(), reason=reason,
        )

    def _now(self) -> float:
        value = self._clock()
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or not math.isfinite(float(value)):
            raise ValueError("clock must return a finite number")
        return float(value)

    def _execute_once(self, action, status, tier, category, prompt, reason=""):
        # Mark attempt before executor so a raising executor is never retried.
        receipt = self._receipt(action, status, tier, category, prompt, 1, reason)
        self._executed[action.action_id] = receipt
        self._pending.pop(action.action_id, None)
        try:
            self._executor(action)
        except Exception as exc:
            failed = self._receipt(action, "execution_failed", tier, category,
                                   prompt, 1, f"executor failed: {type(exc).__name__}")
            self._executed[action.action_id] = failed
            return failed
        return receipt

    # -- entry point ---------------------------------------------------
    def submit(self, action: ProposedAction) -> Receipt:
        """Classify, then auto-approve once or emit one mock prompt."""
        action.fingerprint()
        if action.action_id in self._executed:
            prior = self._executed[action.action_id]
            return self._receipt(action, "duplicate", prior.tier, prior.category,
                                  False, 0, "already executed once; replay is a no-op")
        if action.action_id in self._pending:
            p = self._pending[action.action_id]
            return self._receipt(action, "pending_prompt", p.tier, p.category,
                                  False, 0, "already prompted once; awaiting approval")

        classification = classify_approval(
            agent_name=action.agent_name, action=action.action,
            risk_level=action.risk_level, details=action.details,
        )
        attributable = bool(action.action_id and action.action_id.strip()) and bool(
            classification.category)
        if (classification.tier is ApprovalTier.AUTO_APPROVE and attributable
                and not self.emergency_stop):
            return self._execute_once(
                action, "auto_approved_executed",
                classification.tier.value, classification.category, False,
                classification.reason)

        reason = classification.reason
        if self.emergency_stop and classification.tier is ApprovalTier.AUTO_APPROVE:
            reason = "emergency-stop recorded active; auto-approve withheld, owner decides"
        elif not attributable:
            reason = "missing/ambiguous classification or action ID; cannot auto-approve"
        self._pending[action.action_id] = _Pending(
            action=action, fingerprint=action.fingerprint(),
            expires_at=self._now() + self._ttl,
            tier=classification.tier.value, category=classification.category)
        if action.action_id not in self._prompted:
            try:
                self._prompt_sink({
                "action_id": action.action_id, "action": action.action,
                "target": action.target, "category": classification.category,
                "policy_revision": self.policy_revision,
                "emergency_stop": self.emergency_stop,
                })
            except Exception as exc:
                self._pending.pop(action.action_id, None)
                return self._receipt(action, "prompt_failed", classification.tier.value,
                                      classification.category, False, 0,
                                      f"prompt sink failed: {type(exc).__name__}")
            self._prompted.add(action.action_id)
            return self._receipt(action, "pending_prompt", classification.tier.value,
                                  classification.category, True, 0, reason)
        return self._receipt(action, "pending_prompt", classification.tier.value,
                              classification.category, False, 0, reason)

    def approve(self, presented: ProposedAction) -> Receipt:
        """Approve the exact proposed action; anything else runs zero times."""
        presented.fingerprint()
        if presented.action_id in self._executed:
            prior = self._executed[presented.action_id]
            return self._receipt(presented, "duplicate", prior.tier, prior.category,
                                  False, 0, "already executed once; replay is a no-op")
        pending = self._pending.get(presented.action_id)
        if pending is None:
            return self._receipt(presented, "denied", ApprovalTier.OWNER_PROMPT.value,
                                  "no_pending_approval", False, 0,
                                  "no pending approval for this action ID")
        if self._now() >= pending.expires_at:
            self._pending.pop(presented.action_id, None)
            return self._receipt(presented, "expired", pending.tier, pending.category,
                                  False, 0, "approval request expired unanswered")
        if presented.fingerprint() != pending.fingerprint:
            return self._receipt(presented, "denied", pending.tier, pending.category,
                                  False, 0,
                                  "presented action does not match the exact proposed action")
        return self._execute_once(presented, "approved_executed",
                                  pending.tier, pending.category, False,
                                  "matching approval for exact proposed action")
