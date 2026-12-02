"""
Data Models for FORGE Self-Improvement Engine.
"""

from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from enum import Enum
import hashlib
from uuid import uuid4

from pydantic import BaseModel, Field


def deterministic_proposal_id(*parts: str) -> str:
    """Stable proposal id from identity fields.

    The same identity regenerates the same id across calls and across
    restarts, so an approval recorded against a prop id stays applyable
    after the engine restarts. Engine proposals are keyed by
    (root_cause_cluster, affected_component); research proposals by
    (root_cause_cluster, finding id).
    """
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()
    return f"prop_{digest[:12]}"


class ProposalStatus(str, Enum):
    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    APPLIED = "APPLIED"
    REJECTED = "REJECTED"


class ImprovementProposal(BaseModel):
    """Structured self-improvement proposal generated from failure pattern mining."""

    # Random fallback for ad-hoc proposals without an identity. The engine
    # and research paths pass an explicit deterministic id (see
    # deterministic_proposal_id) so the same cluster/finding regenerates
    # the same id across calls and restarts.
    id: str = Field(default_factory=lambda: f"prop_{uuid4().hex[:8]}")
    title: str
    description: str
    root_cause_cluster: str
    affected_component: str
    proposed_remediation: str
    status: ProposalStatus = ProposalStatus.PROPOSED
    evidence_task_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    applied_at: datetime | None = None


class SelfImprovementReport(BaseModel):
    """Aggregate report on historical failure analysis and active improvement proposals."""

    analysis_period_days: int = 7
    total_tasks_analyzed: int = 0
    total_failures_identified: int = 0
    failure_clusters: dict[str, int] = Field(default_factory=dict)
    proposals: list[ImprovementProposal] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
