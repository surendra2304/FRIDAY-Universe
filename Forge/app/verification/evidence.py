"""
Verification Evidence and Report Models for Project FORGE.
Enforces the core principle: 'Evidence over model confidence'.
"""

from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class CheckCategory(str, Enum):
    BUILD = "build"
    LINT = "lint"
    TYPECHECK = "typecheck"
    TEST = "test"
    RUNTIME = "runtime"
    SECURITY = "security"
    FEATURE = "feature"
    PERFORMANCE = "performance"
    QUALITY = "quality"
    ACCESSIBILITY = "accessibility"


class VerificationEvidence(BaseModel):
    """Objective, verifiable artifact of a single verification check."""

    check_name: str = Field(..., description="Identifier for this check")
    category: CheckCategory = Field(..., description="Check category")
    command: str | None = Field(default=None, description="Command executed if applicable")
    exit_code: int = Field(default=0, description="Process exit code")
    passed: bool = Field(default=True, description="Whether the check passed objectively")
    duration_ms: float = Field(default=0.0, description="Execution duration in milliseconds")
    stdout: str = Field(default="", description="Captured stdout")
    stderr: str = Field(default="", description="Captured stderr")
    artifacts_inspected: list[str] = Field(default_factory=list, description="Files verified")
    issues: list[dict[str, Any]] = Field(
        default_factory=list, description="Extracted error items or warnings"
    )
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class VerificationReport(BaseModel):
    """Consolidated verification battery report for a task."""

    task_id: str
    all_passed: bool
    total_checks: int
    passed_checks: int
    failed_checks: int
    evidence: list[VerificationEvidence] = Field(default_factory=list)
    source_snapshot: dict[str, Any] | None = None
    baseline_comparison: dict[str, Any] | None = Field(
        default=None, description="Pre/post baseline regression comparison"
    )
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @property
    def failure_reasons(self) -> list[str]:
        """Extract high-level summaries of failed checks."""
        reasons = []
        for ev in self.evidence:
            if not ev.passed:
                msg = f"[{ev.category.value.upper()}] {ev.check_name}: exit={ev.exit_code}"
                if ev.stderr:
                    msg += f" - {ev.stderr.strip()[:120]}"
                reasons.append(msg)
        return reasons


class VerificationStage(str, Enum):
    BUILD = "build"
    LINT = "lint"
    TYPECHECK = "typecheck"
    UNIT_TESTS = "unit_tests"
    INTEGRATION_TESTS = "integration_tests"
    BROWSER_TESTS = "browser_tests"
    SECURITY = "security"


class VerificationStageResult(BaseModel):
    """Objective result of an individual verification stage."""

    stage: str
    command: str | None = None
    exit_code: int = 0
    passed: bool = True
    duration_ms: float = 0.0
    stdout_snippet: str = ""
    stderr_snippet: str = ""
    artifacts: list[str] = Field(default_factory=list)
    timestamp: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


class VerificationManifest(BaseModel):
    """
    Objective, canonical verification manifest covering all stages:
    build, lint, typecheck, unit/integration/browser tests, and security.
    """

    task_id: str
    source_snapshot: dict[str, Any] | None = None
    overall_status: str = "PASSED"  # PASSED, FAILED, PARTIAL_FAILURE
    all_passed: bool = True
    partial_failure: bool = False
    failure_summary: str | None = None
    # TASK-FRG-011: the authoritative build verdict stamped at
    # finalization by OrchestratorCore.apply_final_verdict (see
    # app/verification/verdict.py). None on manifests written by a bare
    # battery run that no finalization has settled yet -- a re-run
    # regenerating the manifest clears the stamp, which is how read
    # surfaces know the stamp no longer describes this manifest.
    build_verdict: str | None = None
    verdict_reasons: list[str] = Field(default_factory=list)
    superseded_checks: list[str] = Field(default_factory=list)
    total_stages: int = 0
    passed_stages: int = 0
    failed_stages: int = 0
    stages: dict[str, VerificationStageResult] = Field(default_factory=dict)
    evidence: list[VerificationEvidence] = Field(default_factory=list)
    generated_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


def build_verification_manifest(task_id: str, report: VerificationReport) -> VerificationManifest:
    """Convert every observed check to a manifest stage without dropping repeats."""
    stages_map: dict[str, VerificationStageResult] = {}
    for ev in report.evidence:
        stage_key = ev.category.value if hasattr(ev.category, "value") else str(ev.category)
        stdout_snip = ev.stdout[:500] if ev.stdout else ""
        stderr_snip = ev.stderr[:500] if ev.stderr else ""
        key = ev.check_name
        suffix = 2
        while key in stages_map:
            key = f"{ev.check_name} #{suffix}"
            suffix += 1
        stages_map[key] = VerificationStageResult(
            stage=stage_key,
            command=ev.command,
            exit_code=ev.exit_code,
            passed=ev.passed,
            duration_ms=ev.duration_ms,
            stdout_snippet=stdout_snip,
            stderr_snippet=stderr_snip,
            artifacts=ev.artifacts_inspected,
            timestamp=(
                ev.timestamp.isoformat()
                if hasattr(ev.timestamp, "isoformat")
                else str(ev.timestamp)
            ),
        )

    passed_stages = sum(1 for s in stages_map.values() if s.passed)
    failed_stages = len(stages_map) - passed_stages

    # Never let a missing or negative source report become a passing manifest.
    all_passed = bool(stages_map) and report.all_passed and failed_stages == 0
    partial_failure = (failed_stages > 0 and passed_stages > 0)
    overall_status = (
        "PASSED"
        if all_passed
        else ("PARTIAL_FAILURE" if partial_failure else "FAILED")
    )

    reasons = report.failure_reasons
    if not stages_map:
        reasons.append("No verification check evidence was recorded.")
    elif not all_passed and not reasons:
        reasons.append("The verification report did not certify this run.")

    return VerificationManifest(
        task_id=task_id,
        source_snapshot=report.source_snapshot,
        overall_status=overall_status,
        all_passed=all_passed,
        partial_failure=partial_failure,
        failure_summary="; ".join(reasons) or None,
        total_stages=len(stages_map),
        passed_stages=passed_stages,
        failed_stages=failed_stages,
        stages=stages_map,
        evidence=report.evidence,
    )
