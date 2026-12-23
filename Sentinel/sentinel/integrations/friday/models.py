"""FRIDAY Integration Contract Models, Enhanced Delegation, and Summarizer Service.

Provides:
1. Extended FridayDelegationRequest & FridayDelegationResponse models.
2. FridaySecurityPostureResponse, FridayAssetInventoryResponse, and FridayScheduleRequest models.
3. FridaySSEEvent types: task_started, phase_changed, finding_detected, approval_required, task_completed, task_failed.
4. Deterministic Human-Readable Summarizer (LLM-independent).
5. Blocked action & blocked target tracking.
"""

from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
try:
    from enum import StrEnum
except ImportError:  # Python < 3.11: behaviour-identical fallback
    from enum import Enum as _StrEnumBase

    class StrEnum(str, _StrEnumBase):
        """Stand-in for enum.StrEnum (3.11+) on older interpreters."""

        __str__ = str.__str__
        __format__ = str.__format__

        @staticmethod
        def _generate_next_value_(name, start, count, last_values):
            return name.lower()
from typing import Any

from pydantic import BaseModel, Field

from sentinel.core.models import Finding, FindingStatus, SeverityLevel, Task, TaskStatus


class FridayPriority(StrEnum):
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class FridaySourceSystem(StrEnum):
    NEXUS = "nexus"
    FORGE = "forge"
    TRADING_BOT = "trading_bot"
    OTHER = "other"


class FridayCapability(StrEnum):
    SECURITY_ASSESSMENT = "sentinel.security_assessment"
    RECONNAISSANCE = "sentinel.reconnaissance"
    INCIDENT_INVESTIGATION = "sentinel.incident_investigation"


class FridayRequestedOutput(StrEnum):
    TECHNICAL_AND_EXECUTIVE = "technical_and_executive"
    SUMMARY = "summary"
    DETAILED_REPORT = "detailed_report"
    ALERT = "alert"
    REMEDIATION_PLAN = "remediation_plan"


class FridayTargetPayload(BaseModel):
    type: str = "domain"
    value: str


class FridayContext(BaseModel):
    asset_type: str = "web_application"
    source_system: str = "nexus"  # nexus | forge | trading_bot | other
    related_incident_id: str | None = None


class FridayPolicyContext(BaseModel):
    """Advisory context provided by FRIDAY.

    IMPORTANT: This context is strictly advisory. It cannot override Sentinel's
    hard policy boundaries, scope limits, or authorization requirements.
    """
    environment: str = "production"
    authorization_reference: str | None = None
    constraints: dict[str, Any] = Field(default_factory=dict)
    is_advisory: bool = True


class FridayDelegationRequest(BaseModel):
    """Extended, versioned delegation request contract from FRIDAY."""
    version: str = "2.0.0"
    schema_version: str = "2.0.0"
    friday_request_id: str = Field(default_factory=lambda: f"fri-req-{int(datetime.now(UTC).timestamp())}")
    task_id: str | None = None
    source_agent: str | None = None
    target_agent: str | None = None
    action: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    target: FridayTargetPayload | str | None = None
    targets: list[FridayTargetPayload] = Field(default_factory=list)
    mode: str = "assessment"
    scope: dict[str, Any] | None = None  # Explicit AssessmentScope object
    scope_override: dict[str, Any] | None = None
    priority: FridayPriority = FridayPriority.NORMAL
    context: FridayContext = Field(default_factory=FridayContext)
    webhook_url: str | None = None
    capability: FridayCapability = FridayCapability.SECURITY_ASSESSMENT
    objective: str = "Autonomous Security Assessment"
    requested_output: FridayRequestedOutput = FridayRequestedOutput.TECHNICAL_AND_EXECUTIVE
    policy_context: FridayPolicyContext = Field(default_factory=FridayPolicyContext)
    time_budget_seconds: int | None = None
    resource_constraints: dict[str, Any] = Field(default_factory=dict)


class BlockedTargetRecord(BaseModel):
    target: str
    reason: str
    policy_dimension: str = "scope"


class FridayDelegationResponse(BaseModel):
    """Enhanced response contract returned to FRIDAY."""
    sentinel_task_id: str
    task_id: str  # Backwards-compatibility alias
    delegation_id: str
    friday_request_id: str
    status: str
    initial_phase: str = "RECONNAISSANCE"
    estimated_duration: str = "5-10 minutes"
    blocked_targets: list[BlockedTargetRecord] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    stream_url: str


class BlockedActionRecord(BaseModel):
    action_type: str
    target: str
    reason: str
    policy_dimension: str = "scope_or_approval"


class FridayResultPayload(BaseModel):
    delegation_id: str
    task_id: str
    task_status: str  # completed | blocked | partially_completed | failed | cancelled
    progress_percentage: float
    findings: list[dict[str, Any]] = Field(default_factory=list)
    evidence_references: list[str] = Field(default_factory=list)
    evidence_hashes: dict[str, str] = Field(default_factory=dict)  # evidence_id -> sha256_hash
    blocked_actions: list[BlockedActionRecord] = Field(default_factory=list)
    remediation_recommendations: list[dict[str, Any]] = Field(default_factory=list)
    report_artifacts: dict[str, str] = Field(default_factory=dict)
    human_summary: str


