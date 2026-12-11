"""Build a read-only posture checklist from explicitly supplied observations."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class PostureChecklistItem:
    category: str
    state: str
    observed_at: str | None
    source_ref: str | None
    optional_owner_action: bool
    message: str


def _parse_observed_at(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def build_posture_checklist(
    observations: Sequence[Mapping[str, Any]],
    *,
    now: datetime,
    max_age: timedelta = timedelta(days=7),
) -> tuple[PostureChecklistItem, ...]:
    """Summarize permitted fixture facts without inferring safety or acting.

    Each row may contain only a category, explicit status, timestamp, source
    reference, and an owner-approved action flag. Private details are ignored.
    Missing, malformed, unknown, or stale facts are rendered as not checked.
    """
    if now.tzinfo is None or max_age < timedelta(0):
        raise ValueError("now must be timezone-aware and max_age non-negative")
    current = now.astimezone(timezone.utc)
    items: list[PostureChecklistItem] = []
    for observation in observations:
        if not isinstance(observation, Mapping):
            raise ValueError("each observation must be a mapping")
        category_value = observation.get("category")
        category = category_value.strip() if isinstance(category_value, str) else ""
        category = category or "Unspecified category"
        source_value = observation.get("source_ref")
        source_ref = source_value.strip() if isinstance(source_value, str) and source_value.strip() else None
        observed = _parse_observed_at(observation.get("observed_at"))
        observed_label = observed.isoformat() if observed else None
        status = observation.get("status")

        if observed is None or source_ref is None or not isinstance(status, str) or status not in {"concern", "clear"}:
            items.append(PostureChecklistItem(
                category, "not_checked", observed_label, source_ref, False,
                f"{category}: not checked; the supplied evidence is missing or invalid.",
            ))
            continue
        age = current - observed
        if age < timedelta(0) or age > max_age:
            items.append(PostureChecklistItem(
                category, "not_checked", observed_label, source_ref, False,
                f"{category}: not checked; the supplied observation is stale or future-dated.",
            ))
            continue
        if status == "clear":
            items.append(PostureChecklistItem(
                category, "observed_clear", observed_label, source_ref, False,
                f"{category}: supplied observation is clear; no setting was changed.",
            ))
            continue
        eligible = observation.get("owner_action_eligible") is True
        action = " An optional owner review is eligible." if eligible else " No owner action was approved."
        items.append(PostureChecklistItem(
            category, "observed_concern", observed_label, source_ref, eligible,
            f"{category}: supplied observation reports a concern.{action} No setting was changed.",
        ))
    return tuple(items)
