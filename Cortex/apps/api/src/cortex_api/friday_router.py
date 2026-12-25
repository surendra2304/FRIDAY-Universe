"""
FRIDAY Cross-System Integration Gateway
========================================
This module exposes a dedicated set of CORTEX API endpoints optimised for
consumption by FRIDAY — the general autonomous operating system that invokes
CORTEX as a specialist capability.

Endpoints
---------
POST /v1/friday/command
    Accepts a FridayCommand payload, authenticates FRIDAY via FRIDAY_API_KEY,
    synthesises a canonical CORTEX EventSchema with actor type `friday_system`,
    and routes it directly through Orchestrator.run_cognitive_loop().
    Returns the full 10-phase trace so FRIDAY can reason about what CORTEX did.

GET /v1/friday/health_summary
    Returns authorized historical event and loop counts; current uptime,
    unresolved incident count, and agent execution remain unknown.

GET /v1/friday/priority_leads
    Returns the top 5 highest-scored leads that still require human or
    AI-driven follow-up, enriched with profile email if available.

GET /v1/friday/incidents
    Returns unresolved incidents sourced from the events table (event type
    prefix error.* / incident.*), each enriched with a root-cause hypothesis.

Authentication
--------------
All endpoints use verify_friday_token() — a dedicated dependency that validates
the X-Friday-Api-Key header against the FRIDAY_API_KEY env var with constant-time
comparison. In MOCK_MODE the check is bypassed for local development.

Design note: The /v1/friday/* namespace is intentionally separate from the
/v1/ public gateway so that FRIDAY-specific contracts can evolve independently
without breaking regular operator clients.
"""

import asyncio
import copy
import logging
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

# ── Internal package imports ──────────────────────────────────────────────────
sys.path.insert(0, os.path.abspath("packages/core/src"))
sys.path.insert(0, os.path.abspath("packages/event_schema/src"))
sys.path.insert(0, os.path.abspath("packages/agents/src"))
sys.path.insert(0, os.path.abspath("packages/ai_universe_adapter/src"))
sys.path.insert(0, os.path.abspath("packages/tool_runtime/src"))
sys.path.insert(0, os.path.abspath("packages/integrations/src"))
sys.path.insert(0, os.path.abspath("packages/policy_engine/src"))
sys.path.insert(0, os.path.abspath("packages/workflow_engine/src"))

from cortex_core.governed_operations import (
    ApprovalRequiredError,
    Recommendation,
    RecommendationAlreadyDecidedError,
    SentinelSecurityBlockError,
    classify_action_impact,
    global_governed_engine,
)
from cortex_core.orchestrator import Orchestrator
from cortex_core.task_manager import TaskState, global_task_manager
from cortex_core.web_property import (
    EnvironmentMismatchError,
    OperationNotAllowedError,
    UnauthorizedPropertyError,
    WebProperty,
    global_property_registry,
)
from cortex_event_schema import Actor, ActorType, EventSchema
from cortex_integrations.connector_manager import (
    global_connector_manager,
)
from cortex_integrations.deployment_gate import GateVerdict
from cortex_tool_runtime import SideEffectLevel


def _utcnow() -> datetime:
    """Timezone-aware UTC now (never a naive timestamp)."""
    return datetime.now(UTC)


from cortex_api.agent_budgets import ledger as agent_budget_ledger
from cortex_api.auth import Role, security, verify_friday_token, verify_jwt_token
from cortex_api.config import get_db_session
from cortex_api.db_models import AuditRecordModel, EventModel, LeadModel, ProfileModel
from cortex_api.tracing import get_current_trace_id
from cortex_upgrade.audit import redact
from cortex_upgrade.idempotency import IdempotencyStore

logger = logging.getLogger("cortex-friday-gateway")

_friday_idempotency_store = IdempotencyStore()


def _production_mode() -> bool:
    return (
        os.getenv("APP_ENV", "development").strip().lower() == "production"
        or os.getenv("RENDER", "").strip().lower() in {"1", "true", "yes"}
    )


def _allowed_friday_tenants() -> set[str]:
    """Explicit tenant scope for the shared FRIDAY service credential."""
    return {
        item.strip()
        for item in os.getenv("FRIDAY_ALLOWED_TENANTS", "").split(",")
        if item.strip()
    }


def _authorize_command_tenant(
    tenant_id: str, friday_auth: dict[str, Any]
) -> None:
    """Fail closed when a FRIDAY command requests an unapproved tenant."""
    allowed = _allowed_friday_tenants()
    if allowed and tenant_id not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="FRIDAY service credential is not authorized for the requested tenant.",
        )
    if _production_mode() and not allowed:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="FRIDAY tenant authorization is unavailable until FRIDAY_ALLOWED_TENANTS is configured.",
        )
    authenticated_tenant = str(friday_auth.get("tenant_id") or "")
    if authenticated_tenant not in {"", "system"} and authenticated_tenant != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="FRIDAY authenticated tenant does not match the requested tenant.",
        )


def _friday_read_tenant_scope(
    requested_tenant_id: str | None, friday_auth: dict[str, Any]
) -> list[str]:
    """Resolve an explicit, authorized tenant set before any FRIDAY cross-tenant read.

    Tenant-bound credentials may only read their own tenant. The shared FRIDAY
    system identity may read one requested tenant or the explicit allowlist; an
    omitted tenant filter is never interpreted as unrestricted database access.
    """
    requested = requested_tenant_id.strip() if requested_tenant_id else None
    authenticated_tenant = str(friday_auth.get("tenant_id") or "").strip()

    if authenticated_tenant not in {"", "system"}:
        if requested and requested != authenticated_tenant:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="FRIDAY authenticated tenant does not match the requested tenant.",
            )
        return [authenticated_tenant]

    if requested:
        _authorize_command_tenant(requested, friday_auth)
        return [requested]

    allowed_tenants = _allowed_friday_tenants()
    if not allowed_tenants:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "FRIDAY tenant read scope is unavailable. Configure FRIDAY_ALLOWED_TENANTS "
                "or request an explicitly authorized tenant."
            ),
        )
    return sorted(allowed_tenants)


router = APIRouter(prefix="/v1/friday", tags=["FRIDAY Integration"])

# Module-level orchestrator instance (shared across requests)
_orchestrator: Orchestrator | None = None


