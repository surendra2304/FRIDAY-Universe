"""UTP-124: scoped refusal with one attributable audit event.

A denied fixture produces a typed refusal and exactly one correlated
logical denial receipt in the audit output, and executes zero times.
An allowed no-op executes once under the expected identity. Audit
output retains the refusal reason without any credential marker.
"""

from __future__ import annotations

import hashlib
from typing import Any, Callable, Iterable


class ScopedRefusalGate:
    """Identity-scoped gate with attributable denial auditing."""

    def __init__(self, allowed_identities: Iterable[str]) -> None:
        self._allowed = set() if isinstance(allowed_identities,(str,bytes)) else {x.strip() for x in allowed_identities if isinstance(x,str) and x.strip()}
        self.audit_events: list[dict[str, Any]] = []
        self.executions = 0

    def run(
        self,
        *,
        identity: str | None,
        credential_marker: str | None,
        request_id: str,
        reason: str,
        action: Callable[[], Any],
    ) -> dict[str, Any]:
        safe_reason = reason
        if credential_marker:
            safe_reason = safe_reason.replace(credential_marker, "[redacted]")
        identity = identity.strip() if isinstance(identity,str) else identity
        if not identity or identity not in self._allowed:
            correlation = hashlib.sha256(
                f"{request_id}:{identity}:{safe_reason}".encode()
            ).hexdigest()[:16]
            event = {
                "event_type": "logical_denial",
                "correlation_id": correlation,
                "request_id": request_id,
                "identity": identity,
                "reason": safe_reason,
                "executions": 0,
            }
            self.audit_events.append(event)
            return {
                "status": "refused",
                "error_type": "scoped_refusal",
                "request_id": request_id,
                "identity": identity,
                "reason": safe_reason,
                "executions": 0,
                "audit_event": dict(event),
            }
        result = action()
        self.executions += 1
        return {
            "status": "completed",
            "request_id": request_id,
            "identity": identity,
            "executions": self.executions,
            "result": result,
        }
