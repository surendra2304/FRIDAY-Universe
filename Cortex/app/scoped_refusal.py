"""UTP-124: scoped refusal with one attributable audit event.

A denied fixture produces a typed refusal and exactly one correlated
logical denial receipt in the audit output, and executes zero times.
An allowed no-op executes once under the expected identity. Audit
output retains the refusal reason without any credential marker.
Replay of the same denial does not duplicate the audit event.
"""

from __future__ import annotations

import hashlib
import unicodedata
from typing import Any, Callable, Iterable

MAX_REASON_CHARS = 512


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
        marker = credential_marker if type(credential_marker) is str and credential_marker else None

        def redact(value):
            if value is None:
                return None
            if marker:
                value = value.replace(marker, "[redacted]")
            return value

        clean_identity = redact(_clean(identity))
        clean_request = redact(_clean(request_id))
        raw_reason = reason if type(reason) is str else ""
        safe_reason = redact(raw_reason.strip()) or "refused"
        safe_reason = "".join(
            ch for ch in safe_reason
            if unicodedata.category(ch)[0] != "C"
        )[:MAX_REASON_CHARS]
        if clean_identity is None or clean_identity not in self.__allowed:
            correlation = hashlib.sha256(
                f"{clean_request}:{clean_identity}:{safe_reason}".encode(
                    "utf-8", "replace")
            ).hexdigest()[:16]
            event = {
                "event_type": "logical_denial",
                "correlation_id": correlation,
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
            }
            if not any(e["correlation_id"] == correlation
                       for e in self.__audit_events):
                self.__audit_events.append(event)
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
