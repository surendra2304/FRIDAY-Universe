"""UTP-050: clarify a same-name CRM reschedule before writing.

Name-only requests matching more than one lead in the tenant return
clarification_required with candidate IDs and perform zero writes.
A clarified request (explicit lead_id + new time) performs exactly
one update; replaying the same request_id is a duplicate with no
additional write. Unknown names stay unresolved. Tenant-scoped:
leads in other tenants are never candidates or touched.
"""
from __future__ import annotations

from typing import Any


class CrmRescheduleStore:
    def __init__(self) -> None:
        self._leads: dict[tuple[str, str], dict[str, Any]] = {}
        self._processed: dict[str, dict[str, Any]] = {}
        self.write_count = 0

    def add_lead(self, tenant_id: str, lead_id: str, name: str,
                 follow_up_at: str) -> None:
        self._leads[(tenant_id, lead_id)] = {
            "tenant_id": tenant_id, "lead_id": lead_id, "name": name,
            "follow_up_at": follow_up_at}

    def get_lead(self, tenant_id: str, lead_id: str) -> dict[str, Any] | None:
        lead = self._leads.get((tenant_id, lead_id))
        return dict(lead) if lead else None

    def request_reschedule(self, *, tenant_id: str, name: str,
                           new_time: str, request_id: str,
                           lead_id: str | None = None) -> dict[str, Any]:
        if request_id in self._processed:
            prior = self._processed[request_id]
            return {**prior, "status": "duplicate"}
        candidates = [lead for (tid, _), lead in self._leads.items()
                      if tid == tenant_id and lead["name"].strip() == name.strip() if isinstance(name,str) else False]
        if lead_id is None:
            if len(candidates) > 1:
                return {"status": "clarification_required",
                        "candidate_lead_ids": sorted(
                            c["lead_id"] for c in candidates),
                        "writes": 0}
            if not candidates:
                return {"status": "unresolved", "writes": 0}
            lead_id = candidates[0]["lead_id"]
        lead = self._leads.get((tenant_id, lead_id))
        if lead is None or not (isinstance(name,str) and lead["name"].strip()==name.strip()):
            return {"status": "unresolved", "writes": 0}
        lead["follow_up_at"] = new_time
        self.write_count += 1
        result = {"status": "updated", "lead_id": lead_id,
                  "follow_up_at": new_time, "writes": 1}
        self._processed[request_id] = result
        return dict(result)
