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
MAX_SEEN_CORRELATIONS = 8192


def _clean(value):
    if type(value) is not str:
        return None
    if value != value.strip():
        return None
    value = value.strip()
    if not value or len(value) > 512 or not value.isascii():
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


class ScopedRefusalGate:
    """Identity-scoped gate with attributable denial auditing."""

    def __init__(self, allowed_identities: Iterable[str]) -> None:
        allowed = set()
        if type(allowed_identities) in (list, tuple, set, frozenset) and len(allowed_identities) <= 10000:
            try:
                for item in allowed_identities:
                    cleaned = _clean(item)
                    if cleaned is not None:
                        allowed.add(cleaned)
            except Exception:
                allowed = set()
        self.__allowed = allowed
        self.__audit_events: list[dict[str, Any]] = []
        self.__seen_correlations: dict = {}  # ordered set, FIFO cap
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
                raw_marker = str.__str__(credential_marker)
                # Normalize the marker the same way values are cleaned:
                # strip controls and padding so variants still match.
                marker = "".join(
                    ch for ch in raw_marker
                    if unicodedata.category(ch)[0] != "C").strip() or None
            except Exception:
                marker = None

        def fold(text):
            # Per-character fold with an index map back to the
            # original, so length-changing folds (ß -> ss) and
            # combining marks (NFD) cannot misalign the redaction.
            shadow_chars, index_map = [], []
            for i, ch in enumerate(text):
                if unicodedata.category(ch)[0] == "C":
                    continue
                decomposed = unicodedata.normalize("NFKD", ch)
                for part in decomposed:
                    if unicodedata.category(part) == "Mn":
                        continue
                    if "\uff01" <= part <= "\uff5e":
                        part = chr(ord(part) - 0xFEE0)
                    for folded in part.casefold():
                        shadow_chars.append(folded)
                        index_map.append(i)
            return "".join(shadow_chars), index_map

        def redact(value):
            if value is None:
                return None
            value = "".join(ch for ch in value
                            if unicodedata.category(ch)[0] != "C")
            if marker:
                shadow, index_map = fold(value)
                needle, _ = fold(marker)
                if needle:
                    spans, start = [], 0
                    while True:
                        j = shadow.find(needle, start)
                        if j < 0:
                            break
                        spans.append((index_map[j],
                                      index_map[j + len(needle) - 1] + 1))
                        start = j + len(needle)
                    out, pos = [], 0
                    for lo, hi in spans:
                        if lo < pos:
                            continue
                        out.append(value[pos:lo])
                        out.append("[redacted]")
                        pos = hi
                    out.append(value[pos:])
                    value = "".join(out)
            return value

        raw_identity = _clean(identity)
        raw_request = _clean(request_id)
        clean_identity = redact(raw_identity)
        clean_request = redact(raw_request)
        # Pre-truncate before redaction: huge reasons are bounded work.
        raw_reason = (reason[:4096] if type(reason) is str else "")
        safe_reason = (redact(raw_reason.strip()) or "refused")[:MAX_REASON_CHARS]
        # Authorization checks the unredacted identity; redaction is
        # display-only and can never grant access.
        if (raw_identity is None or clean_request is None
                or raw_identity not in self.__allowed):
            # Correlation hashes the unredacted cleaned values, so
            # distinct identities that redact alike stay distinct.
            correlation = hashlib.sha256(
                json.dumps([raw_request, raw_identity,
                            raw_reason.strip()],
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
                self.__seen_correlations[correlation] = None
                # Bounded retention (FIFO): replay of a correlation
                # evicted beyond this cap may re-audit; stated bound.
                while len(self.__seen_correlations) > MAX_SEEN_CORRELATIONS:
                    self.__seen_correlations.pop(next(iter(self.__seen_correlations)))
                self.__audit_events.append(event)
                if len(self.__audit_events) > MAX_AUDIT_EVENTS:
                    # Evict the event body only; the correlation hash
                    # is retained so replay stays exactly-one.
                    self.__audit_events.pop(0)
            return {
                "status": "refused",
                "error_type": "scoped_refusal",
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
                "audit_event": dict(event),
            }
        own_base = self.__executions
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
            # Own completion count, not inflated by reentrant runs.
            "executions": own_base + 1,
            "result": result,
        }