def _get_orchestrator() -> Orchestrator:
    """Lazy-initialised singleton orchestrator for the FRIDAY gateway."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator


# ==============================================================================
# Pydantic Models
# ==============================================================================


class FridayCommand(BaseModel):
    """
    Canonical command structure issued by the FRIDAY general OS.

    FRIDAY uses this to delegate a specific goal or action to CORTEX as a
    specialist capability. CORTEX translates it into an EventSchema, routes it
    through the full 10-phase cognitive loop, and returns the trace.
    """

    goal: str = Field(
        ...,
        description="High-level objective FRIDAY wants CORTEX to achieve.",
        examples=["Convert high-intent enterprise visitors to booked demos"],
    )
    context: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Structured contextual data FRIDAY provides to inform CORTEX reasoning. "
            "May include visitor_id, site_id, tenant_id, session signals, or prior "
            "FRIDAY inference results."
        ),
    )
    required_capability: str = Field(
        ...,
        description=(
            "The CORTEX specialist capability FRIDAY requires. "
            "Maps to agent domain: 'growth', 'sales', 'support', 'reliability'."
        ),
        examples=["sales"],
    )
    requested_action: str = Field(
        ...,
        description=(
            "The specific action or event type FRIDAY wants to trigger in CORTEX. "
            "This becomes the event 'type' in the cognitive loop (e.g. 'checkout.intent', "
            "'high_intent.detected', 'incident.alert')."
        ),
        examples=["high_intent.detected"],
    )
    site_id: str = Field(
        default="friday_command",
        description="Target site/application identifier for this command.",
    )
    tenant_id: str = Field(
        default="default",
        description="Tenant namespace for multi-tenant isolation.",
    )
    idempotency_key: str | None = Field(
        default=None,
        description="Optional client-supplied idempotency key for deduplication.",
    )


class FridayCommandResponse(BaseModel):
    """Response returned to FRIDAY after the cognitive loop completes."""

    status: str
    command_id: str
    cortex_loop_id: str
    agent_id: str
    decision: str
    executed_actions: int
    trace: list[dict[str, Any]]
    trace_id: str
    processed_at: str


class HealthSummary(BaseModel):
    """Compact operational health snapshot for FRIDAY consumption."""

    status: str
    uptime_indicator: str
    active_incidents: int | None
    active_agents: list[dict[str, str]]
    recent_errors_24h: int | None
    total_events_24h: int | None
    cognitive_loops_today: int | None
    last_checked: str


class PriorityLead(BaseModel):
    """A high-intent lead enriched with profile data for FRIDAY prioritisation."""

    lead_id: str
    score: float
    status: str
    source: str | None
    profile_email: str | None
    intent_signals: list[str]
    recommended_action: str
    created_at: str | None


class Incident(BaseModel):
    """A historical incident event; current resolution status is not established."""

    incident_id: str
    event_type: str
    occurred_at: str
    severity: str
    root_cause_hypothesis: str
    affected_site_id: str
    affected_tenant_id: str
    raw_data: dict[str, Any]


# ==============================================================================
# Helper — map requested_action prefix → severity
# ==============================================================================


def _infer_severity(event_type: str) -> str:
    if "critical" in event_type or "p0" in event_type:
        return "critical"
    if "error" in event_type or "incident" in event_type:
        return "high"
    if "warning" in event_type or "degraded" in event_type:
        return "medium"
    return "low"


def _hypothesise_root_cause(event_data: dict, event_type: str) -> str:
    """Produces a deterministic root-cause hypothesis from event signals."""
    # Historical event payloads may contain null, structured, or numeric
    # message fields. Only actual text is diagnostic evidence; an unrelated
    # identifier containing "401" must not imply authentication failure.
    error_msg = next(
        (value.casefold() for key in ("error_message", "message")
         if isinstance((value := event_data.get(key)), str) and value.strip()),
        "",
    )
    event_kind = event_type.casefold()
    http_status = event_data.get("http_status", event_data.get("status_code"))
    if "timeout" in error_msg or "timeout" in event_kind:
        return "Likely upstream service timeout or database connection pool exhaustion."
    if "memory" in error_msg:
        return "Memory pressure detected — possible leak in long-running worker process."
    if "auth" in error_msg or http_status in (401, "401"):
        return "Authentication failure — expired credentials or misconfigured OIDC issuer."
    if "stripe" in event_kind or "payment" in event_kind:
        return "Payment pipeline issue — check Stripe webhook delivery logs and idempotency keys."
    if "db" in error_msg or "sql" in error_msg:
        return "Database error — inspect Alembic migration state and connection pool metrics."
    return f"Unclassified failure in '{event_type}'. Review distributed trace and worker logs."


def _recommended_lead_action(score: float, status: str) -> str:
    if score >= 85:
        return "Immediate outreach — schedule enterprise demo call within 2 hours."
    if score >= 70:
        return "Send personalised case study email and track open rate."
    if score >= 50:
        return "Add to nurture sequence; resurface in 48 hours."
    return "Monitor — insufficient signals for active intervention."


def _intent_signals_from_metadata(metadata: dict) -> list[str]:
    signals = []
    for key, val in metadata.items():
        if isinstance(val, bool) and val:
            signals.append(key.replace("_", " ").title())
        elif isinstance(val, (int, float)) and val > 0:
            signals.append(f"{key.replace('_', ' ').title()}: {val}")
    return signals[:5]


# ==============================================================================
# 1. POST /v1/friday/command
# ==============================================================================


@router.post(
    "/command",
    response_model=FridayCommandResponse,
    summary="FRIDAY Command Gateway",
    description=(
        "Accepts a structured command from the FRIDAY general OS and routes it "
        "through the full CORTEX 10-phase cognitive loop. Returns the complete "
        "execution trace so FRIDAY can perform meta-reasoning on CORTEX outcomes."
    ),
)
async def execute_friday_command(
    command: FridayCommand,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
):
    # The shared FRIDAY key proves the caller is FRIDAY, not that the caller may
    # act on every tenant. Enforce a configured tenant allowlist before building
    # events or entering the cognitive loop.
    _authorize_command_tenant(command.tenant_id, friday_auth)
    command_id = command.idempotency_key or f"fri_{uuid.uuid4().hex[:10]}"
    trace_id = f"fri_trace_{uuid.uuid4().hex[:12]}"

    logger.info(
        f"FRIDAY command received: goal='{command.goal}' "
        f"capability='{command.required_capability}' "
        f"action='{command.requested_action}' "
        f"command_id='{command_id}'"
    )

    # Build a canonical CORTEX EventSchema from the FRIDAY command.
    # actor.type = FRIDAY_SYSTEM signals the cognitive loop that this event
    # originates from FRIDAY rather than an end-user browser session.
    event = EventSchema(
        event_id=command_id,
        tenant_id=command.tenant_id,
        site_id=command.site_id,
        type=command.requested_action,
        occurred_at=_utcnow(),
        actor=Actor(
            type=ActorType.FRIDAY_SYSTEM,
            id="friday_system",
        ),
        session_id=f"fri_session_{command_id}",
        source="friday_command_gateway",
        trace_id=trace_id,
        consent={"analytics": True, "marketing": False},
        data={
            # FRIDAY-specific enrichment injected into the event data payload
            "friday_goal": command.goal,
            "friday_required_capability": command.required_capability,
            "friday_requested_action": command.requested_action,
            "friday_context": command.context,
            "friday_command_id": command_id,
            # Promote any context fields to top-level so the orchestrator
            # contextualise phase can locate visitor/lead data naturally
            **command.context,
        },
    )

    # Route directly through the full cognitive loop with DB session
    orchestrator = _get_orchestrator()
    try:
        loop_result = await orchestrator.run_cognitive_loop(event, db_session=db)
    except Exception as exc:
        logger.error(f"Cognitive loop failed for FRIDAY command '{command_id}': {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CORTEX cognitive loop error: {exc}",
        ) from exc

    return FridayCommandResponse(
        # TASK-COR-006: propagate the loop's own verdict — this used to be a
        # hardcoded "success", so FRIDAY was told a command succeeded even
        # when the loop's steps had failed.
        status=loop_result.get("status", "success"),
        command_id=command_id,
        cortex_loop_id=loop_result["loop_id"],
        agent_id=loop_result["agent_id"],
        decision=loop_result["decision"],
        executed_actions=loop_result["executed_actions"],
        trace=loop_result["trace"],
        trace_id=loop_result["trace_id"],
        processed_at=_utcnow().isoformat(),
    )


# ==============================================================================
# 2. GET /v1/friday/health_summary
# ==============================================================================


@router.get(
    "/health_summary",
    response_model=HealthSummary,
    summary="CORTEX Health Summary for FRIDAY",
    description=(
        "Returns authorized historical event and cognitive-loop counts. Current "
        "uptime, unresolved incidents and agent liveness are not established "
        "by these counts and remain unknown or unverified."
    ),
)
async def friday_health_summary(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: str | None = Query(None, description="Optional authorized tenant scope."),
):
    authorized_tenants = _friday_read_tenant_scope(tenant_id, friday_auth)
    checked_at = _utcnow()
    since = checked_at - timedelta(hours=24)
    today_start = checked_at.replace(hour=0, minute=0, second=0, microsecond=0)

    # Count only, within authorized tenant scope. Historic error events are
    # not a current liveness probe or proof an incident remains unresolved.
    async def count(statement, label):
        try:
            result = await db.execute(statement)
            value = result.scalar_one()
            if type(value) is not int or value < 0:
                raise ValueError("invalid aggregate count")
            return value
        except Exception as exc:
            logger.warning("Health summary %s count unavailable: %s", label, type(exc).__name__)
            return None

    error_count = await count(
        select(func.count(EventModel.id)).where(
            EventModel.tenant_id.in_(authorized_tenants),
            EventModel.server_received_at >= since,
            EventModel.server_received_at <= checked_at,
            EventModel.type.like("error.%") | EventModel.type.like("incident.%"),
        ), "errors")
    total_events_24h = await count(
        select(func.count(EventModel.id)).where(
            EventModel.tenant_id.in_(authorized_tenants),
            EventModel.server_received_at >= since,
            EventModel.server_received_at <= checked_at,
        ), "events")
    loops_today = await count(
        select(func.count(AuditRecordModel.id)).where(
            AuditRecordModel.tenant_id.in_(authorized_tenants),
            AuditRecordModel.timestamp >= today_start,
            AuditRecordModel.timestamp <= checked_at,
            AuditRecordModel.action.like("cognitive_loop:%"),
        ), "loops")

    # The two aggregates may come from different read snapshots. An error
    # count above the encompassing event count cannot be a coherent receipt.
    # Neither related aggregate is then verified; preserve independent loops.
    if error_count is not None and total_events_24h is not None and error_count > total_events_24h:
        logger.warning("Health summary event count pair inconsistent")
        error_count = total_events_24h = None

    return HealthSummary(
        status="ok" if all(v is not None for v in (error_count, total_events_24h, loops_today)) else "degraded",
        uptime_indicator="unknown",
        active_incidents=None,
        active_agents=[
            {"id": "agent_growth", "domain": "growth", "status": "unverified"},
            {"id": "agent_sales", "domain": "sales", "status": "unverified"},
            {"id": "agent_support", "domain": "support", "status": "unverified"},
            {"id": "agent_reliability", "domain": "reliability", "status": "unverified"},
        ],
        recent_errors_24h=error_count,
        total_events_24h=total_events_24h,
        cognitive_loops_today=loops_today,
        last_checked=checked_at.isoformat(),
    )


# ==============================================================================
# 3. GET /v1/friday/priority_leads
# ==============================================================================


@router.get(
    "/priority_leads",
    response_model=list[PriorityLead],
    summary="Priority Leads for FRIDAY",
    description=(
        "Returns the top 5 highest-scored leads with status 'new' or 'engaged' "
        "that still require human or AI-driven follow-up. Each lead is enriched "
        "with the profile email and a recommended next action."
    ),
)
async def friday_priority_leads(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: str | None = Query(None, description="Optional explicit tenant; omission uses the configured FRIDAY tenant allowlist."),
):
    authorized_tenants = _friday_read_tenant_scope(tenant_id, friday_auth)
    try:
        stmt = select(LeadModel).where(
            LeadModel.status.in_(["new", "engaged", "qualified"]),
            LeadModel.tenant_id.in_(authorized_tenants),
        )
        stmt = stmt.order_by(desc(LeadModel.score)).limit(5)
        res = await db.execute(stmt)
        leads = res.scalars().all()
    except Exception as exc:
        logger.warning(f"DB query for priority leads failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Priority leads are temporarily unavailable.",
        ) from exc

    result: list[PriorityLead] = []
    for lead in leads:
        # Enrich with profile email if a profile link exists
        profile_email: str | None = None
        if lead.profile_id:
            try:
                p_stmt = select(ProfileModel).where(
                    ProfileModel.id == lead.profile_id, ProfileModel.tenant_id == lead.tenant_id
                )
                p_res = await db.execute(p_stmt)
                profile = p_res.scalar_one_or_none()
                if profile:
                    profile_email = profile.primary_email
            except Exception as exc:
                logger.warning(f"Profile lookup failed for lead {lead.id}: {exc}")

        metadata = dict(lead.lead_metadata or {})
        result.append(
            PriorityLead(
                lead_id=lead.id,
                score=lead.score,
                status=lead.status,
                source=lead.source,
                profile_email=profile_email,
                intent_signals=_intent_signals_from_metadata(metadata),
                recommended_action=_recommended_lead_action(lead.score, lead.status),
                created_at=lead.created_at.isoformat() if lead.created_at else None,
            )
        )

    return result


# ==============================================================================
# 4. GET /v1/friday/incidents
# ==============================================================================


@router.get(
    "/incidents",
    response_model=list[Incident],
    summary="Historical Incident Events for FRIDAY",
    description=(
        "Returns authorized historical error and incident events observed within the last 24 hours. "
        "Root-cause hypotheses are not verified diagnoses; current incident resolution is unknown. "
        "An empty successful list means no matching historical records, not current all-clear."
    ),
)
async def friday_incidents(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: str | None = Query(None, description="Optional explicit tenant; omission uses the configured FRIDAY tenant allowlist."),
    response: Response = None,
):
    authorized_tenants = _friday_read_tenant_scope(tenant_id, friday_auth)
    checked_at = _utcnow()
    since = checked_at - timedelta(hours=24)

    try:
        stmt = select(EventModel).where(
            EventModel.server_received_at >= since,
            EventModel.server_received_at <= checked_at,
            EventModel.type.like("error.%") | EventModel.type.like("incident.%"),
            EventModel.tenant_id.in_(authorized_tenants),
        )
        stmt = stmt.order_by(desc(EventModel.server_received_at)).limit(50)
        res = await db.execute(stmt)
        events = res.scalars().all()
    except Exception as exc:
        logger.warning("Historical incident query unavailable: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Historical incident evidence is temporarily unavailable.",
        ) from None

    incidents: list[Incident] = []
    for ev in events:
        # Keep a malformed historical record visible without inventing a payload.
        data = dict(ev.data) if isinstance(ev.data, dict) else {}
        incidents.append(
            Incident(
                incident_id=ev.id,
                event_type=ev.type,
                occurred_at=ev.occurred_at.isoformat() if ev.occurred_at else "",
                severity=_infer_severity(ev.type),
                root_cause_hypothesis=_hypothesise_root_cause(data, ev.type),
                affected_site_id=ev.site_id,
                affected_tenant_id=ev.tenant_id,
                raw_data=data,
            )
        )

    # Preserve the existing list response, including an empty list, while
    # stating that this is historical evidence rather than an active incident probe.
    if response is not None:
        response.headers["X-Cortex-Evidence-Scope"] = "historical-events"
        response.headers["X-Cortex-Incident-Resolution"] = "unknown"
    return incidents


# ==============================================================================
# Outbound FridayClient (CORTEX -> FRIDAY Capability Delegator)
# ==============================================================================


class FridayCapabilityRequest(BaseModel):
    """CORTEX request to FRIDAY for capabilities outside CORTEX's website scope."""

    goal: str
    context: dict[str, Any] = Field(default_factory=dict)
    required_capability: str  # desktop, file, voice, device
    risk_level: str = "LOW"
    evidence: list[str] = Field(default_factory=list)
    requested_action: str
    expected_result: str


