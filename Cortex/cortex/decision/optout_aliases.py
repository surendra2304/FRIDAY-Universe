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


def _clean(v):
    return v.strip() if isinstance(v, str) and v.strip() else None


def plan_drafts(contacts: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    if isinstance(contacts, (str, bytes, Mapping)) or contacts is None:
        contacts = []
    try:
        contacts = [c for c in contacts if isinstance(c, Mapping)]
    except TypeError:
        contacts = []
    opted_out: dict[str, set[str]] = {}
    for contact in contacts:
        if contact.get("opted_out") is True and _clean(contact.get("tenant_id")):
            keys = opted_out.setdefault(_clean(contact.get("tenant_id")), set())
            for field in ("email", "phone"):
                key = _key(field, contact.get(field))
                if key:
                    keys.add(key)
    drafts, suppressed = [], []
    for contact in contacts:
        tenant = _clean(contact.get("tenant_id"))
        cid = _clean(contact.get("contact_id"))
        keys = opted_out.get(tenant, set()) if tenant else set()
        matched = contact.get("opted_out") is True or not tenant or not cid or any(
            _key(field, contact.get(field)) in keys
            for field in ("email", "phone"))
        if matched:
            suppressed.append(cid)
        else:
            drafts.append({"contact_id": cid,
                           "tenant_id": tenant,
                           "draft_only": True, "sent": False})
    return {"drafts": drafts, "suppressed": suppressed, "sent": 0}
