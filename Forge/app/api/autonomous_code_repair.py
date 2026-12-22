"""
Forge/app/api/autonomous_code_repair.py — Forge Autonomous Code Repair Engine.

Registers operator-supplied bug reports and stages unverified repair
requests. This router has no authorized patch/test/deployment executor.
Do not report simulated results as completed repairs.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field

from fastapi import APIRouter, HTTPException

router = APIRouter()


@dataclass
class BugReport:
    """A detected bug."""
    bug_id: str
    file_path: str
    line_number: int
    severity: str  # critical, high, medium, low
    category: str  # syntax, logic, security, performance, runtime
    description: str
    code_snippet: str = ""
    detected_by: str = ""  # test_failure, lint, static_analysis, runtime_error
    detected_at: float = 0.0
    status: str = "reported"
    evidence_class: str = "caller_report_unverified"


@dataclass
class RootCauseAnalysis:
    """Root cause analysis of a bug."""
    bug_id: str
    root_cause: str
    contributing_factors: list[str]
    affected_components: list[str]
    blast_radius: str  # small, medium, large
    analysis: str
    complexity: float | None  # unknown until independently diagnosed
    evidence_class: str = "unverified_hypothesis"


@dataclass
class FixProposal:
    """A proposed fix for a bug."""
    proposal_id: str
    bug_id: str
    description: str
    diff: str = ""
    changes: list[str] = field(default_factory=list)
    confidence: float | None = None
    estimated_effort: float | None = None
    risk_level: str = "unassessed"
    status: str = "draft"
    evidence_class: str = "unverified_request"


@dataclass
class FixTestResult:
    """Result of testing a fix."""
    proposal_id: str
    status: str  # not_run (this route has no verified executor)
    tests_passed: int
    tests_failed: int
    tests_total: int
    coverage: float | None
    regression: bool | None
    error_message: str = ""
    evidence_class: str = "no_execution_evidence"


@dataclass
class RepairCycle:
    """A complete repair cycle."""
    cycle_id: str
    bugs_detected: int
    bugs_analyzed: int
    fixes_proposed: int
    fixes_tested: int
    fixes_deployed: int
    tests_run: int
    time_saved_hours: float
    start_time: float
    end_time: float = 0.0
    status: str = "completed"


class AutonomousCodeRepairEngine:
    """Stage repair reports; never simulate implementation or deploy."""

    def __init__(self):
        self._bugs: dict[str, BugReport] = {}
        self._analyses: dict[str, RootCauseAnalysis] = {}
        self._fixes: dict[str, FixProposal] = {}
        self._test_results: dict[str, FixTestResult] = {}
        self._cycles: list[RepairCycle] = []

    def detect_bug(
        self,
        file_path: str,
        line_number: int,
        severity: str,
        category: str,
        description: str,
        code_snippet: str = "",
        detected_by: str = "",
    ) -> BugReport:
        """Register a caller report; this does not inspect the named file."""
        bug = BugReport(
            bug_id=hashlib.md5(
                f"bug:{file_path}:{line_number}:{time.time()}".encode()
            ).hexdigest()[:12],
            file_path=file_path,
            line_number=line_number,
            severity=severity,
            category=category,
            description=description,
            code_snippet=code_snippet,
            detected_by=detected_by,
            detected_at=time.time(),
        )
        self._bugs[bug.bug_id] = bug
        return bug

    def analyze_bug(self, bug_id: str) -> RootCauseAnalysis:
        """Analyze root cause of a bug."""
        bug = self._bugs.get(bug_id)
        if not bug:
            raise HTTPException(404, f"Bug {bug_id} not found")

        # File path and category are caller assertions, not evidence. A
        # diagnosis requires an authorized workspace and separately observed
        # failure evidence; do not manufacture a root cause.
        analysis = RootCauseAnalysis(
            bug_id=bug_id,
            root_cause="Unverified",
            contributing_factors=[],
            affected_components=[],
            blast_radius="unknown",
            analysis="A scoped diagnostic must reproduce the reported issue.",
            complexity=None,
        )

        self._analyses[bug_id] = analysis
        return analysis

    def propose_fix(self, bug_id: str, description: str) -> FixProposal:
        """Propose a fix for a bug."""
        bug = self._bugs.get(bug_id)
        if not bug:
            raise HTTPException(404, f"Bug {bug_id} not found")

        if bug_id not in self._analyses:
            self.analyze_bug(bug_id)

        proposal = FixProposal(
            proposal_id=hashlib.md5(
                f"fix:{bug_id}:{time.time()}".encode()
            ).hexdigest()[:12],
            bug_id=bug_id,
            description=description,
        )

        self._fixes[proposal.proposal_id] = proposal
        return proposal

    def test_fix(self, proposal_id: str) -> FixTestResult:
        """Test a proposed fix."""
        proposal = self._fixes.get(proposal_id)
        if not proposal:
            raise HTTPException(404, f"Proposal {proposal_id} not found")

        # No exact patch, isolated test executor, or signed test receipt is
        # available here. Never infer pass/fail/coverage from a confidence score.
        result = FixTestResult(
            proposal_id=proposal_id,
            status="not_run",
            tests_passed=0,
            tests_failed=0,
            tests_total=0,
            coverage=None,
            regression=None,
            error_message="Verified patch and isolated test executor required.",
        )
        self._test_results[proposal_id] = result
        return result

    def deploy_fix(self, proposal_id: str) -> dict:
        """Refuse deployment without authorized, exact-patch execution evidence."""
        if proposal_id not in self._fixes:
            return {"status": "not_ready", "reason": "Proposal not found"}
        return {
            "status": "blocked",
            "proposal_id": proposal_id,
            "reason": "This router has no authorized deploy executor, exact patch approval, or verified test receipt.",
            "deployed": False,
            "evidence_class": "no_execution_evidence",
        }

    def run_repair_cycle(self) -> dict:
        """No synthetic bugs, test counts, or deployment successes."""
        return {
            "status": "blocked",
            "reason": "A scoped observed incident and verified repair workflow are required.",
            "cycle": {
                "cycle_id": None,
                "bugs_detected": 0,
                "bugs_fixed": 0,
                "tests_passed": 0,
                "time_saved_hours": 0,
            },
            "fixes": [],
        }

    def capabilities(self) -> dict:
        """Read-only statement of this router's actual constraints, not fleet health."""
        return {
            "status": "staged_only",
            "evidence_class": "local_capability_report",
            "report_intake": True,
            "diagnosis_verified": False,
            "patch_generation": False,
            "test_execution": False,
            "deployment_execution": False,
            "external_infrastructure_checked": [],
            "requires_verified_workflow": [
                "scoped incident observation",
                "exact patch and independent test receipt",
                "separately authorized deployment and rollback plan",
                "post-change live health verification",
            ],
        }

    def get_repair_report(self) -> dict:
        """Get repair report."""
        total_bugs = len(self._bugs)
        total_fixed = sum(1 for b in self._bugs.values() if b.status in ("fixed", "deployed"))
        total_deployed = sum(1 for b in self._bugs.values() if b.status == "deployed")

        categories: dict[str, int] = {}
        for bug in self._bugs.values():
            categories[bug.category] = categories.get(bug.category, 0) + 1

        return {
            "status": "staged_only",
            "evidence_class": "in_memory_report_registry",
            "registered_reports": total_bugs,
            "total_bugs": total_bugs,
            "total_fixed": total_fixed,
            "total_deployed": total_deployed,
            "fix_rate": total_deployed / max(1, total_bugs),
            "bug_categories": sorted(
                [{"category": k, "count": v} for k, v in categories.items()],
                key=lambda x: -x["count"]
            ),
            "total_cycles": len(self._cycles),
            "total_time_saved_hours": sum(c.time_saved_hours for c in self._cycles),
            "open_bugs": sum(1 for b in self._bugs.values() if b.status in ("open", "reported")),
        }


