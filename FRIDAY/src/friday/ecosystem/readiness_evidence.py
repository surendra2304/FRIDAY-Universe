"""Classify status evidence without treating endpoint health as task success."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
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
    if parsed.tzinfo is None or parsed > datetime.now(timezone.utc):
        return None
    return parsed.isoformat()


def classify_readiness_evidence(
    status: Any,
    *,
    reason: Any = None,
    behavioral_receipt: Mapping[str, Any] | None = None,
) -> ReadinessClaim:
    """Return one conservative evidence grade from supplied local facts.

    Registry-provided metadata can report a receipt reference, not verify a
    behavioral journey. Verification must come from a trusted receipt store
    that binds a passing outcome to the agent, task and candidate revision.
    """
    normalized = status.strip().upper() if isinstance(status, str) else ""
    if normalized in _DEGRADED:
        return ReadinessClaim("degraded", reason=_nonempty(reason) or "degradation reason not supplied")

    if isinstance(behavioral_receipt, Mapping):
        task_id = _nonempty(behavioral_receipt.get("task_id"))
        receipt_id = _nonempty(behavioral_receipt.get("receipt_id"))
        revision = _nonempty(behavioral_receipt.get("revision"))
        timestamp = _valid_timestamp(behavioral_receipt.get("timestamp"))
        outcome = _nonempty(behavioral_receipt.get("status"))
        if task_id and receipt_id and revision and timestamp and (
            outcome is None or outcome.lower() in {"pass", "passed", "success", "completed"}
        ):
            return ReadinessClaim(
                "receipt_reported", reason="receipt metadata has not been verified",
                task_id=task_id, receipt_id=receipt_id, revision=revision, timestamp=timestamp,
            )

    if normalized in _HEALTHY:
        return ReadinessClaim("reachable_only", reason="health evidence does not verify a behavioral journey")
    return ReadinessClaim("unverified", reason="status evidence is missing or unknown")


def readiness_claim_dict(claim: ReadinessClaim) -> dict[str, Any]:
    """Return the bounded export representation used by status reports."""
    return asdict(claim)