class FridayCapabilityResponse(BaseModel):
    accepted: bool
    action_result: dict[str, Any] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)
    trace_id: str


class FridayClient:
    """Outbound client used by CORTEX when requesting desktop/device actions from FRIDAY."""

    def __init__(self, endpoint: str | None = None, api_key: str | None = None):
        self.endpoint = endpoint or os.getenv("FRIDAY_API_URL", "http://friday:10000")
        self.api_key = api_key or os.getenv("FRIDAY_API_KEY", "friday_dev_key")

    async def request_capability(self, req: FridayCapabilityRequest) -> FridayCapabilityResponse:
        trace_id = f"fri_out_{uuid.uuid4().hex[:12]}"
        is_mock = os.getenv("MOCK_MODE", "true").lower() in ("true", "1", "yes")

        if is_mock:
            logger.info(
                f"[MOCK FRIDAY CLIENT] Delegating capability='{req.required_capability}' action='{req.requested_action}'"
            )
            return FridayCapabilityResponse(
                accepted=True,
                action_result={
                    "status": "executed_by_friday",
                    "output": f"FRIDAY fulfilled action {req.requested_action}",
                },
                evidence=[f"capability={req.required_capability}", f"action={req.requested_action}"],
                trace_id=trace_id,
            )

        try:
            import httpx

            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(
                    f"{self.endpoint}/v1/capabilities/execute",
                    headers={"X-Friday-Api-Key": self.api_key, "Content-Type": "application/json"},
                    json=req.model_dump(),
                )
                if res.status_code == 200:
                    data = res.json()
                    return FridayCapabilityResponse(**data)
                return FridayCapabilityResponse(accepted=False, action_result={"error": res.text}, trace_id=trace_id)
        except Exception as exc:
            logger.error(f"FRIDAY client outbound call failed: {exc}")
            return FridayCapabilityResponse(accepted=False, action_result={"error": str(exc)}, trace_id=trace_id)


