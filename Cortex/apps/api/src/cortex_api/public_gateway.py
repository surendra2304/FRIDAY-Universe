import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

sys.path.insert(0, os.path.abspath("packages/core/src"))
sys.path.insert(0, os.path.abspath("packages/agents/src"))
sys.path.insert(0, os.path.abspath("packages/identity/src"))
sys.path.insert(0, os.path.abspath("packages/ai_universe_adapter/src"))

from cortex_agents import AgentInput, AgentRegistry
from cortex_ai_universe_adapter import AIUniverseClient, IntelligenceRequest
from cortex_identity import IdentityService

from cortex_api.auth import Role, require_role
from cortex_api.config import get_db_session
from cortex_api.db_models import AuditRecordModel, EventModel, LeadModel, ProfileModel, VisitorModel
from cortex_api.tracing import get_current_trace_id


def _utcnow() -> datetime:
    """Timezone-aware UTC now (never a naive timestamp)."""
    return datetime.now(UTC)


router = APIRouter(prefix="/v1", tags=["Public API Gateway"])

agent_registry = AgentRegistry()
ai_client = AIUniverseClient()
identity_service = IdentityService()


# 1. Identity Resolution (POST /v1/identify) - Requires at least VIEWER role
@router.post("/identify")
async def identify_visitor(
    payload: dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_VIEWER)),
):
    visitor_id = payload.get("visitor_id")
    if not visitor_id:
        raise HTTPException(status_code=400, detail="visitor_id is required")

    traits = payload.get("traits", {})
    email = payload.get("email") or traits.get("email")

    result = await identity_service.resolve_identity(
        db=db,
        visitor_id=visitor_id,
        user_id=payload.get("user_id"),
        email=email,
        tenant_id=auth.get("tenant_id", "default"),
        site_id=payload.get("site_id", "default"),
        consent_granted=payload.get("consent_granted", True),
        traits=traits,
    )
    result["attributes"] = result.get("traits", {})
    return {"status": "success", "result": result, "trace_id": get_current_trace_id()}


# 2. Visitors (GET /v1/visitors/:id) - Requires VIEWER role
@router.get("/visitors/{visitor_id}")
async def get_visitor(
    visitor_id: str,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_VIEWER)),
):
    # Tenant-scoped: a visitor id is only meaningful inside the caller's tenant
    # (cross-tenant id reads were a live-confirmed IDOR).
    tenant_id = auth.get("tenant_id", "default")
    stmt = select(VisitorModel).where(VisitorModel.id == visitor_id, VisitorModel.tenant_id == tenant_id)
    res = await db.execute(stmt)
    visitor = res.scalar_one_or_none()

    if not visitor:
        raise HTTPException(status_code=404, detail="Visitor not found")

    profile_data = None
    if visitor.profile_id:
        prof_stmt = select(ProfileModel).where(
            ProfileModel.id == visitor.profile_id, ProfileModel.tenant_id == tenant_id
        )
        prof_res = await db.execute(prof_stmt)
        profile = prof_res.scalar_one_or_none()
        if profile:
            profile_data = {
                "id": profile.id,
                "primary_email": profile.primary_email,
                "identities": profile.identities,
                "traits": profile.traits,
            }

    return {
        "visitor": {
            "id": visitor.id,
            "tenant_id": visitor.tenant_id,
            "site_id": visitor.site_id,
            "profile_id": visitor.profile_id,
            "attributes": visitor.attributes,
            "first_seen_at": visitor.first_seen_at.isoformat() if visitor.first_seen_at else None,
            "last_seen_at": visitor.last_seen_at.isoformat() if visitor.last_seen_at else None,
            "profile": profile_data,
        },
        "trace_id": get_current_trace_id(),
    }


