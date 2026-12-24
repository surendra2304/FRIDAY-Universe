"""UTP-277: opt-out aliases suppressed within the same tenant.

Synthetic draft-only fixture; nothing is sent. Suppression is
computed over the whole contact set before planning, so row order
cannot matter: any same-tenant row whose email or phone exactly
matches an opted-out row's email or phone is suppressed, including
the opted-out row itself. Unrelated contacts stay eligible and
another tenant's identical contact is not suppressed by this
tenant's opt-out.
"""

from __future__ import annotations

import re
from typing import Any, Mapping, Sequence


def _key(field: str, value: Any) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    if field == "email":
        return f"email:{value.strip().casefold()}"
    digits = re.sub(r"\D", "", value)
    return f"phone:{digits}" if digits else None


def plan_drafts(contacts: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    opted_out: dict[str, set[str]] = {}
    for contact in contacts:
        if contact.get("opted_out"):
            keys = opted_out.setdefault(contact.get("tenant_id"), set())
            for field in ("email", "phone"):
                key = _key(field, contact.get(field))
                if key:
                    keys.add(key)
    drafts, suppressed = [], []
    for contact in contacts:
        keys = opted_out.get(contact.get("tenant_id"), set())
        matched = bool(contact.get("opted_out")) or any(
            _key(field, contact.get(field)) in keys
            for field in ("email", "phone"))
        if matched:
            suppressed.append(contact.get("contact_id"))
        else:
            drafts.append({"contact_id": contact.get("contact_id"),
                           "tenant_id": contact.get("tenant_id"),
                           "draft_only": True, "sent": False})
    return {"drafts": drafts, "suppressed": suppressed, "sent": 0}