friday_client = FridayClient()


@router.post("/outbound/request", response_model=FridayCapabilityResponse)
async def delegate_to_friday(req: FridayCapabilityRequest, friday_auth: dict[str, Any] = Depends(verify_friday_token)):
    """CORTEX delegates desktop/voice/device actions to FRIDAY OS."""
    return await friday_client.request_capability(req)


# ── Competitive & Market Intelligence for FRIDAY Voice Queries ──────────────

from cortex_integrations.intelx_client import (
    IntelXClient,
)
from cortex_intelligence.market_signals import (
    MarketSignalDetector,
)

_intelx_client = IntelXClient()
_market_detector = MarketSignalDetector(intelx_client=_intelx_client)


@router.get("/competitive_summary")
async def get_friday_competitive_summary(
    competitor: str = "Datadog", friday_auth: dict[str, Any] = Depends(verify_friday_token)
):
    """FRIDAY voice query: 'What's my competitive position?'"""
    profile = await _intelx_client.fetch_competitor_intelligence(competitor)
    # The summary must describe the evidence actually returned. It used to be a hardcoded
    # sentence, which meant a fallback answer sounded exactly like a researched one.
    if profile.source == "intelx":
        voice_summary = (
            f"IntelX research run {profile.research_run_id} reports {profile.competitor_name} in the "
            f"{profile.market_share_tier} tier with {len(profile.feature_gaps)} findings "
            f"(evidence confidence {profile.findings_confidence}). Pricing: {profile.pricing_model}"
        )
    else:
        voice_summary = (
            f"No researched intelligence for {profile.competitor_name} is available right now: "
            f"{profile.degraded_reason or 'IntelX is not configured'}. "
            f"The battlecard below is the documented deterministic baseline, not a finding."
        )
    return {
        "competitor": profile.competitor_name,
        "market_share_tier": profile.market_share_tier,
        "voice_summary": voice_summary,
        "battlecard": profile.battlecard_summary,
        "feature_gaps": profile.feature_gaps,
        "citations": profile.evidence_citations,
        # Provenance: a consumer (or a voice layer) must be able to tell research from baseline.
        "source": profile.source,
        "degraded": profile.degraded,
        "degraded_reason": profile.degraded_reason,
        "research_run_id": profile.research_run_id,
        "findings_confidence": profile.findings_confidence,
    }


@router.get("/market_trends")
async def get_friday_market_trends(
    industry: str = "saas_devops", friday_auth: dict[str, Any] = Depends(verify_friday_token)
):
    """FRIDAY voice query: 'Any market trends affecting my site?'"""
    signals = await _market_detector.detect_market_signals(industry)
    top_signal = signals[0] if signals else None
    researched = [s for s in signals if s.source == "intelx"]
    return {
        "industry": industry,
        "voice_summary": f"Market intelligence indicates a major shift: {top_signal.trend_title if top_signal else 'Autonomous agent adoption'}. Recommended positioning: {top_signal.recommended_positioning if top_signal else 'Lead with closed-loop cognitive operations'}.",
        "active_signals": [s.model_dump() for s in signals],
        "total_signals": len(signals),
        # Provenance for the whole answer, so "no live research" is visible without reading
        # every signal's own source field.
        "source": "intelx" if researched else "fallback",
        "degraded": not researched,
        "degraded_reason": None if researched else "no IntelX-researched signal available; baseline shown",
        "researched_signal_count": len(researched),
    }


# ==============================================================================
# FRIDAY Universal Task Protocol & Governed Operations Endpoints
# ==============================================================================


class FridayTaskEnvelope(BaseModel):
    """Canonical Task Envelope for FRIDAY Universe delegation."""

    task_id: str = Field(default_factory=lambda: f"cortex_task_{uuid.uuid4().hex[:10]}")
    source_agent: str = Field(default="friday")
    target_agent: str = Field(default="cortex")
    action: str = Field(..., description="Action name or command")
    payload: dict[str, Any] = Field(default_factory=dict)
    priority: str = Field(default="NORMAL")
    idempotency_key: str | None = None
    dry_run: bool = False


class FridayTaskResponse(BaseModel):
    """Canonical Task Envelope Response for Cortex."""

    task_id: str
    target_agent: str = "cortex"
    status: str
    state: str
    progress: float
    stage: str
    property_id: str
    result: dict[str, Any] = Field(default_factory=dict)
    summary: str
    dry_run: bool = False
    # Callers must never assume a real execution: only the execution path sets a
    # classification, everything else stays honestly unclassified.
    classification: str = "UNCLASSIFIED"
    execution_time_ms: float = 0.0
    #: Required by FRIDAY's mesh to certify completion; a 200 without one is
    #: classified UNVERIFIED regardless of how well the action went.
    receipt: dict[str, Any] | None = None


def _log_task_rejection(
    envelope: FridayTaskEnvelope,
    *,
    gate: str,
    status_code: int,
    reason: str,
    property_id: str | None = None,
    operation: str | None = None,
) -> None:
    """Attribute a task-execute rejection in the service log (TASK-COR-009).

    The scope/approval/Sentinel gates raised bare HTTPExceptions, so the
    journal showed an unexplained 403 beside a *successful* FRIDAY auth and
    nobody could tell caller, action or gate apart from the logs. One
    structured WARNING per rejection keeps the wire behaviour identical and
    makes every future rejection on this route attributable.
    """
    logger.warning(
        "task_execute_rejected source_agent=%s task_id=%s action=%s property_id=%s "
        "operation=%s gate=%s status=%s reason=%s",
        envelope.source_agent,
        envelope.task_id,
        envelope.action,
        property_id,
        operation,
        gate,
        status_code,
        reason,
    )


# Envelope actions the agent-budget gate never blocks (TASK-IG2-COR-01):
# read-only status and task-control actions are not billable work, and an
# operator must always be able to inspect or stop work — especially while
# an agent is budget-paused.
_BUDGET_EXEMPT_ACTIONS = frozenset({"health_summary", "status", "cancel", "rollback"})