# 3. Leads (GET /v1/leads/:id & POST/GET /v1/leads) - Requires VIEWER for read, OPERATOR for write
@router.get("/leads/{lead_id}")
async def get_lead(
    lead_id: str,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_VIEWER)),
):
    # Tenant-scoped: a lead id is only meaningful inside the caller's tenant
    # (cross-tenant id reads were a live-confirmed IDOR).
    tenant_id = auth.get("tenant_id", "default")
    stmt = select(LeadModel).where(LeadModel.id == lead_id, LeadModel.tenant_id == tenant_id)
    res = await db.execute(stmt)
    lead = res.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    lead_metadata = lead.lead_metadata or {}
    authorization = lead_metadata.get("authorization") or {}
    return {
        "lead": {
            "id": lead.id,
            "tenant_id": lead.tenant_id,
            "profile_id": lead.profile_id,
            "score": lead.score,
            "status": lead.status,
            "source": lead.source,
            "metadata": lead_metadata,
            "authorized": bool(authorization.get("authorized", False)),
            "authorized_by": authorization.get("authorized_by"),
            "authorized_at": authorization.get("authorized_at"),
            "authorization": {
                "state": authorization.get("state", "not_authorized"),
                "authorized": bool(authorization.get("authorized", False)),
                "authorized_by": authorization.get("authorized_by"),
                "authorized_at": authorization.get("authorized_at"),
                "reason": authorization.get("reason"),
            },
            "created_at": lead.created_at.isoformat() if lead.created_at else None,
        },
        "trace_id": get_current_trace_id(),
    }


@router.get("/leads")
async def list_leads(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db_session), auth: dict[str, Any] = Depends(require_role(Role.CORTEX_VIEWER))
):
    """List a stable, bounded page of leads belonging to the authenticated tenant."""
    if limit < 1 or limit > 200 or offset < 0:
        raise HTTPException(status_code=422, detail="limit must be 1–200 and offset must be non-negative")
    tenant_id = auth.get("tenant_id", "default")
    # Keep the CRM inbox useful as new leads arrive: databases do not promise
    # row order unless the query specifies it.
    stmt = (
        select(LeadModel)
        .where(LeadModel.tenant_id == tenant_id)
        .order_by(desc(LeadModel.created_at), desc(LeadModel.id))
        .limit(limit)
        .offset(offset)
    )
    res = await db.execute(stmt)
    leads = res.scalars().all()
    return {
        "leads": [
            {
                "id": lead.id,
                "score": lead.score,
                "status": lead.status,
                "source": lead.source,
                "created_at": lead.created_at.isoformat() if lead.created_at else None,
            }
            for lead in leads
        ],
        "total": len(leads),
        "limit": limit,
        "offset": offset,
        "trace_id": get_current_trace_id(),
    }


