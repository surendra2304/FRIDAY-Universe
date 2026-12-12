"""Classify status evidence without treating endpoint health as task success."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Mapping


@dataclass(frozen=True)
class ReadinessClaim:
    grade: str
    reason: str | None = None
    task_id: str | None = None
    receipt_id: str | None = None
    revision: str | None = None
    timestamp: str | None = None


_HEALTHY = {"ONLINE", "HEALTHY", "AVAILABLE", "RUNNING", "REACHABLE", "HEALTH_ENDPOINT_OK"}
_DEGRADED = {"DEGRADED", "UNAVAILABLE", "UNREACHABLE", "OFFLINE", "ERROR"}


def _nonempty(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _valid_timestamp(value: Any) -> str | None:
    text = _nonempty(value)
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.isoformat()


def classify_readiness_evidence(
    status: Any,
    *,
    reason: Any = None,
    behavioral_receipt: Mapping[str, Any] | None = None,
) -> ReadinessClaim:
    """Return one conservative evidence grade from supplied local facts.

    A behavioral journey is verified only when its receipt carries a task ID,
    receipt ID, revision, and timezone-aware timestamp. Health statuses alone
    can establish reachability, never task completion.
    """
    normalized = status.strip().upper() if isinstance(status, str) else ""
    if normalized in _DEGRADED:
        return ReadinessClaim("degraded", reason=_nonempty(reason) or "degradation reason not supplied")

    if isinstance(behavioral_receipt, Mapping):
        task_id = _nonempty(behavioral_receipt.get("task_id"))
        receipt_id = _nonempty(behavioral_receipt.get("receipt_id"))
        revision = _nonempty(behavioral_receipt.get("revision"))
        timestamp = _valid_timestamp(behavioral_receipt.get("timestamp"))
        if task_id and receipt_id and revision and timestamp:
            return ReadinessClaim(
                "journey_verified", task_id=task_id, receipt_id=receipt_id,
                revision=revision, timestamp=timestamp,
            )

    if normalized in _HEALTHY:
        return ReadinessClaim("reachable_only", reason="health evidence does not verify a behavioral journey")
    return ReadinessClaim("unverified", reason="status evidence is missing or unknown")


def readiness_claim_dict(claim: ReadinessClaim) -> dict[str, Any]:
    """Return the bounded export representation used by status reports."""
    return asdict(claim)
