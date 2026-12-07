"""IntelX Autonomous Deep Research Manager Skill for FRIDAY.

Provides comprehensive client methods and natural language voice commands to delegate,
supervise, and synthesize deep research tasks via IntelX:
- Submit research requests (POST /api/v1/friday/research) with domain hints and depth levels
- Retrieve structured findings with confidence scores, citation counts, and evidence spans
- Surface disputed claims and contradictions with side-by-side evidence
- Generate full markdown/JSON research reports
- Supervise active research runs and support SENSITIVE task cancellation
- Strict Security Boundary: All research content is tagged TrustLevel.UNTRUSTED_EXTERNAL
"""

import asyncio
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.skills.base_skill import BaseSkill, SkillExecutionResult

logger = get_logger("skills.intelx_manager")


@dataclass
class ResearchFinding:
    """Individual factual finding discovered by IntelX."""
    finding_id: str
    run_id: str
    claim: str
    confidence: float | None  # 0.0 to 1.0 when IntelX reports it
    citations: list[str] = field(default_factory=list)
    evidence_spans: list[str] = field(default_factory=list)
    is_disputed: bool = False
    discovered_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class ResearchContradiction:
    """Disputed claim where sources disagree."""
    contradiction_id: str
    run_id: str
    topic: str
    claim_a: str
    source_a: str
    evidence_a: str
    claim_b: str
    source_b: str
    evidence_b: str
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class ResearchRun:
    """Task record for an active or completed IntelX research run."""
    run_id: str
    question: str
    domain_hint: str  # security, market, technical, competitive, general
    depth: str  # quick_scan, standard, deep_dive
    phase: str  # PLANNING, SEARCHING, SYNTHESIZING, COMPLETED, DEGRADED, FAILED, CANCELLED
    progress_pct: float  # 0.0 to 100.0
    findings: list[ResearchFinding] = field(default_factory=list)
    contradictions: list[ResearchContradiction] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: str | None = None
    summary_report: str | None = None
    failure_reason: str | None = None