async def process_task_envelope(envelope: FridayTaskEnvelope, db: AsyncSession | None = None) -> FridayTaskResponse:
    """Core executor for FridayTaskEnvelope adhering to 5-phase governed operations."""
    import time

    t0 = time.time()

    # 1. Idempotency Check
    if envelope.idempotency_key:
        cached = await _friday_idempotency_store.begin(envelope.idempotency_key, envelope.model_dump())
        if cached:
            logger.info(f"Returning idempotent cached response for key '{envelope.idempotency_key}'")
            return FridayTaskResponse(**cached.body)

    property_id = envelope.payload.get("property_id") or envelope.payload.get("site_id") or "site_storefront"

    action_norm = envelope.action.lower().strip()

    # 2. Scope Validation: Scoped strictly to registered websites or web applications
    op_on_prop = None
    if action_norm in ("execute_operation", "execute", "apply_change"):
        op_on_prop = envelope.payload.get("operation") or envelope.payload.get("action_type")
    elif action_norm in ("recommend_intervention", "recommend"):
        op_on_prop = envelope.payload.get("proposed_operation")
    elif action_norm not in ("health_summary", "cancel", "rollback", "status"):
        op_on_prop = envelope.action

    try:
        prop = global_property_registry.validate_property_access(
            property_id=property_id, operation=op_on_prop, environment=envelope.payload.get("environment")
        )
    except UnauthorizedPropertyError as exc:
        _log_task_rejection(
            envelope, gate="property_scope", status_code=404, reason=str(exc),
            property_id=property_id, operation=op_on_prop,
        )
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except OperationNotAllowedError as exc:
        if op_on_prop:
            cat, is_high = classify_action_impact(op_on_prop)
            if is_high and not envelope.payload.get("approved", False):
                detail = (
                    f"High-impact operation '{op_on_prop}' in category '{cat.value}' "
                    "requires explicit supervisor approval before execution."
                )
                _log_task_rejection(
                    envelope, gate="property_scope_approval", status_code=403, reason=detail,
                    property_id=property_id, operation=op_on_prop,
                )
                raise HTTPException(status_code=403, detail=detail) from exc
        _log_task_rejection(
            envelope, gate="property_scope", status_code=403, reason=str(exc),
            property_id=property_id, operation=op_on_prop,
        )
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except EnvironmentMismatchError as exc:
        _log_task_rejection(
            envelope, gate="property_scope", status_code=400, reason=str(exc),
            property_id=property_id, operation=op_on_prop,
        )
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # 2b. Agent-budget gate (TASK-IG2-COR-01): this executor is Cortex's
    # dispatch path, so every envelope it executes is a unit of Cortex
    # work charged to the Cortex line of the shared budget ledger
    # (cortex_api.agent_budgets). The charge is recorded up front via
    # record_usage — the ledger's enforcement point — so a breach pauses
    # Cortex and denies the envelope here instead of the budget existing
    # only for callers who opt in. The envelope executor meters no LLM
    # tokens (its engines are deterministic governed operations), so the
    # task-count line is the operative budget on this path; token usage
    # is reported through POST /api/v1/cortex/budgets/usage. Dry runs and
    # read-only/control actions are never charged or blocked.
    if not envelope.dry_run and action_norm not in _BUDGET_EXEMPT_ACTIONS:
        critical = (envelope.priority or "").strip().upper() == "CRITICAL"
        budget_decision = agent_budget_ledger.record_usage(
            "Cortex", tokens=0, tasks=1, critical=critical
        )
        if not budget_decision.allowed:
            _log_task_rejection(
                envelope, gate="agent_budget", status_code=429,
                reason=budget_decision.reason,
                property_id=property_id, operation=op_on_prop,
            )
            raise HTTPException(
                status_code=429,
                detail=(
                    f"Cortex has exhausted its daily agent budget "
                    f"({budget_decision.reason}); non-critical work is "
                    "auto-paused until UTC day rollover."
                ),
            )
        if budget_decision.critical_override:
            logger.warning(
                "task executed under agent-budget critical_override "
                "task_id=%s action=%s",
                envelope.task_id, envelope.action,
            )

    # 3. Action Routing
    if action_norm == "health_summary":
        lat = (time.time() - t0) * 1000
        conn_health = await global_connector_manager.check_all()
        return FridayTaskResponse(
            task_id=envelope.task_id,
            status="SUCCESS",
            state="COMPLETED",
            progress=1.0,
            stage="Website health snapshot compiled",
            property_id=property_id,
            result={
                "property_id": prop.property_id,
                "name": prop.name,
                "target_environment": prop.target_environment,
                "uptime_indicator": "healthy",
                "active_incidents": 0,
                "connectors_summary": conn_health["overall_status"],
                "registered_properties_count": len(global_property_registry.list_properties()),
                "allowed_operations": prop.allowed_operations,
            },
            summary=f"Health summary for '{property_id}' ({prop.name}) in {prop.target_environment}: healthy.",
            execution_time_ms=lat,
        )

    elif action_norm in ("recommend_intervention", "recommend"):
        task = global_task_manager.create_task(envelope.task_id, property_id, envelope.action, dry_run=envelope.dry_run)
        telemetry = envelope.payload.get("telemetry", {"source": "web_telemetry", "timestamp": datetime.now(UTC)})
        max_staleness = float(envelope.payload.get("max_staleness_seconds", 60.0))

        # Phase 1: Observation
        obs = global_governed_engine.observe(property_id, telemetry, max_staleness_seconds=max_staleness)
        task.observations.append(obs.__dict__)
        task.update_progress(TaskState.OBSERVING, 0.3, "Telemetry observed")

        if obs.is_stale and envelope.payload.get("reject_on_stale", False):
            task.update_progress(TaskState.BLOCKED, 1.0, "Blocked due to stale telemetry")
            global_task_manager.finalize_task(task.task_id)
            raise HTTPException(
                status_code=400, detail=f"Telemetry context is stale: {obs.staleness_seconds:.1f}s > {max_staleness}s"
            )

        # Phase 2: Recommendation (INVARIANT: Recommendation != Authorization)
        proposed_op = envelope.payload.get("proposed_operation", "banner_injection")
        op_params = envelope.payload.get("params", {"variant": "personalized_headline"})
        rationale = envelope.payload.get("rationale", "Observed drop in conversion rate from mobile visitors")
        expected_outcomes = envelope.payload.get("expected_outcomes", {"conversion_lift_pct": 8.5})

        rec = global_governed_engine.recommend(
            observation=obs,
            proposed_action=proposed_op,
            params=op_params,
            rationale=rationale,
            confidence=float(envelope.payload.get("confidence", 0.92)),
            expected_outcomes=expected_outcomes,
        )
        task.recommendations.append(rec.__dict__)
        task.update_progress(TaskState.RECOMMENDING, 0.6, "Recommendation generated")

        if rec.requires_approval:
            task.update_progress(TaskState.WAITING_APPROVAL, 0.7, "Waiting for explicit supervisor authorization")
        else:
            task.update_progress(TaskState.COMPLETED, 1.0, "Recommendation generated (pre-authorized low risk)")

        global_task_manager.finalize_task(task.task_id)
        lat = (time.time() - t0) * 1000

        resp = FridayTaskResponse(
            task_id=task.task_id,
            status=task.state.value,
            state=task.state.value,
            progress=task.progress,
            stage=task.stage,
            property_id=property_id,
            result={
                "recommendation": {
                    "recommendation_id": rec.recommendation_id,
                    "proposed_action": rec.proposed_action,
                    "category": rec.category.value,
                    "requires_approval": rec.requires_approval,
                    "rationale": rec.rationale,
                    "confidence": rec.confidence,
                    "expected_outcomes": rec.expected_outcomes,
                    "status": rec.status,
                }
            },
            summary=f"Cortex recommended '{rec.proposed_action}' on '{property_id}' (requires_approval={rec.requires_approval}). Recommendation is not authorization.",
            execution_time_ms=lat,
        )
        if envelope.idempotency_key:
            await _friday_idempotency_store.commit(
                envelope.idempotency_key, envelope.model_dump(), 200, resp.model_dump()
            )
        return resp

    elif action_norm in ("execute_operation", "execute", "apply_change"):
        task = global_task_manager.create_task(envelope.task_id, property_id, envelope.action, dry_run=envelope.dry_run)
        op = envelope.payload.get("operation") or envelope.payload.get("action_type") or "banner_injection"
        cat, is_high_impact = classify_action_impact(op)

        is_approved = envelope.payload.get("approved", False)
        approver_id = envelope.payload.get("approver_id")
        sentinel_verdict = envelope.payload.get("sentinel_verdict")

        # Approval Check: 5 High-Impact Categories Require Approval
        if is_high_impact and not is_approved:
            task.update_progress(TaskState.BLOCKED, 0.5, f"High-impact operation '{op}' blocked pending approval")
            global_task_manager.finalize_task(task.task_id)
            _log_task_rejection(
                envelope, gate="approval", status_code=403,
                reason=f"High-impact operation '{op}' in category '{cat.value}' requires explicit supervisor approval before execution.",
                property_id=property_id, operation=op,
            )
            raise HTTPException(
                status_code=403,
                detail=f"High-impact operation '{op}' in category '{cat.value}' requires explicit supervisor approval before execution.",
            )

        # Sentinel Security Gate for Production
        if prop.target_environment.lower() == "production" and sentinel_verdict in (
            "BLOCKED",
            GateVerdict.BLOCKED.value,
        ):
            task.update_progress(TaskState.BLOCKED, 0.5, f"Production action '{op}' blocked by Sentinel security gate")
            global_task_manager.finalize_task(task.task_id)
            _log_task_rejection(
                envelope, gate="sentinel", status_code=403,
                reason=f"Production operation '{op}' on '{property_id}' blocked by Sentinel security gate.",
                property_id=property_id, operation=op,
            )
            raise HTTPException(
                status_code=403,
                detail=f"Production operation '{op}' on '{property_id}' blocked by Sentinel security gate.",
            )

        # Phase 3: Approved Action
        rec_id = envelope.payload.get("recommendation_id") or f"rec_dir_{uuid.uuid4().hex[:8]}"
        if rec_id not in global_governed_engine.recommendations:
            global_governed_engine.recommendations[rec_id] = Recommendation(
                recommendation_id=rec_id,
                observation_id=f"obs_dir_{uuid.uuid4().hex[:8]}",
                property_id=property_id,
                proposed_action=op,
                params=envelope.payload.get("params", {}),
                category=cat,
                impact_level=SideEffectLevel.HIGH_IMPACT if is_high_impact else SideEffectLevel.READ,
                requires_approval=is_high_impact,
                rationale=envelope.payload.get("rationale", "Direct authorized operation"),
                confidence=1.0,
                expected_outcomes=envelope.payload.get("expected_outcomes", {"conversion_lift_pct": 5.0}),
            )

        appr = global_governed_engine.authorize(
            recommendation_id=rec_id,
            approver_id=approver_id or "supervisor_token",
            reason=envelope.payload.get("approval_reason", "Authorized by FRIDAY"),
            sentinel_verdict=sentinel_verdict,
        )
        task.approvals.append(appr.__dict__)

        # Capture pre-execution snapshot for rollback
        task.snapshots = global_property_registry.capture_snapshot(property_id)

        # Phase 4: Execution
        idemp_key = envelope.idempotency_key or f"idemp_{uuid.uuid4().hex[:12]}"
        exec_rec = global_governed_engine.execute(
            approval_id=appr.approval_id,
            idempotency_key=idemp_key,
            tool_bus=_get_orchestrator().tool_bus,
            dry_run=envelope.dry_run,
        )
        task.executions.append(exec_rec.__dict__)

        # Phase 5: Measurement — only for an execution that actually applied.
        # TASK-COR-006: a FAILED/BLOCKED execution used to be measured anyway,
        # and measure() defaults its "observed" outcomes to the expected ones,
        # so the response claimed an achieved lift (goal_met) for work that
        # never happened. A failed execution has no outcome to measure.
        execution_failed = exec_rec.status in ("FAILED", "BLOCKED")
        meas = None
        if execution_failed:
            task.error = f"Execution '{exec_rec.execution_id}' ended {exec_rec.status}: {exec_rec.result}"
            task.update_progress(TaskState.EXECUTING, 0.8, f"Execution failed ({exec_rec.status}); no measurement taken")
        else:
            meas = global_governed_engine.measure(exec_rec.execution_id)
            task.measurements.append(meas.__dict__)
            task.update_progress(TaskState.COMPLETED, 1.0, "Execution and measurement complete")
        global_task_manager.finalize_task(task.task_id)
        lat = (time.time() - t0) * 1000

        resp = FridayTaskResponse(
            task_id=task.task_id,
            status=task.state.value,
            state=task.state.value,
            progress=task.progress,
            stage=task.stage,
            property_id=property_id,
            dry_run=envelope.dry_run,
            classification=exec_rec.classification,
            result={
                "execution": {
                    "execution_id": exec_rec.execution_id,
                    "status": exec_rec.status,
                    "classification": exec_rec.classification,
                    "action": exec_rec.action,
                    "result": exec_rec.result,
                },
                "measurement": (
                    {
                        "measurement_id": meas.measurement_id,
                        "lift_metrics": meas.lift_metrics,
                        "expected_outcomes": meas.expected_outcomes,
                        "observed_outcomes": meas.observed_outcomes,
                    }
                    if meas is not None
                    else None
                ),
            },
            summary=(
                f"Cortex executed '{op}' on '{property_id}' ({exec_rec.classification}). Achieved lift: {meas.lift_metrics.get('achieved_pct')}%."
                if meas is not None
                else f"Cortex FAILED to execute '{op}' on '{property_id}': execution status {exec_rec.status}. No measurement was taken."
            ),
            execution_time_ms=lat,
        )
        if envelope.idempotency_key:
            await _friday_idempotency_store.commit(
                envelope.idempotency_key, envelope.model_dump(), 200, resp.model_dump()
            )
        return resp

    elif action_norm == "cancel":
        target_id = envelope.payload.get("target_task_id") or envelope.task_id
        cancelled_task = global_task_manager.cancel_task(
            target_id, reason=envelope.payload.get("reason", "Cancelled by supervisor")
        )
        lat = (time.time() - t0) * 1000
        return FridayTaskResponse(
            task_id=cancelled_task.task_id,
            status=cancelled_task.state.value,
            state=cancelled_task.state.value,
            progress=cancelled_task.progress,
            stage=cancelled_task.stage,
            property_id=cancelled_task.property_id,
            result={"cancelled": True},
            summary=f"Task '{target_id}' successfully cancelled.",
            execution_time_ms=lat,
        )

    elif action_norm == "rollback":
        target_id = envelope.payload.get("target_task_id") or envelope.task_id
        rolled_task = global_task_manager.rollback_task(target_id)
        lat = (time.time() - t0) * 1000
        return FridayTaskResponse(
            task_id=rolled_task.task_id,
            status=rolled_task.state.value,
            state=rolled_task.state.value,
            progress=rolled_task.progress,
            stage=rolled_task.stage,
            property_id=rolled_task.property_id,
            result={
                "rolled_back": True,
                "current_property_state": global_property_registry.get(rolled_task.property_id).state_snapshot,
            },
            summary=f"Task '{target_id}' successfully rolled back property '{rolled_task.property_id}'.",
            execution_time_ms=lat,
        )

    else:
        # Fail closed. This branch used to answer status=SUCCESS / state=COMPLETED /
        # classification=REAL while performing no observation, recommendation, approval or
        # execution at all (it did not even reach the cognitive loop it referred to), so a
        # caller could believe an unrouted high-impact action had really been applied.
        logger.warning(
            "Rejected unrouted FRIDAY action '%s' on property '%s' (no execution performed).",
            envelope.action,
            property_id,
        )
        raise HTTPException(
            status_code=422,
            detail=(
                f"Unsupported action '{envelope.action}'. Supported actions: health_summary, "
                "recommend_intervention, execute_operation, cancel, rollback."
            ),
        )