class FridaySSEEvent(BaseModel):
    event_type: str  # task_started | phase_changed | step_started | finding_detected | approval_required | task_completed | task_failed | task_blocked | task_cancelled
    task_id: str
    phase: str
    progress_percentage: float = 0.0
    current_step: str | None = None
    active_target: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    finding: dict[str, Any] | None = None
    approval: dict[str, Any] | None = None
    blocked_action: dict[str, Any] | None = None
    reason: str | None = None
    summary: str | None = None


class OpenFindingsBySeverity(BaseModel):
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0


class FridaySecurityPostureResponse(BaseModel):
    overall_posture_score: float  # finding-deduction estimate, not measured security
    # Finding-deduction estimates only; a missing domain was not measured.
    per_domain_scores: dict[str, float] = Field(default_factory=dict)
    open_findings_by_severity: OpenFindingsBySeverity = Field(default_factory=OpenFindingsBySeverity)
    most_critical_finding: dict[str, Any] | None = None
    last_scan_times: dict[str, str] = Field(default_factory=dict)
    trend: str = "unknown"  # improving | stable | degrading | unknown
    trend_basis: str = "no_historical_comparison"
    # TASK-SEN-001: a score of 100 derived from an EMPTY findings store is
    # absence of evidence, not evidence of security. Disclose the basis so
    # consumers (FRIDAY's answers included) cannot present it as a measured
    # posture.
    posture_basis: str = "no_findings_recorded"  # recorded_findings | no_findings_recorded
    targets_scanned: int = 0  # only independently verified scan coverage
    targets_observed: int = 0
    scan_coverage_verified: bool = False


class FridayAssetInventoryItem(BaseModel):
    target: str
    asset_type: str
    status: str  # unknown | vulnerable | critical | unscanned
    open_finding_count: int = 0
    last_assessed_at: str | None = None  # legacy name: latest finding observation
    assessment_basis: str = "unknown"


class FridayAssetInventoryResponse(BaseModel):
    total_assets: int
    assets: list[FridayAssetInventoryItem]


class FridayScheduleFrequency(StrEnum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class FridayScheduleNotifyOn(StrEnum):
    CRITICAL_ONLY = "critical_only"
    ALL_FINDINGS = "all_findings"
    COMPLETION = "completion"


class FridayScheduleRequest(BaseModel):
    target: FridayTargetPayload | str
    frequency: FridayScheduleFrequency = FridayScheduleFrequency.DAILY
    mode: str = "assessment"
    notify_on: FridayScheduleNotifyOn = FridayScheduleNotifyOn.ALL_FINDINGS


class FridayScheduleResponse(BaseModel):
    schedule_id: str
    target: str
    frequency: str
    mode: str
    notify_on: str
    status: str = "active"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class FridaySummarizer:
    """Generates concise, deterministic handoff summaries for FRIDAY with zero LLM required."""

    @classmethod
    def generate_summary(
        cls,
        task: Task,
        findings: list[Finding],
        blocked: list[BlockedActionRecord],
    ) -> str:
        # Findings in the ledger are not all verified and some are closed.
        # Do not treat requested targets as observed coverage or closed rows
        # as active risk merely because their original severity was high.
        current = [
            f for f in findings
            if f.status not in (FindingStatus.REMEDIATED, FindingStatus.FALSE_POSITIVE)
        ]
        verified = sum(f.status == FindingStatus.VERIFIED for f in findings)
        closed = len(findings) - len(current)
        crit = sum(f.severity == SeverityLevel.CRITICAL for f in current)
        high = sum(f.severity == SeverityLevel.HIGH for f in current)
        med = sum(f.severity == SeverityLevel.MEDIUM for f in current)
        low = sum(f.severity == SeverityLevel.LOW for f in current)
        info = sum(f.severity == SeverityLevel.INFO for f in current)

        if task.status in (TaskStatus.COMPLETE, TaskStatus.COMPLETED):
            status_text = "completed according to its task record"
        elif task.status == TaskStatus.EXECUTING:
            status_text = f"been executing ({task.progress_percentage}% reported progress)"
        else:
            status_text = f"recorded status '{task.status.value}'"

        summary = (
            f"Sentinel security assessment for '{task.objective}' has {status_text}. "
            f"Requested {len(task.target_set.targets)} target(s); completed target "
            "coverage is not established by this summary. "
            f"Ledger contains {len(findings)} recorded finding(s), "
            f"{verified} marked verified and {closed} remediated or false positive. "
            f"Unresolved or accepted findings (Critical: {crit}, High: {high}, "
            f"Medium: {med}, Low: {low}, Info: {info})."
        )
        if not findings:
            summary += " No findings recorded does not establish security."

        if blocked:
            summary += f" Sentinel governance blocked {len(blocked)} action(s) due to policy/scope guardrails:"
            for b in blocked:
                summary += f" [{b.action_type} on {b.target} - {b.reason} ({b.policy_dimension})]"

        if crit > 0 or high > 0:
            top_findings = [
                f for f in current if f.severity in (SeverityLevel.CRITICAL, SeverityLevel.HIGH)
            ]
            top = min(
                top_findings,
                key=lambda f: (0 if f.severity == SeverityLevel.CRITICAL else 1, -f.confidence, f.id),
            )
            summary += f" Top Risk: {top.title} on {top.target_ref} (recorded status: {top.status.value})."
            rem_text = top.remediation or "No specific remediation recorded."
            summary += f" Remediation Pointer: {rem_text}"

        return summary
