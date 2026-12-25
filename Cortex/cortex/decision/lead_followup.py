"""UTP-009: tenant-scoped lead follow-up, exactly once.

Offline fixture only; no real CRM accounts or messages. Creating a
lead and scheduling its follow-up is idempotent per (tenant,
event_id): replaying the same event yields exactly one follow-up,
read back only by the intended tenant. An unrelated tenant sees no
lead and no follow-up. A spoken name matching two fixture leads
changes nothing until clarification. Whitespace-only identifiers
and non-finite/huge-integer schedule times are rejected typed.
"""

from __future__ import annotations

import math
from typing import Any


def _clean(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return ""
    return value.strip()


def _valid_time(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value)) and 0 <= value <= 4102444800
    except OverflowError:
        return False


class LeadFollowupStore:
    """Tenant-isolated synthetic leads and follow-ups."""

    def __init__(self) -> None:
        self._leads: dict[str, dict[str, dict]] = {}
        self._followups: dict[tuple[str, str], dict] = {}

    def create_lead(self, *, tenant_id: Any, lead_id: Any,
                    spoken_name: Any) -> dict:
        tenant, lead, name = _clean(tenant_id), _clean(lead_id), \
            _clean(spoken_name)
        if not (tenant and lead and name):
            return {"status": "invalid_request", "complete": False}
        leads = self._leads.setdefault(tenant, {})
        if lead in leads and leads[lead]["spoken_name"].casefold() != name.casefold():
            return {"status": "conflict", "complete": False}
        leads.setdefault(lead, {"lead_id": lead, "spoken_name": name})
        return {"status": "created", "complete": True,
                "tenant_id": tenant, "lead_id": lead}

    def schedule_followup(self, *, tenant_id: Any, event_id: Any,
                          spoken_name: Any = None, lead_id: Any = None,
                          due_at: Any = None) -> dict:
        tenant, event = _clean(tenant_id), _clean(event_id)
        if not (tenant and event) or not _valid_time(due_at):
            return {"status": "invalid_request", "complete": False}
        key = (tenant, event)
        if key in self._followups:
            return {**self._followups[key], "replayed": True}
        leads = self._leads.get(tenant, {})
        lead = _clean(lead_id)
        if lead:
            if lead not in leads:
                return {"status": "lead_not_found", "complete": False}
        else:
            name = _clean(spoken_name)
            if not name:
                return {"status": "invalid_request", "complete": False}
            matches = [lid for lid, rec in leads.items()
                       if rec["spoken_name"].casefold() == name.casefold()]
            if len(matches) > 1:
                return {"status": "clarification_required",
                        "complete": False, "matches": len(matches)}
            if not matches:
                return {"status": "lead_not_found", "complete": False}
            lead = matches[0]
        record = {"status": "scheduled", "complete": True,
                  "tenant_id": tenant, "event_id": event,
                  "lead_id": lead, "due_at": due_at, "replayed": False}
        self._followups[key] = record
        return dict(record)

    def read_back(self, *, tenant_id: Any) -> dict:
        tenant = _clean(tenant_id)
        if not tenant:
            return {"status": "invalid_request", "leads": [],
                    "followups": []}
        return {"status": "ok",
                "leads": sorted(self._leads.get(tenant, {})),
                "followups": [dict(rec) for (t, _), rec
                              in sorted(self._followups.items())
                              if t == tenant]}
