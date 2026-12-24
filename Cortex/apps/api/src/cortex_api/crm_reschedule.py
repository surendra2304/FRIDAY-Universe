"""UTP-050 — clarify a same-name CRM reschedule before writing.

Gap on main: Cortex CRM has lead scoring / follow-up suggestions, but no
reschedule surface that resolves a lead by shared name. A name-only request
against two same-name leads in one tenant must not guess: it returns a
clarification receipt with zero writes. Only a clarified request (explicit
lead_id among the same-name candidates, tenant-scoped) performs exactly one
follow-up update, and replaying the same request_id performs no additional
update. An ambiguous or lost clarification stays unresolved: the ambiguous
attempt does not consume the request_id, so the clarified retry may reuse
it, and a replay with different parameters is a typed conflict, never a
second write.

Pure stdlib, in-memory store: no real calendar or customer action.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


def _norm_name(name: str) -> str:
    return " ".join(str(name).split()).casefold()


@dataclass
class LeadFollowUp:
    tenant_id: str
    lead_id: str
    name: str
    follow_up_at: datetime


@dataclass
class RescheduleReceipt:
    status: str  # clarification_required | updated | not_found | conflict | invalid
    request_id: str
    tenant_id: str
    writes: int = 0
    lead_id: str | None = None
    new_time: datetime | None = None
    candidate_lead_ids: list[str] = field(default_factory=list)
    reason: str = ""


class CrmRescheduleService:
    """Tenant-scoped follow-up reschedule with clarify-before-write."""

    def __init__(self, records: list[LeadFollowUp] | None = None) -> None:
        self._records: dict[tuple[str, str], LeadFollowUp] = {}
        for rec in records or []:
            self.add(rec)
        self.write_log: list[dict] = []
        # (tenant_id, request_id) -> (fingerprint, receipt) for completed writes
        self._completed: dict[tuple[str, str], tuple[tuple, RescheduleReceipt]] = {}

    def add(self, rec: LeadFollowUp) -> None:
        if not rec.tenant_id or not rec.lead_id or not _norm_name(rec.name):
            raise ValueError("tenant_id, lead_id and name are required")
        key = (rec.tenant_id, rec.lead_id)
        if key in self._records:
            raise ValueError(f"duplicate lead {rec.lead_id!r} in tenant {rec.tenant_id!r}")
        self._records[key] = rec

    def get(self, tenant_id: str, lead_id: str) -> LeadFollowUp | None:
        return self._records.get((tenant_id, lead_id))

    def request_reschedule(
        self,
        *,
        tenant_id: str,
        name: str,
        new_time: datetime,
        request_id: str,
        lead_id: str | None = None,
    ) -> RescheduleReceipt:
        if not tenant_id or not str(tenant_id).strip():
            return RescheduleReceipt("invalid", request_id, tenant_id, reason="tenant_id required")
        if not request_id or not str(request_id).strip():
            return RescheduleReceipt("invalid", request_id, tenant_id, reason="request_id required")
        if not _norm_name(name or ""):
            return RescheduleReceipt("invalid", request_id, tenant_id, reason="name required")
        if not isinstance(new_time, datetime) or new_time.tzinfo is None:
            return RescheduleReceipt(
                "invalid", request_id, tenant_id, reason="new_time must be timezone-aware"
            )

        fingerprint = (_norm_name(name), lead_id, new_time.isoformat())
        prior = self._completed.get((tenant_id, request_id))
        if prior is not None:
            prior_fp, prior_receipt = prior
            if prior_fp == fingerprint:
                # Replay of a completed request: same receipt, no new write.
                return RescheduleReceipt(
                    status=prior_receipt.status,
                    request_id=request_id,
                    tenant_id=tenant_id,
                    writes=0,
                    lead_id=prior_receipt.lead_id,
                    new_time=prior_receipt.new_time,
                    reason="replay: already applied, no additional update",
                )
            return RescheduleReceipt(
                "conflict",
                request_id,
                tenant_id,
                reason="request_id already completed with different parameters",
            )

        matches = [
            rec
            for rec in self._records.values()
            if rec.tenant_id == tenant_id and _norm_name(rec.name) == _norm_name(name)
        ]
        if not matches:
            return RescheduleReceipt("not_found", request_id, tenant_id, reason="no lead with that name in tenant")

        if lead_id is None:
            if len(matches) > 1:
                # Ambiguous: clarify first, zero writes, request_id not consumed.
                return RescheduleReceipt(
                    "clarification_required",
                    request_id,
                    tenant_id,
                    candidate_lead_ids=sorted(rec.lead_id for rec in matches),
                    reason="multiple leads share this name; specify lead_id",
                )
            target = matches[0]
        else:
            target = next((rec for rec in matches if rec.lead_id == lead_id), None)
            if target is None:
                return RescheduleReceipt(
                    "clarification_required",
                    request_id,
                    tenant_id,
                    candidate_lead_ids=sorted(rec.lead_id for rec in matches),
                    reason="lead_id is not a same-name candidate in this tenant",
                )

        old_time = target.follow_up_at
        target.follow_up_at = new_time
        self.write_log.append(
            {
                "tenant_id": tenant_id,
                "lead_id": target.lead_id,
                "request_id": request_id,
                "old_time": old_time.isoformat(),
                "new_time": new_time.isoformat(),
            }
        )
        receipt = RescheduleReceipt(
            "updated", request_id, tenant_id, writes=1, lead_id=target.lead_id, new_time=new_time
        )
        self._completed[(tenant_id, request_id)] = (fingerprint, receipt)
        return receipt