# Module-level singleton
code_repair = AutonomousCodeRepairEngine()


# ── API Routes ──────────────────────────────────────────────────────────────


@router.post("/api/v1/forge/repair/bugs/detect")
async def detect_bug(payload: dict):
    """Register an unverified bug report."""
    bug = code_repair.detect_bug(
        file_path=payload["file_path"],
        line_number=payload["line_number"],
        severity=payload["severity"],
        category=payload["category"],
        description=payload["description"],
        code_snippet=payload.get("code_snippet", ""),
        detected_by=payload.get("detected_by", ""),
    )
    return bug.__dict__


@router.post("/api/v1/forge/repair/bugs/{bug_id}/analyze")
async def analyze_bug(bug_id: str):
    """Return unverified diagnostic status; no repository inspection occurs."""
    analysis = code_repair.analyze_bug(bug_id)
    return analysis.__dict__


@router.post("/api/v1/forge/repair/bugs/{bug_id}/propose")
async def propose_fix(bug_id: str, payload: dict):
    """Propose a fix for a bug."""
    proposal = code_repair.propose_fix(bug_id, payload["description"])
    return proposal.__dict__


@router.post("/api/v1/forge/repair/proposals/{proposal_id}/test")
async def test_fix(proposal_id: str):
    """Report that testing requires a verified executor."""
    result = code_repair.test_fix(proposal_id)
    return result.__dict__


@router.post("/api/v1/forge/repair/proposals/{proposal_id}/deploy")
async def deploy_fix(proposal_id: str):
    """Report deployment blocked; no deploy executor is connected here."""
    return code_repair.deploy_fix(proposal_id)


@router.post("/api/v1/forge/repair/cycle/run")
async def run_repair_cycle():
    """Report that a verified repair cycle is unavailable through this router."""
    return code_repair.run_repair_cycle()


@router.get("/api/v1/forge/repair/report")
async def get_repair_report():
    """Get repair report."""
    return code_repair.get_repair_report()


@router.get("/api/v1/forge/repair/capabilities")
async def get_repair_capabilities():
    """Report the bounded capabilities of this router without changing state."""
    return code_repair.capabilities()