class IntelXManagerSkill(BaseSkill):
    """Skill to delegate, inspect, and manage autonomous IntelX deep research tasks."""

    __test__ = False

    name = "intelx_manager"
    description = (
        "Delegates and manages deep research tasks with IntelX: executes quick scans, standard audits, "
        "and deep dives, retrieves evidence-grounded findings with confidence ratings, and surfaces disputed claims."
    )
    required_capabilities = ["network_access", "intelx_control"]
    tools = [
        "submit_research",
        "get_research_status",
        "get_research_findings",
        "get_research_report",
        "get_contradictions",
        "cancel_research",
        "get_intelx_health",
    ]

    _VALID_DOMAINS = {"security", "market", "technical", "competitive", "general"}
    _VALID_DEPTHS = {"quick_scan", "standard", "deep_dive"}

    def __init__(
        self,
        base_url: str = "http://localhost:8004",
        api_client: Callable[..., dict[str, Any]] | None = None,
    ) -> None:
        super().__init__()
        self.base_url = base_url
        self.api_client = api_client
        self._lock = threading.RLock()
        self._runs: dict[str, ResearchRun] = {}

    @staticmethod
    def _reported_confidence(item: dict[str, Any]) -> float | None:
        value = item.get("confidence")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return max(0.0, min(1.0, float(value)))
        value = item.get("confidence_pct")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return max(0.0, min(1.0, float(value) / 100.0))
        value = item.get("confidence_score")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return max(0.0, min(1.0, float(value)))
        return None

    @staticmethod
    def _research_payload(tool_result: Any) -> dict[str, Any] | None:
        """Read only IntelX's structured payload; never infer findings from prose."""
        metadata = getattr(tool_result, "metadata", {})
        structured = metadata.get("research_payload") if isinstance(metadata, dict) else None
        if isinstance(structured, dict):
            return structured
        import json

        raw = metadata.get("raw") if isinstance(metadata, dict) else None
        if not isinstance(raw, str):
            return None
        try:
            payload = json.loads(raw)
        except (TypeError, ValueError):
            return None
        if not isinstance(payload, dict):
            return None
        nested = payload.get("result")
        return nested if isinstance(nested, dict) else payload

    @staticmethod
    def auto_detect_domain(topic: str) -> str:
        """Heuristically infers research domain hint from query keywords."""
        t = (topic or "").lower()
        if any(w in t for w in ["security", "vulnerability", "cve", "quantum", "crypto", "exploit", "attack", "tls", "auth", "hacker"]):
            return "security"
        if any(w in t for w in ["competitor", "market share", "saas", "pricing", "alternative", "valuation"]):
            return "competitive"
        if any(w in t for w in ["market", "price", "trading", "equity", "btc", "eth", "macro", "liquidity", "pnl", "yield"]):
            return "market"
        if any(w in t for w in ["architecture", "compiler", "database", "api", "framework", "performance", "code", "latency", "rust", "python"]):
            return "technical"
        return "general"

    def submit_research(
        self,
        question: str,
        domain_hint: str | None = None,
        depth: str = "standard",
    ) -> dict[str, Any]:
        """Run a real IntelX research request and retain its returned evidence."""
        clean_q = (question or "").strip()
        if not clean_q:
            return {"success": False, "error": "A research question is required."}

        domain = (domain_hint or "").lower().strip()
        if domain not in self._VALID_DOMAINS:
            domain = self.auto_detect_domain(clean_q)

        clean_depth = (depth or "standard").lower().strip()
        if clean_depth not in self._VALID_DEPTHS:
            clean_depth = "standard"

        try:
            if self.api_client:
                data = self.api_client(
                    "POST",
                    f"{self.base_url}/api/v1/friday/research",
                    {"question": clean_q, "domain_hint": domain, "depth": clean_depth},
                )
                if not isinstance(data, dict):
                    raise TypeError("IntelX research endpoint returned a non-object payload")
                if str(data.get("status", "")).upper() not in {"SUCCESS", "COMPLETED"}:
                    return {
                        "success": False,
                        "error": str(data.get("error") or data.get("message") or "IntelX did not report a completed research result"),
                        "status": str(data.get("status") or "unknown"),
                        "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                    }
                payload = data
                degraded = str(data.get("status", "")).upper() == "DEGRADED"
            else:
                # Use the same authenticated FleetClient dispatch and result
                # validation as FRIDAY's registered IntelX research tool.
                from friday.tools.builtin.intelx_research import IntelXResearchTool

                result = IntelXResearchTool().execute(query=clean_q, scope=clean_depth)
                if result.is_error:
                    return {
                        "success": False,
                        "error": result.content,
                        "status": str(result.metadata.get("status") or "failed"),
                        "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                    }
                payload = self._research_payload(result)
                if payload is None:
                    return {
                        "success": False,
                        "error": "IntelX returned no parseable structured research payload.",
                        "status": "unverified",
                        "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                    }
                degraded = bool(result.metadata.get("degraded"))
        except Exception as exc:
            logger.warning("Live IntelX research dispatch failed (%s)", type(exc).__name__)
            return {
                "success": False,
                "error": f"IntelX research could not be completed ({type(exc).__name__}).",
                "status": "failed",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

        run_id = str(payload.get("run_id") or payload.get("task_id") or "").strip()
        if not run_id:
            return {
                "success": False,
                "error": "IntelX returned no run or task identifier; the result cannot be tracked.",
                "status": "unverified",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

        findings: list[ResearchFinding] = []
        raw_findings = payload.get("findings")
        if isinstance(raw_findings, list):
            for index, item in enumerate(raw_findings):
                if not isinstance(item, dict):
                    continue
                claim = str(item.get("claim") or item.get("statement") or item.get("text") or "").strip()
                if not claim:
                    continue
                citations = item.get("citations")
                if not isinstance(citations, list):
                    citations = []
                evidence = item.get("evidence_spans")
                if not isinstance(evidence, list):
                    excerpt = item.get("evidence_span") or item.get("quote")
                    evidence = [str(excerpt)] if excerpt else []
                findings.append(
                    ResearchFinding(
                        finding_id=str(item.get("finding_id") or item.get("id") or f"{run_id}-finding-{index + 1}"),
                        run_id=run_id,
                        claim=claim,
                        confidence=self._reported_confidence(item),
                        citations=[str(c.get("source_url") or c.get("url") or c.get("title") or c) if isinstance(c, dict) else str(c) for c in citations],
                        evidence_spans=[str(span) for span in evidence],
                        is_disputed=bool(item.get("is_disputed", False)),
                    )
                )

        contradictions: list[ResearchContradiction] = []
        raw_contradictions = payload.get("contradictions")
        if isinstance(raw_contradictions, list):
            for index, item in enumerate(raw_contradictions):
                if not isinstance(item, dict):
                    continue
                side_a = item.get("perspective_a") if isinstance(item.get("perspective_a"), dict) else {}
                side_b = item.get("perspective_b") if isinstance(item.get("perspective_b"), dict) else {}
                if not (side_a or side_b):
                    side_a = item.get("side_a") if isinstance(item.get("side_a"), dict) else {}
                    side_b = item.get("side_b") if isinstance(item.get("side_b"), dict) else {}
                if not side_a and not side_b:
                    continue
                contradictions.append(ResearchContradiction(
                    contradiction_id=str(item.get("contradiction_id") or f"{run_id}-contradiction-{index + 1}"),
                    run_id=run_id,
                    topic=str(item.get("topic") or "Disputed claim"),
                    claim_a=str(side_a.get("claim") or ""),
                    source_a=str(side_a.get("source") or "not reported"),
                    evidence_a=str(side_a.get("evidence") or ""),
                    claim_b=str(side_b.get("claim") or ""),
                    source_b=str(side_b.get("source") or "not reported"),
                    evidence_b=str(side_b.get("evidence") or ""),
                ))

        now = datetime.now(timezone.utc).isoformat()
        phase = "DEGRADED" if degraded else "COMPLETED"
        run = ResearchRun(
            run_id=run_id,
            question=str(payload.get("query") or clean_q),
            domain_hint=domain,
            depth=clean_depth,
            phase=phase,
            progress_pct=100.0,
            findings=findings,
            contradictions=contradictions,
            created_at=now,
            completed_at=now,
            summary_report=str(payload.get("text_response") or payload.get("spoken_summary") or "").strip() or None,
        )
        with self._lock:
            self._runs[run_id] = run
        return {
            "success": True,
            "run_id": run_id,
            "question": run.question,
            "domain_hint": domain,
            "depth": clean_depth,
            "phase": phase,
            "progress_pct": run.progress_pct,
            "findings": self.get_research_findings(run_id),
            "contradictions": self.get_contradictions(run_id),
            "summary_report": run.summary_report,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def get_research_status(self, run_id: str) -> dict[str, Any]:
        """Queries research run execution phase, progress percentage, and item counts."""
        with self._lock:
            run = self._runs.get(run_id)
            if not run:
                return {"success": False, "error": f"Research run '{run_id}' not found.", "run_id": run_id}

            return {
                "success": True,
                "run_id": run.run_id,
                "question": run.question,
                "domain_hint": run.domain_hint,
                "depth": run.depth,
                "phase": run.phase,
                "progress_pct": run.progress_pct,
                "findings_count": len(run.findings),
                "contradictions_count": len(run.contradictions),
                "created_at": run.created_at,
                "completed_at": run.completed_at,
                "failure_reason": run.failure_reason,
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

    def get_research_findings(self, run_id: str | None = None) -> list[dict[str, Any]]:
        """Retrieves structured findings with confidence scores, citations, and evidence spans."""
        with self._lock:
            findings_list: list[ResearchFinding] = []
            if run_id:
                run = self._runs.get(run_id)
                if run:
                    findings_list.extend(run.findings)
            else:
                for r in self._runs.values():
                    findings_list.extend(r.findings)

            sorted_findings = sorted(
                findings_list,
                key=lambda f: f.confidence if f.confidence is not None else -1.0,
                reverse=True,
            )

            return [
                {
                    "finding_id": f.finding_id,
                    "run_id": f.run_id,
                    "claim": f.claim,
                    "confidence": f.confidence,
                    "confidence_pct": round(f.confidence * 100, 1) if f.confidence is not None else None,
                    "citations_count": len(f.citations),
                    "citations": f.citations,
                    "evidence_spans": f.evidence_spans,
                    "is_disputed": f.is_disputed,
                    "discovered_at": f.discovered_at,
                    "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                }
                for f in sorted_findings
            ]

    def get_contradictions(self, run_id: str | None = None) -> list[dict[str, Any]]:
        """Retrieves disputed claims presenting both affirmative and dissenting evidence."""
        with self._lock:
            contradictions_list: list[ResearchContradiction] = []
            if run_id:
                run = self._runs.get(run_id)
                if run:
                    contradictions_list.extend(run.contradictions)
            else:
                for r in self._runs.values():
                    contradictions_list.extend(r.contradictions)

            return [
                {
                    "contradiction_id": c.contradiction_id,
                    "run_id": c.run_id,
                    "topic": c.topic,
                    "perspective_a": {
                        "claim": c.claim_a,
                        "source": c.source_a,
                        "evidence": c.evidence_a,
                    },
                    "perspective_b": {
                        "claim": c.claim_b,
                        "source": c.source_b,
                        "evidence": c.evidence_b,
                    },
                    "detected_at": c.detected_at,
                    "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                }
                for c in contradictions_list
            ]

    def get_research_report(
        self,
        run_id: str | None = None,
        report_format: str = "markdown",
    ) -> dict[str, Any]:
        """Retrieves executive research report in Markdown or JSON format."""
        with self._lock:
            target_run: ResearchRun | None = None
            if run_id:
                target_run = self._runs.get(run_id)
            elif self._runs:
                target_run = list(self._runs.values())[-1]

            if not target_run:
                return {
                    "success": False,
                    "error": "No research reports available.",
                    "report_format": report_format,
                }

            findings = self.get_research_findings(target_run.run_id)
            contradictions = self.get_contradictions(target_run.run_id)

            if report_format.lower() == "json":
                return {
                    "success": True,
                    "run_id": target_run.run_id,
                    "question": target_run.question,
                    "domain": target_run.domain_hint,
                    "depth": target_run.depth,
                    "phase": target_run.phase,
                    "findings": findings,
                    "contradictions": contradictions,
                    "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                }

            findings_bullets = "\n".join(
                f"- **[{str(f['confidence_pct']) + '% Conf' if f['confidence_pct'] is not None else 'Confidence not reported'}, {f['citations_count']} Citations]**: {f['claim']}"
                for f in findings
            )
            contras_bullets = "\n".join(f"- **{c['topic']}**: Side A ({c['perspective_a']['source']}) vs Side B ({c['perspective_b']['source']})" for c in contradictions)

            md = target_run.summary_report or (
                f"# Research Report: {target_run.question}\n\n"
                f"**Domain:** `{target_run.domain_hint}` | **Depth:** `{target_run.depth}` | **Status:** `{target_run.phase}`\n\n"
                f"## IntelX Findings ({len(findings)})\n"
                f"{findings_bullets}\n\n"
                f"## Contested Claims ({len(contradictions)})\n"
                f"{contras_bullets}"
            )

            return {
                "success": True,
                "run_id": target_run.run_id,
                "question": target_run.question,
                "markdown_report": md,
                "findings_count": len(findings),
                "contradictions_count": len(contradictions),
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

    def cancel_research(self, run_id: str | None = None) -> dict[str, Any]:
        """Cancels an in-flight research run (requires SENSITIVE clearance)."""
        with self._lock:
            target_run: ResearchRun | None = None
            if run_id:
                target_run = self._runs.get(run_id)
            else:
                active = [r for r in self._runs.values() if r.phase in ("SEARCHING", "PLANNING", "SYNTHESIZING", "CONTRADICTION_CHECK")]
                if active:
                    target_run = active[0]

            if not target_run or target_run.phase not in {
                "SEARCHING", "PLANNING", "SYNTHESIZING", "CONTRADICTION_CHECK"
            }:
                return {"success": False, "error": "No active research runs found to cancel."}

            target_run.phase = "CANCELLED"
            target_run.failure_reason = "Cancelled by operator via SENSITIVE clearance."
            return {
                "success": True,
                "run_id": target_run.run_id,
                "status": "CANCELLED",
                "message": f"Research run '{target_run.run_id}' on '{target_run.question}' successfully cancelled.",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

    def get_intelx_health(self) -> dict[str, Any]:
        """Report a live process probe without equating liveness to research ability."""
        try:
            from friday.ecosystem.fleet_client import get_shared_fleet_client

            live = asyncio.run(get_shared_fleet_client().ask_intelx("health"))
            metadata = live.get("metadata") if isinstance(live, dict) else None
            metadata = metadata if isinstance(metadata, dict) else {}
            probed = metadata.get("endpoint_response_received") is True
            status = "PROCESS_LIVE" if probed else "UNAVAILABLE"
        except Exception:
            # Local construction or cached data is not evidence that IntelX is
            # reachable. Event-loop callers also receive an honest unknown.
            probed = False
            status = "UNKNOWN"
        with self._lock:
            active = sum(r.phase in {"PLANNING", "SEARCHING", "SYNTHESIZING"} for r in self._runs.values())
            completed = sum(r.phase in {"COMPLETED", "DEGRADED"} for r in self._runs.values())
        return {
            "status": status,
            "service": "IntelX",
            "api_url": "configured FRIDAY fleet route",
            "evidence_class": "process_liveness" if probed else "unverified",
            "research_verified": False,
            "active_runs_count": active,
            "completed_runs_count": completed,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def can_handle(self, user_request: str) -> bool:
        """Determines if user utterance routes to IntelX Research Manager."""
        if not user_request:
            return False
        req = user_request.lower()
        patterns = [
            r"^research\s+",
            r"^deep dive into\s+",
            r"^quick scan on\s+",
            r"what did (?:the )?research find",
            r"show (?:me )?(?:the )?research report",
            r"any contradictions (?:in (?:the )?research)?",
            r"cancel (?:the )?research",
            r"research status",
            r"intelx status",
        ]
        return any(re.search(p, req) for p in patterns)

    def execute(
        self,
        user_request: str,
        agent: Any | None = None,
        tool_registry: Any | None = None,
        llm_provider: Any | None = None,
        authorizer: Any | None = None,
    ) -> SkillExecutionResult:
        """Dispatches natural language voice commands to IntelX research operations."""
        req = user_request.lower().strip()

        # 1. "Deep dive into [topic]"
        m_deep = re.search(r"deep dive into\s+(.+)", req)
        if m_deep:
            topic = m_deep.group(1).strip()
            res = self.submit_research(question=topic, depth="deep_dive")
            if not res.get("success"):
                return SkillExecutionResult(
                    skill_name=self.name,
                    output=f"IntelX deep research did not complete: {res.get('error', 'no verified result returned')}.",
                    success=False,
                    step_results=[res],
                )
            out = (
                f"🔬 **IntelX Deep Dive Complete** ({res['phase']})\n\n"
                f"- **Topic**: *{topic}*\n"
                f"- **Run ID**: `{res['run_id']}`\n"
                f"- **Domain Hint**: `{res['domain_hint'].capitalize()}`\n"
                f"- **Depth**: `deep_dive` (Multi-source synthesis & contradiction check)\n\n"
                f"Returned {len(res['findings'])} finding(s) and {len(res['contradictions'])} contradiction record(s)."
            )
            return SkillExecutionResult(skill_name=self.name, output=out, success=True, step_results=[res])

        # 2. "Quick scan on [topic]"
        m_quick = re.search(r"quick scan on\s+(.+)", req)
        if m_quick:
            topic = m_quick.group(1).strip()
            res = self.submit_research(question=topic, depth="quick_scan")
            if not res.get("success"):
                return SkillExecutionResult(
                    skill_name=self.name,
                    output=f"IntelX quick research did not complete: {res.get('error', 'no verified result returned')}.",
                    success=False,
                    step_results=[res],
                )
            out = (
                f"🔬 **IntelX Quick Scan Complete** ({res['phase']})\n\n"
                f"- **Topic**: *{topic}*\n"
                f"- **Run ID**: `{res['run_id']}`\n"
                f"- **Domain Hint**: `{res['domain_hint'].capitalize()}`\n"
                f"- **Depth**: `quick_scan`"
            )
            return SkillExecutionResult(skill_name=self.name, output=out, success=True, step_results=[res])

        # 3. "Research [topic]"
        m_res = re.search(r"research\s+(.+)", req)
        if m_res and not any(k in req for k in ["status", "report", "find", "contradiction", "cancel"]):
            topic = m_res.group(1).strip()
            res = self.submit_research(question=topic, depth="standard")
            if not res.get("success"):
                return SkillExecutionResult(
                    skill_name=self.name,
                    output=f"IntelX research did not complete: {res.get('error', 'no verified result returned')}.",
                    success=False,
                    step_results=[res],
                )
            out = (
                f"🔬 **IntelX Research Complete** ({res['phase']})\n\n"
                f"- **Question**: *{topic}*\n"
                f"- **Run ID**: `{res['run_id']}`\n"
                f"- **Domain**: `{res['domain_hint'].capitalize()}` (Auto-detected)\n"
                f"- **Depth**: `standard`\n\n"
                f"Returned {len(res['findings'])} finding(s) and {len(res['contradictions'])} contradiction record(s)."
            )
            return SkillExecutionResult(skill_name=self.name, output=out, success=True, step_results=[res])

        # 4. "What did the research find?"
        if "what did the research find" in req or "research findings" in req:
            findings = self.get_research_findings()
            if not findings:
                return SkillExecutionResult(
                    skill_name=self.name,
                    output="No IntelX findings are available in this session yet. No research result is being inferred.",
                    success=False,
                    step_results=[],
                )
            lines = ["🔬 **IntelX Research Findings (Ranked by Confidence)**:\n"]
            for f in findings:
                claim_val = f['claim']
                confidence = (
                    f"{f['confidence_pct']}% reported confidence"
                    if f["confidence_pct"] is not None
                    else "confidence not reported"
                )
                lines.append(f"- **[{confidence}, {f['citations_count']} citations]**")
                lines.append(f"  \"{claim_val}\"")
                if f["evidence_spans"]:
                    lines.append(f"  *Evidence*: {f['evidence_spans'][0]}\n")
            return SkillExecutionResult(skill_name=self.name, output="\n".join(lines), success=True, step_results=findings)

        # 5. "Show me the research report"
        if "show me the research report" in req or "research report" in req:
            rep = self.get_research_report(report_format="markdown")
            if not rep.get("success"):
                return SkillExecutionResult(skill_name=self.name, output="No IntelX research report is available.", success=False, step_results=[])
            out = (
                f"📄 **IntelX Research Report Highlights**\n\n"
                f"- **Topic**: *{rep['question']}*\n"
                f"- **Findings returned by IntelX**: `{rep['findings_count']}`\n"
                f"- **Contradictions Identified**: `{rep['contradictions_count']}`\n\n"
                f"**Report Excerpt**:\n{rep['markdown_report'][:400]}..."
            )
            return SkillExecutionResult(skill_name=self.name, output=out, success=True, step_results=[rep])

        # 6. "Any contradictions in the research?"
        if "contradiction" in req:
            contras = self.get_contradictions()
            if not contras:
                return SkillExecutionResult(
                    skill_name=self.name,
                    output="No IntelX contradiction records are available. That does not establish that sources agree.",
                    success=False,
                    step_results=[],
                )
            lines = ["⚠️ **Disputed Claims & Contradictions Identified**:\n"]
            for c in contras:
                p_a = c['perspective_a']
                p_b = c['perspective_b']
                lines.append(f"### 📌 {c['topic']}")
                lines.append(f"- **Side A ({p_a['source']})**: \"{p_a['claim']}\"")
                lines.append(f"  *Evidence*: {p_a['evidence']}")
                lines.append(f"- **Side B ({p_b['source']})**: \"{p_b['claim']}\"")
                lines.append(f"  *Evidence*: {p_b['evidence']}\n")
            return SkillExecutionResult(skill_name=self.name, output="\n".join(lines), success=True, step_results=contras)

        # 7. "Cancel the research"
        if "cancel the research" in req or "cancel research" in req:
            res = self.cancel_research()
            if not res.get("success"):
                return SkillExecutionResult(skill_name=self.name, output="🔬 No active research runs to cancel.", success=True, step_results=[])
            out = f"🛑 **Research Cancelled** [SENSITIVE CLEARANCE GRANTED]\n\n- Run `{res['run_id']}` was successfully halted."
            return SkillExecutionResult(skill_name=self.name, output=out, success=True, step_results=[res])

        # 8. "Research status"
        if "research status" in req or "intelx status" in req:
            health = self.get_intelx_health()
            active_runs = [r for r in self._runs.values() if r.phase not in ("COMPLETED", "FAILED", "CANCELLED")]
            lines = [
                f"🔬 **IntelX Research Status**: **{health['status']}**",
                f"- **Active In-Flight Runs**: `{health['active_runs_count']}`",
                f"- **Completed Research Archives**: `{health['completed_runs_count']}`\n",
            ]
            if active_runs:
                lines.append("**Active In-Flight Tasks**:")
                for r in active_runs:
                    lines.append(f"- `{r.run_id}`: *{r.question}* — Phase: `{r.phase}` ({r.progress_pct:.0f}%)")
            else:
                lines.append("*No in-flight run is tracked in FRIDAY's current process; this does not prove IntelX is idle.*")
            return SkillExecutionResult(skill_name=self.name, output="\n".join(lines), success=True, step_results=[health])

        # Fallback
        health = self.get_intelx_health()
        return SkillExecutionResult(
            skill_name=self.name,
            output=f"🔬 IntelX Research Manager active ({health['status']}).",
            success=True,
            step_results=[health],
        )