@router.post("/leads")
async def create_lead(
    payload: dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    tenant_id = str(auth.get("tenant_id") or "default")
    profile_id = payload.get("profile_id")
    if profile_id:
        profile_result = await db.execute(
            select(ProfileModel.id).where(
                ProfileModel.id == profile_id,
                ProfileModel.tenant_id == tenant_id,
            )
        )
        if profile_result.scalar_one_or_none() is None:
            # Do not distinguish a nonexistent profile from another tenant's profile.
            raise HTTPException(status_code=404, detail="Profile not found.")

    lead_id = f"lead_{uuid.uuid4().hex[:8]}"
    db_lead = LeadModel(
        id=lead_id,
        tenant_id=tenant_id,
        profile_id=profile_id,
        score=payload.get("score", 50.0),
        status=payload.get("status", "new"),
        source=payload.get("source", "web"),
        lead_metadata=payload.get("metadata", {}),
        created_at=_utcnow(),
    )
    db.add(db_lead)
    await db.commit()

    return {
        "lead": {"id": lead_id, "tenant_id": db_lead.tenant_id, "score": db_lead.score, "status": db_lead.status},
        "trace_id": get_current_trace_id(),
    }


def _lead_authorization(lead: LeadModel) -> dict[str, Any]:
    metadata = lead.lead_metadata if isinstance(lead.lead_metadata, dict) else {}
    authorization = metadata.get("authorization") if isinstance(metadata.get("authorization"), dict) else {}
    return {
        "state": authorization.get("state", "not_authorized"),
        "authorized": bool(authorization.get("authorized", False)),
        "authorized_by": authorization.get("authorized_by"),
        "authorized_at": authorization.get("authorized_at"),
        "reason": authorization.get("reason"),
    }


async def _load_lead(db, lead_id, tenant_id):
    stmt = select(LeadModel).where(LeadModel.id == lead_id, LeadModel.tenant_id == tenant_id)
    res = await db.execute(stmt)
    return res.scalar_one_or_none()


async def _record_lead_audit(db, tenant_id, actor_id, action, lead_id, changes, timestamp):
    record = AuditRecordModel(
        id=f"lead_audit_{uuid.uuid4().hex[:12]}",
        tenant_id=tenant_id,
        actor_id=str(actor_id or "unknown"),
        action=action,
        target_resource=f"lead:{lead_id}",
        changes=changes,
        verification_status="verified",
        trace_id=get_current_trace_id(),
        timestamp=timestamp,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.post("/leads/{lead_id}/authorize")
async def authorize_lead(
    lead_id: str,
    payload: dict[str, Any] | None = None,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    payload = payload or {}
    tenant_id = str(auth.get("tenant_id") or "default")
    lead = await _load_lead(db, lead_id, tenant_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    authorized = payload.get("authorized")
    if authorized is None:
        state_value = str(payload.get("state") or payload.get("authorization_state") or "").lower()
        authorized = state_value in {"authorized", "true", "yes", "1"}
    authorized = bool(authorized)

    authorized_by = payload.get("authorized_by") or auth.get("sub") or auth.get("email") or "unknown"
    timestamp = _utcnow()
    reason = payload.get("reason")
    state = "authorized" if authorized else "not_authorized"
    metadata = dict(lead.lead_metadata) if isinstance(lead.lead_metadata, dict) else {}
    metadata["authorization"] = {
        "state": state,
        "authorized": authorized,
        "authorized_by": authorized_by,
        "authorized_at": timestamp.isoformat(),
        "reason": reason,
    }
    lead.lead_metadata = metadata
    await db.commit()

    audit = await _record_lead_audit(
        db,
        tenant_id,
        authorized_by,
        "lead_authorization",
        lead_id,
        {"step": "authorization", "result": state, "authorized": authorized, "authorized_by": authorized_by, "authorized_at": timestamp.isoformat()},
        timestamp,
    )
    return {
        "lead_id": lead_id,
        "authorized": authorized,
        "authorization": metadata["authorization"],
        "audit_id": audit.id,
        "record_id": audit.id,
        "timestamp": timestamp.isoformat(),
        "trace_id": get_current_trace_id(),
    }


async def _run_lead_workflow_step(lead_id, payload, db, auth):
    payload = payload or {}
    tenant_id = str(auth.get("tenant_id") or "default")
    lead = await _load_lead(db, lead_id, tenant_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    step = str(payload.get("step") or payload.get("action") or payload.get("workflow_step") or "qualify").strip() or "qualify"
    authorization = _lead_authorization(lead)
    timestamp = _utcnow()

    if not authorization["authorized"]:
        audit = await _record_lead_audit(
            db,
            tenant_id,
            auth.get("sub") or auth.get("email") or "unknown",
            "lead_workflow_refused",
            lead_id,
            {"step": step, "result": "refused", "reason": "lead is not authorized", "sent": False, "delivery": "none"},
            timestamp,
        )
        return {
            "status_code": 403,
            "body": {
                "detail": "lead is not authorized",
                "reason": "lead is not authorized",
                "lead_id": lead_id,
                "step": step,
                "result": "refused",
                "audit_id": audit.id,
                "record_id": audit.id,
                "timestamp": timestamp.isoformat(),
                "sent": False,
                "delivery": "none",
                "trace_id": get_current_trace_id(),
            },
        }

    if step == "qualify":
        lead.status = "qualified"

    audit = await _record_lead_audit(
        db,
        tenant_id,
        auth.get("sub") or auth.get("email") or "unknown",
        "lead_workflow",
        lead_id,
        {"step": step, "result": "completed", "sent": False, "delivery": "none"},
        timestamp,
    )
    return {
        "status_code": 200,
        "body": {
            "lead_id": lead_id,
            "step": step,
            "result": "completed",
            "status": "completed",
            "authorized": True,
            "audit_id": audit.id,
            "record_id": audit.id,
            "timestamp": timestamp.isoformat(),
            "sent": False,
            "delivery": "none",
            "trace_id": get_current_trace_id(),
        },
    }


@router.post("/leads/{lead_id}/workflow")
@router.post("/leads/{lead_id}/workflow/step")
@router.post("/leads/{lead_id}/workflow/run")
@router.post("/leads/{lead_id}/qualify")
async def run_lead_workflow(
    lead_id: str,
    payload: dict[str, Any] | None = None,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    outcome = await _run_lead_workflow_step(lead_id, payload, db, auth)
    if outcome["status_code"] != 200:
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=outcome["status_code"], content=outcome["body"])
    return outcome["body"]


@router.get("/leads/{lead_id}/workflow/records")
@router.get("/leads/{lead_id}/audit")
async def get_lead_workflow_records(
    lead_id: str,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    tenant_id = str(auth.get("tenant_id") or "default")
    lead = await _load_lead(db, lead_id, tenant_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    stmt = (
        select(AuditRecordModel)
        .where(AuditRecordModel.tenant_id == tenant_id, AuditRecordModel.target_resource == f"lead:{lead_id}")
        .order_by(desc(AuditRecordModel.timestamp))
    )
    records = (await db.execute(stmt)).scalars().all()
    return {
        "lead_id": lead_id,
        "count": len(records),
        "records": [
            {
                "id": record.id,
                "actor_id": record.actor_id,
                "action": record.action,
                "target_resource": record.target_resource,
                "result": (record.changes or {}).get("result"),
                "reason": (record.changes or {}).get("reason"),
                "step": (record.changes or {}).get("step"),
                "sent": (record.changes or {}).get("sent", False),
                "delivery": (record.changes or {}).get("delivery", "none"),
                "timestamp": record.timestamp.isoformat() if record.timestamp else None,
                "trace_id": record.trace_id,
            }
            for record in records
        ],
        "trace_id": get_current_trace_id(),
    }


# Call outcomes (UTP-031): one tenant-scoped outcome per completion event.
# A retry after a disconnect carries the same event_id and must not create a
# second outcome; a missing tenant identity prevents the write instead of
# filing it under a shared default tenant; partial input is recorded as
# incomplete with the missing fields named, never filled with guesses.
_MISSING_TENANT_IDS = {"", "default", "tenant_default", "system"}


def _explicit_tenant_id(auth: dict[str, Any]) -> str:
    tenant_id = str(auth.get("tenant_id") or "").strip()
    if tenant_id.casefold() in _MISSING_TENANT_IDS:
        raise HTTPException(
            status_code=403,
            detail="An explicit tenant identity is required to record or read a call outcome.",
        )
    return tenant_id


def _call_outcome_view(record: AuditRecordModel, lead_id: str) -> dict[str, Any]:
    changes = record.changes or {}
    return {
        "id": record.id,
        "event_id": changes.get("event_id"),
        "lead_id": lead_id,
        "tenant_id": record.tenant_id,
        "disposition": changes.get("disposition"),
        "occurred_at": changes.get("occurred_at"),
        "follow_up_state": changes.get("follow_up_state"),
        "complete": bool(changes.get("complete")),
        "missing_fields": list(changes.get("missing_fields") or []),
        "recorded_at": record.timestamp.isoformat() if record.timestamp else None,
    }


async def _load_call_outcomes(db, lead_id: str, tenant_id: str) -> list[AuditRecordModel]:
    stmt = (
        select(AuditRecordModel)
        .where(
            AuditRecordModel.tenant_id == tenant_id,
            AuditRecordModel.target_resource == f"lead:{lead_id}",
            AuditRecordModel.action == "call_outcome",
        )
        .order_by(desc(AuditRecordModel.timestamp))
    )
    return (await db.execute(stmt)).scalars().all()


@router.post("/leads/{lead_id}/call-outcome")
async def record_call_outcome(
    lead_id: str,
    payload: dict[str, Any] | None = None,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    payload = payload or {}
    tenant_id = _explicit_tenant_id(auth)
    lead = await _load_lead(db, lead_id, tenant_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    event_id = str(payload.get("event_id") or payload.get("call_id") or payload.get("idempotency_key") or "").strip()
    if not event_id:
        raise HTTPException(status_code=422, detail="event_id is required to record a call outcome exactly once.")

    for existing in await _load_call_outcomes(db, lead_id, tenant_id):
        if (existing.changes or {}).get("event_id") == event_id:
            return {
                "lead_id": lead_id,
                "duplicate": True,
                "outcome": _call_outcome_view(existing, lead_id),
                "trace_id": get_current_trace_id(),
            }

    disposition = str(payload.get("disposition") or "").strip() or None
    follow_up_state = str(payload.get("follow_up_state") or payload.get("follow_up") or "").strip() or None
    occurred_raw = payload.get("occurred_at") or payload.get("call_time") or payload.get("time")
    occurred_at = None
    if occurred_raw:
        try:
            parsed = datetime.fromisoformat(str(occurred_raw).replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None or parsed > _utcnow():
                occurred_at = None
            else:
                occurred_at = parsed.isoformat()
        except ValueError:
            occurred_at = None
    values = {"disposition": disposition, "occurred_at": occurred_at, "follow_up_state": follow_up_state}
    missing_fields = [field for field, value in values.items() if value is None]
    timestamp = _utcnow()
    audit = await _record_lead_audit(
        db,
        tenant_id,
        auth.get("sub") or auth.get("email") or "unknown",
        "call_outcome",
        lead_id,
        {
            "event_id": event_id,
            **values,
            "complete": not missing_fields,
            "missing_fields": missing_fields,
            "result": "recorded" if not missing_fields else "incomplete",
            "sent": False,
            "delivery": "none",
        },
        timestamp,
    )
    return {
        "lead_id": lead_id,
        "duplicate": False,
        "outcome": _call_outcome_view(audit, lead_id),
        "trace_id": get_current_trace_id(),
    }


@router.get("/leads/{lead_id}/call-outcomes")
async def list_call_outcomes(
    lead_id: str,
    db: AsyncSession = Depends(get_db_session),
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    tenant_id = _explicit_tenant_id(auth)
    lead = await _load_lead(db, lead_id, tenant_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    records = await _load_call_outcomes(db, lead_id, tenant_id)
    return {
        "lead_id": lead_id,
        "count": len(records),
        "outcomes": [_call_outcome_view(record, lead_id) for record in records],
        "trace_id": get_current_trace_id(),
    }


# 4. Analytics - Requires VIEWER role
EVENT_BACKED_METRICS = {"events", "event_count", "page_views", "page_view", "conversions", "signups"}


@router.get("/analytics/{metric}")
async def get_analytics(
    metric: str,
    hours: int = 24,
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_VIEWER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Hourly series computed from the tenant's real events.

    Previously this returned three hardcoded 2026-08-27 data points for every metric name,
    which is indistinguishable from real telemetry in a dashboard. Only event-derived metrics
    are served now; anything else reports ``supported: false`` rather than inventing numbers.
    """
    tenant_id = auth.get("tenant_id", "tenant_default")
    if metric not in EVENT_BACKED_METRICS:
        return {
            "metric": metric,
            "tenant_id": tenant_id,
            "supported": False,
            "values": [],
            "note": "Only event-derived metrics are available; this deployment has no aggregation "
            "source for the requested metric. No sample data is returned.",
            "trace_id": get_current_trace_id(),
        }

    hours = max(1, min(hours, 24 * 30))
    since = _utcnow() - timedelta(hours=hours)
    stmt = select(EventModel.occurred_at).where(EventModel.tenant_id == tenant_id, EventModel.occurred_at >= since)
    if metric in {"page_views", "page_view"}:
        stmt = stmt.where(EventModel.type == "page_view")
    elif metric in {"conversions", "signups"}:
        stmt = stmt.where(EventModel.type.in_(["conversion", "signup"]))

    buckets: dict[str, int] = {}
    for occurred_at in (await db.execute(stmt)).scalars().all():
        if occurred_at is None:
            continue
        key = occurred_at.replace(minute=0, second=0, microsecond=0).isoformat()
        buckets[key] = buckets.get(key, 0) + 1

    return {
        "metric": metric,
        "tenant_id": tenant_id,
        "supported": True,
        "window_hours": hours,
        "values": [{"timestamp": key, "value": value} for key, value in sorted(buckets.items())],
        "trace_id": get_current_trace_id(),
    }


# 5. Intelligence Requests - Requires OPERATOR role
@router.post("/intelligence/requests")
async def create_intelligence_request(
    req: IntelligenceRequest, auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR))
):
    res = await ai_client.evaluate(req)
    return {"response": res.model_dump(mode="json"), "trace_id": get_current_trace_id()}


# 6. Agents - List requires VIEWER, Run requires OPERATOR
@router.get("/agents")
async def list_agents(auth: dict[str, Any] = Depends(require_role(Role.CORTEX_VIEWER))):
    return {
        "agents": [
            {"id": "agent_growth", "domain": "growth", "capabilities": ["experiment_mutate", "banner_injection"]},
            {"id": "agent_sales", "domain": "sales", "capabilities": ["email_dispatch", "account_update"]},
            {"id": "agent_support", "domain": "support", "capabilities": ["session_inspect", "email_dispatch"]},
            {"id": "agent_reliability", "domain": "reliability", "capabilities": ["session_inspect"]},
        ],
        "trace_id": get_current_trace_id(),
    }


@router.post("/agents/{agent_id}/run")
async def run_agent(
    agent_id: str, input_data: AgentInput, auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR))
):
    agent = agent_registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found in registry")
    output = await agent.process(input_data)
    return {"output": output.model_dump(mode="json"), "trace_id": get_current_trace_id()}


# 9. Audit Logs - Requires OPERATOR role for security inspection
@router.get("/audit/{resource_type}")
async def get_audit_logs(
    resource_type: str,
    tenant_id: str | None = None,
    limit: int = 50,
    auth: dict[str, Any] = Depends(require_role(Role.CORTEX_OPERATOR)),
    db: AsyncSession = Depends(get_db_session),
):
    """Return persisted audit records for the caller's tenant.

    This endpoint used to synthesize a single ``aud_sample_1`` row timestamped at request
    time, which made an empty audit trail look like a recorded one. An audit log must never
    invent entries: an empty result now means "no records", full stop.
    """
    limit = max(1, min(limit, 200))
    tenant_scope = tenant_id or auth.get("tenant_id", "tenant_default")
    if tenant_id and tenant_id != auth.get("tenant_id") and auth.get("role") != Role.CORTEX_ADMIN.value:
        raise HTTPException(status_code=403, detail="Cross-tenant audit access requires the admin role.")

    stmt = select(AuditRecordModel).where(AuditRecordModel.tenant_id == tenant_scope)
    if resource_type and resource_type not in {"all", "*"}:
        stmt = stmt.where(AuditRecordModel.action.contains(resource_type))
    stmt = stmt.order_by(desc(AuditRecordModel.timestamp)).limit(limit)

    records = (await db.execute(stmt)).scalars().all()
    return {
        "resource_type": resource_type,
        "tenant_id": tenant_scope,
        "count": len(records),
        "logs": [
            {
                "id": record.id,
                "actor_id": record.actor_id,
                "action": record.action,
                "target_resource": record.target_resource,
                "verification_status": record.verification_status,
                "timestamp": record.timestamp.isoformat() if record.timestamp else None,
                "trace_id": record.trace_id,
            }
            for record in records
        ],
        "trace_id": get_current_trace_id(),
    }


# Note: The full FRIDAY integration gateway (POST /v1/friday/command,
# GET /v1/friday/health_summary, GET /v1/friday/priority_leads,
# GET /v1/friday/incidents) is implemented in cortex_api.friday_router and
# mounted separately in main.py.  The stub below is intentionally removed.
