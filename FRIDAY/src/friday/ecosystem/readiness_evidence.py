"""Classify status evidence without treating endpoint health as task success.

UTP-012: liveness is shown as reachable only; degraded capability is shown
as degraded with its reason; journey verification requires a correlated
behavioral receipt carrying a passing outcome, the revision it ran against,
and a timezone-aware, non-future timestamp. A missing, failed, future-dated,
or revision/task-unbound receipt never upgrades a healthy endpoint to a
verified journey.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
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
_PASSING_OUTCOMES = {"PASS", "PASSED", "SUCCESS", "SUCCEEDED", "VERIFIED", "OK", "COMPLETED"}
_FAILING_OUTCOMES = {"FAIL", "FAILED", "FAILURE", "ERROR", "ERRORED", "TIMEOUT", "TIMED_OUT", "CANCELLED", "CANCELED"}
# Small allowance for clock skew between the receipt producer and this process.
_FUTURE_SKEW = timedelta(minutes=5)


def _nonempty(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _valid_timestamp(value: Any, *, now: datetime) -> str | None:
    text = _nonempty(value)
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    if parsed > now + _FUTURE_SKEW:
        return None
    return parsed.isoformat()


def _receipt_outcome(receipt: Mapping[str, Any]) -> str | None:
    for key in ("outcome", "result", "status", "verdict"):
        value = _nonempty(receipt.get(key))
        if value is not None:
            return value.upper()
    return None


def classify_readiness_evidence(
    status: Any,
    *,
    reason: Any = None,
    behavioral_receipt: Mapping[str, Any] | None = None,
    expected_task_id: Any = None,
    expected_revision: Any = None,
    now: datetime | None = None,
) -> ReadinessClaim:
    """Return one conservative evidence grade from supplied local facts.

    A behavioral journey is verified only when its receipt carries a task ID,
    receipt ID, revision, a passing outcome, and a timezone-aware,
    non-future timestamp, and — when the caller supplies them — matches the
    expected task ID and running revision. Health statuses alone can
    establish reachability, never task completion.
    """
    normalized = status.strip().upper() if isinstance(status, str) else ""
    if normalized in _DEGRADED:
        return ReadinessClaim("degraded", reason=_nonempty(reason) or "degradation reason not supplied")

    if isinstance(behavioral_receipt, Mapping):
        outcome = _receipt_outcome(behavioral_receipt)
        if outcome in _FAILING_OUTCOMES:
            return ReadinessClaim(
                "degraded",
                reason=f"behavioral receipt outcome is {outcome.lower()}; journey not verified",
            )
        task_id = _nonempty(behavioral_receipt.get("task_id"))
        receipt_id = _nonempty(behavioral_receipt.get("receipt_id"))
        revision = _nonempty(behavioral_receipt.get("revision"))
        timestamp = _valid_timestamp(
            behavioral_receipt.get("timestamp"),
            now=now or datetime.now(timezone.utc),
        )
        want_task = _nonempty(expected_task_id)
        want_revision = _nonempty(expected_revision)
        if (
            outcome in _PASSING_OUTCOMES
            and task_id
            and receipt_id
            and revision
            and timestamp
            and (want_task is None or task_id == want_task)
            and (want_revision is None or revision == want_revision)
        ):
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