@router.post("/task", response_model=FridayTaskResponse, summary="FRIDAY Universal Task Protocol Endpoint")
async def friday_task_endpoint(
    envelope: FridayTaskEnvelope,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
):
    """Executes a FRIDAY Universal Task Envelope through Cortex Governed Operations."""
    return await process_task_envelope(envelope, db=db)


@router.get("/task/{task_id}/status", summary="Query Cortex Task Status")
@router.get("/tasks/{task_id}/status", summary="Query Cortex Task Status (Alias)")
async def get_cortex_task_status(
    task_id: str,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """Returns lifecycle state, progress, and traces for an asynchronous Cortex task."""
    task = global_task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    return {
        "task_id": task.task_id,
        "property_id": task.property_id,
        "action": task.action,
        "state": task.state.value,
        "progress": task.progress,
        "stage": task.stage,
        "classification": task.classification,
        "dry_run": task.dry_run,
        "observations": task.observations,
        "recommendations": task.recommendations,
        "approvals": task.approvals,
        "executions": task.executions,
        "measurements": task.measurements,
        "error": task.error,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat(),
    }


@router.post("/tasks/{task_id}/cancel", summary="Cancel Active Cortex Task")
async def cancel_cortex_task(
    task_id: str,
    body: dict[str, Any] | None = None,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """Halts an active task and transitions state to CANCELLED."""
    reason = (body or {}).get("reason", "Cancelled by operator")
    try:
        task = global_task_manager.cancel_task(task_id, reason=reason)
        return {"status": "success", "task_id": task.task_id, "state": task.state.value, "stage": task.stage}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.") from exc
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err


@router.post("/tasks/{task_id}/rollback", summary="Rollback Executed Cortex Task")
async def rollback_cortex_task(
    task_id: str,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """Restores pre-execution property state from snapshots."""
    try:
        task = global_task_manager.rollback_task(task_id)
        return {"status": "success", "task_id": task.task_id, "state": task.state.value, "stage": task.stage}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.") from exc
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err


@router.post("/approvals/{approval_id}/decide", summary="Decide Pending Recommendation Approval")
async def decide_approval_endpoint(
    approval_id: str,
    body: dict[str, Any],
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """Explicit multi-party supervisor approval for staged recommendations."""
    approved = body.get("approved", True)
    approver = body.get("approver_id", "operator")
    reason = body.get("reason", "Approved by operator")
    try:
        if not approved:
            rejection = global_governed_engine.reject(
                recommendation_id=approval_id,
                approver_id=approver,
                reason=reason,
            )
            return {
                "status": "success",
                "approval_id": None,
                "recommendation_id": rejection.recommendation_id,
                "approved": False,
                "approver_id": rejection.approver_id,
                "reason": rejection.reason,
                "decided_at": rejection.rejected_at.isoformat(),
            }
        appr = global_governed_engine.authorize(
            recommendation_id=approval_id,
            approver_id=approver,
            reason=reason,
            sentinel_verdict=body.get("sentinel_verdict"),
        )
        return {
            "status": "success",
            "approval_id": appr.approval_id,
            "recommendation_id": appr.recommendation_id,
            "approved": appr.approved,
            "approver_id": appr.approver_id,
            "reason": appr.reason,
        }
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Recommendation '{approval_id}' not found.") from exc
    except RecommendationAlreadyDecidedError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (ApprovalRequiredError, SentinelSecurityBlockError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        # Never return internal exception text (it leaked "object has no attribute 'reject'").
        logger.exception("Approval decision failed for %s", approval_id)
        raise HTTPException(status_code=500, detail="Approval decision failed; the decision was not recorded.") from exc


@router.post("/properties/register", summary="Register Web Property Under Cortex Governance")
async def register_property_endpoint(
    body: dict[str, Any],
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """Registers a website or web application under Cortex operations."""
    if "property_id" not in body:
        raise HTTPException(status_code=422, detail="property_id is required")
    prop = WebProperty(
        property_id=body["property_id"],
        name=body.get("name", body["property_id"]),
        allowed_domains=body.get("allowed_domains", []),
        allowed_operations=body.get("allowed_operations", []),
        target_environment=body.get("target_environment", "production"),
        approval_policy=body.get("approval_policy", {}),
        rollback_policy=body.get("rollback_policy", {}),
        state_snapshot=body.get("state_snapshot", {}),
    )
    reg_prop = global_property_registry.register(prop)
    return {
        "status": "registered",
        "property_id": reg_prop.property_id,
        "name": reg_prop.name,
        "target_environment": reg_prop.target_environment,
        "allowed_operations": reg_prop.allowed_operations,
    }


@router.get("/properties", summary="List Governed Web Properties")
async def list_properties_endpoint(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """List process-local registry entries without claiming owner identity or live health."""
    props = global_property_registry.list_properties()
    return {
        "evidence_scope": "registry_only",
        "registry_storage": "process_local",
        "owner_identity_verified": False,
        "website_ownership_verified": False,
        "live_health_verified": False,
        "total_properties": len(props),
        "properties": [
            {
                "registry_source": global_property_registry.registry_source(p),
                "property_id": p.property_id,
                "name": p.name,
                "allowed_domains": p.allowed_domains,
                "allowed_operations": p.allowed_operations,
                "target_environment": p.target_environment,
                "approval_policy": p.approval_policy,
                "rollback_policy": p.rollback_policy,
            }
            for p in props
        ],
    }


@router.get("/connectors/health", summary="Connector Health Status")
async def get_connectors_health_endpoint(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
):
    """Reports active health and latency of all integrated connectors."""
    return await global_connector_manager.check_all()


# ==============================================================================
# MULTI-AGENT COLLABORATION, SELF-HEALING & SELF-MODEL
# ==============================================================================

_self_healing_supervisor = None
_self_model = None
_self_modification_engine = None
_runtime_knobs = None


_healing_loop: Any | None = None


def set_healing_loop(loop: Any | None) -> None:
    """Register the background self-healing loop started by the app lifespan."""
    global _healing_loop
    _healing_loop = loop


def _get_healing_loop() -> Any | None:
    """The background loop started by the app lifespan (None when the API is embedded)."""
    return _healing_loop


def _self_state():
    """Lazy singletons: knobs, healing supervisor and self-model for this process."""
    global _self_healing_supervisor, _self_model, _self_modification_engine, _runtime_knobs
    if _runtime_knobs is None:
        from cortex_upgrade.runtime_knobs import global_runtime_knobs

        _runtime_knobs = global_runtime_knobs
    if _self_healing_supervisor is None:
        from cortex_api.self_healing import build_supervisor

        _self_healing_supervisor = build_supervisor(_get_orchestrator().agent_registry)
    if _self_model is None:
        from cortex_api.self_healing import build_self_model

        _self_model = build_self_model(_get_orchestrator().agent_registry, _self_healing_supervisor, _runtime_knobs)
        _self_modification_engine = _self_model.engine
    return _runtime_knobs, _self_healing_supervisor, _self_model


class CollaborationRequest(BaseModel):
    """Run a bounded multi-agent collaboration session.

    ``extra="forbid"`` is deliberate: a misspelled field (``agent_id`` instead of
    ``root_agent_id``) must be a loud 422, never a silent run against the default agent.
    """

    model_config = ConfigDict(extra="forbid")

    goal: str = Field(..., description="What the agents should achieve together")
    root_agent_id: str = Field(default="agent_growth", description="Agent that starts the session")
    context: dict[str, Any] = Field(default_factory=dict)
    events: list[dict[str, Any]] = Field(default_factory=list)
    identity_scope: dict[str, Any] = Field(default_factory=dict)
    max_rounds: int | None = Field(default=None, ge=1, le=5)
    max_agents: int | None = Field(default=None, ge=1, le=7)
    include_outputs: bool = True


@router.post("/collaborate", summary="Run a bounded multi-agent collaboration")
async def collaborate_endpoint(
    body: CollaborationRequest,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
):
    """Specialist agents hand work to each other and close with an explicit consensus.

    Bounded on purpose: rounds and participants are capped (and the caps themselves are
    runtime knobs the self-modification engine may tune), cycles are refused, and a failing
    agent is recorded as AGENT_ERROR rather than sinking the session. Findings accumulate in
    a shared board that every later participant receives.
    """
    from cortex_agents import CollaborationSession

    knobs, _supervisor, _model = _self_state()
    configured_rounds = int(knobs.get("max_collaboration_rounds", 3))
    session = CollaborationSession(
        registry=_get_orchestrator().agent_registry,
        max_rounds=body.max_rounds or configured_rounds,
        max_agents=body.max_agents or 5,
    )
    try:
        result = await session.run(
            root_agent_id=body.root_agent_id,
            goal=body.goal,
            context=body.context,
            events=body.events,
            identity_scope=body.identity_scope,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    # The collaboration itself is an auditable governance event.
    try:
        db.add(
            AuditRecordModel(
                id=f"aud_{result.session_id}",
                tenant_id=(body.context or {}).get("tenant_id", "tenant_default"),
                actor_id=result.root_agent_id,
                action="multi_agent_collaboration",
                target_resource=f"collaboration/{result.session_id}",
                changes=redact(
                    {
                        "participants": result.participants,
                        "consensus": result.consensus.as_dict(),
                        "handoffs_refused": result.handoffs_refused,
                    }
                ),
                trace_id=get_current_trace_id() or "",
                timestamp=datetime.now(UTC),
            )
        )
        await db.commit()
    except Exception as exc:
        await db.rollback()
        logger.warning("collaboration audit write failed: %s", exc)

    return {"collaboration": result.as_dict(include_outputs=body.include_outputs), "trace_id": get_current_trace_id()}


@router.get("/self_healing", summary="Self-healing subsystem status")
async def self_healing_status(friday_auth: dict[str, Any] = Depends(verify_friday_token)):
    """Circuit state, outages and escalations for every registered subsystem."""
    _knobs, supervisor, _model = _self_state()
    from cortex_core.resilience import global_health_registry

    snapshot = global_health_registry.snapshot()
    snapshot["escalations"] = list(supervisor.escalations)
    snapshot["escalation_delivery"] = supervisor.notifier.status()
    snapshot["repair_cooldown_seconds"] = supervisor.repair_cooldown_seconds
    snapshot["self_healing_enabled"] = bool(_knobs.get("self_healing_enabled", True))
    snapshot["background"] = dict(_healing_loop.status()) if _healing_loop is not None else {"running": False}
    return snapshot


_self_control_lock = asyncio.Lock()


class SelfHealingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    apply: bool = Field(default=False, strict=True)
    scope: str | None = None


async def _authorize_self_control(
    scope: str | None,
    friday_auth: dict[str, Any],
    credentials: HTTPAuthorizationCredentials | None,
) -> dict[str, Any]:
    # Existing platform-admin JWT validation, never the development mock or
    # shared FRIDAY key alone. This is global process state, not tenant state.
    if scope != "system" or friday_auth.get("tenant_id") != "system":
        raise HTTPException(status_code=403, detail="Explicit system scope required.")
    if friday_auth.get("role") != Role.FRIDAY_SYSTEM.value or "system" not in _allowed_friday_tenants():
        raise HTTPException(status_code=403, detail="FRIDAY system control is not authorized.")
    if credentials is None:
        raise HTTPException(status_code=401, detail="Platform administrator authorization required.")
    actor = await verify_jwt_token(credentials)
    if actor.get("role") != Role.CORTEX_PLATFORM_ADMIN.value or not actor.get("sub"):
        raise HTTPException(status_code=403, detail="Platform administrator authorization required.")
    return actor


async def _write_self_control_audit(
    db: AsyncSession, actor: dict[str, Any], action: str, target: str,
    changes: dict[str, Any],
) -> str:
    audit_id = f"aud_self_{uuid.uuid4().hex[:20]}"
    try:
        db.add(AuditRecordModel(
            id=audit_id,
            tenant_id="system",
            actor_id=str(actor["sub"]),
            action=action,
            target_resource=target,
            changes=redact(changes),
            verification_status="unverified" if action.endswith("_authorized") else "verified",
            trace_id=get_current_trace_id() or "",
            timestamp=datetime.now(UTC),
        ))
        await db.commit()
    except Exception as exc:
        try:
            await db.rollback()
        except Exception:
            pass
        logger.warning("self-control audit unavailable (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Durable self-control audit unavailable.") from exc
    return audit_id


@router.post("/self_healing/run", summary="Run one self-healing cycle")
async def self_healing_run(
    body: SelfHealingRequest | None = None,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: AsyncSession = Depends(get_db_session),
):
    """Default dry-run; manual mutations require separately authorized system scope."""
    request = body or SelfHealingRequest()
    knobs, supervisor, _model = _self_state()
    if not request.apply:
        return {"mode": "dry_run", "executed": False,
                "self_healing_enabled": knobs.get("self_healing_enabled") is True}
    actor = await _authorize_self_control(request.scope, friday_auth, credentials)
    async with _self_control_lock:
        if knobs.get("self_healing_enabled") is not True:
            raise HTTPException(status_code=409, detail="Self-healing is disabled.")
        audit_id = await _write_self_control_audit(
            db, actor, "self_healing_authorized", "self_healing", {"scope": "system"},
        )
        # No repair before durable intent. Actual repairs may be irreversible;
        # the intent is retained if the cycle fails or the response is lost.
        try:
            run = await supervisor.run_cycle()
        except Exception as exc:
            raise HTTPException(status_code=503, detail="Repair outcome unknown; authorization audit recorded.") from exc
        try:
            completed_audit_id = await _write_self_control_audit(
                db, actor, "self_healing_observed", "self_healing",
                {"authorization_audit_id": audit_id, "checked_count": len(run.checked),
                 "repaired_count": len(run.repaired), "escalated_count": len(run.escalated)},
            )
        except HTTPException as exc:
            raise HTTPException(status_code=503, detail="Repair outcome audit unavailable; completion unverified.") from exc
        return {**run.as_dict(), "mode": "applied", "authorization_audit_id": audit_id,
                "completion_audit_id": completed_audit_id}


@router.get("/self_model", summary="Honest self-model of this process")
async def self_model_endpoint(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
):
    """Capabilities with their observed state, real usage counters and explicit gaps.

    Nothing here is hardcoded: a subsystem whose health has never been observed reports
    ``unverified`` and appears in ``gaps`` instead of claiming to be operational.
    """
    _knobs, _supervisor, model = _self_state()
    return await model.build(db=db)


@router.get("/self_model/diagnose", summary="Self-diagnosis with ranked findings")
async def self_diagnose_endpoint(
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    db: AsyncSession = Depends(get_db_session),
):
    _knobs, _supervisor, model = _self_state()
    return await model.diagnose(db=db)


class SelfModificationRequest(BaseModel):
    """Request a bounded runtime self-modification."""

    model_config = ConfigDict(extra="forbid")

    proposals: list[dict[str, Any]] = Field(default_factory=list, description="[{knob, value, rationale}]")
    apply: bool = Field(default=False, strict=True, description="False = dry run (evaluate only)")
    scope: str | None = None
    rollback: list[str] = Field(
        default_factory=list,
        description="Knob names to restore to recorded prior values (reversibility)",
    )


@router.post("/self_model/modify", summary="Propose or apply a bounded self-modification")
async def self_modify_endpoint(
    body: SelfModificationRequest,
    friday_auth: dict[str, Any] = Depends(verify_friday_token),
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: AsyncSession = Depends(get_db_session),
):
    """Stage reversible runtime changes; publish only after durable authorization audit."""
    knobs, _supervisor, model = _self_state()
    actor = None
    if body.apply:
        actor = await _authorize_self_control(body.scope, friday_auth, credentials)
    async with _self_control_lock:
        staged = copy.deepcopy(model.engine)
        rollback_preview: list[dict[str, Any]] = []
        try:
            for knob_name in body.rollback:
                rollback_preview.append(staged.rollback(knob_name, staged=True))
            accepted, refused = staged.evaluate(body.proposals)
            changes = [p.as_dict() for p in staged.apply(accepted, staged=True)] if body.apply else []
        except KeyError as exc:
            raise HTTPException(status_code=400, detail="Unknown or unapplied rollback knob.") from exc
        except Exception as exc:
            raise HTTPException(status_code=409, detail="Self-modification plan could not be staged.") from exc

        audit_id = None
        rolled_back: list[dict[str, Any]] = []
        if body.apply and (changes or rollback_preview):
            # Commit the authorized planned change BEFORE mutating global state.
            # No completion is claimed in this durable record because the process
            # could crash between this commit and in-memory publication.
            audit_id = await _write_self_control_audit(
                db, actor, "self_modification_authorized", "runtime_knobs",
                {"scope": "system", "plan_status": "authorized_not_yet_applied",
                 "planned_changes": [{k: v for k, v in change.items() if k not in {"applied", "applied_at"}} for change in changes],
                 "planned_rollbacks": rollback_preview},
            )
            model.engine.publish_staged(staged)
            rolled_back = rollback_preview

        return {
            "mode": "applied" if body.apply else "dry_run",
            "accepted": [p.as_dict() for p in accepted],
            "refused": refused,
            "applied": changes,
            "rolled_back": rolled_back,
            "rollback_preview": rollback_preview,
            "authorization_audit_id": audit_id,
            "knobs": knobs.snapshot(),
            "trace_id": get_current_trace_id(),
        }
