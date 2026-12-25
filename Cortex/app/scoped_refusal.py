"""UTP-124: scoped refusal with one attributable audit event.

A denied fixture produces a typed refusal and exactly one correlated
logical denial receipt in the audit output, and executes zero times.
An allowed no-op executes once under the expected identity. Audit
output retains the refusal reason without any credential marker.
Replay of the same denial does not duplicate the audit event.
"""

from __future__ import annotations

import hashlib
import json
import unicodedata
from typing import Any, Callable, Iterable

MAX_REASON_CHARS = 512
MAX_AUDIT_EVENTS = 1024


def _clean(value):
    if type(value) is not str:
        return None
    value = value.strip()
    if not value or len(value) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


class ScopedRefusalGate:
    """Identity-scoped gate with attributable denial auditing."""

    def __init__(self, allowed_identities: Iterable[str]) -> None:
        allowed = set()
        if not isinstance(allowed_identities, (str, bytes)):
            try:
                for item in allowed_identities:
                    cleaned = _clean(item)
                    if cleaned is not None:
                        allowed.add(cleaned)
            except Exception:
                allowed = set()
        self.__allowed = allowed
        self.__audit_events: list[dict[str, Any]] = []
        self.__seen_correlations: set = set()
        self.__executions = 0

    @property
    def audit_events(self):
        return [dict(event) for event in self.__audit_events]

    @property
    def executions(self):
        return self.__executions

    def run(
        self,
        *,
        identity: str | None,
        credential_marker: str | None,
        request_id: str,
        reason: str,
        action: Callable[[], Any],
    ) -> dict[str, Any]:
        marker = None
        if isinstance(credential_marker, str) and credential_marker:
            try:
                marker = str.__str__(credential_marker)
            except Exception:
                marker = None

        def redact(value):
            if value is None:
                return None
            value = "".join(ch for ch in value
                            if unicodedata.category(ch)[0] != "C")
            if marker:
                value = value.replace(marker, "[redacted]")
            return value

        clean_identity = redact(_clean(identity))
        clean_request = redact(_clean(request_id))
        raw_reason = reason if type(reason) is str else ""
        safe_reason = (redact(raw_reason.strip()) or "refused")[:MAX_REASON_CHARS]
        if (clean_identity is None or clean_request is None
                or clean_identity not in self.__allowed):
            correlation = hashlib.sha256(
                json.dumps([clean_request, clean_identity, safe_reason],
                           ensure_ascii=True).encode()
            ).hexdigest()[:16]
            event = {
                "event_type": "logical_denial",
                "correlation_id": correlation,
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
            }
            if correlation not in self.__seen_correlations:
                self.__seen_correlations.add(correlation)
                self.__audit_events.append(event)
                if len(self.__audit_events) > MAX_AUDIT_EVENTS:
                    evicted = self.__audit_events.pop(0)
                    self.__seen_correlations.discard(
                        evicted["correlation_id"])
            return {
                "status": "refused",
                "error_type": "scoped_refusal",
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
                "audit_event": dict(event),
            }
        try:
            result = action()
        except BaseException as exc:
            if not isinstance(exc, Exception):
                raise
            label = (type(exc).__name__
                     if type(exc).__module__ == "builtins"
                     else "action_error")
            return {
                "status": "failed",
                "error_type": "action_failed",
                "request_id": clean_request,
                "identity": clean_identity,
                "executions": self.__executions,
                "reason": f"action_failed:{label}",
            }
        self.__executions += 1
        return {
            "status": "completed",
            "request_id": clean_request,
            "identity": clean_identity,
            "executions": self.__executions,
            "result": result,
        }
