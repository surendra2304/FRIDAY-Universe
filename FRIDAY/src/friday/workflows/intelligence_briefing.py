"""Daily Intelligence Briefing Workflow for FRIDAY Operating System.

Compiles a dedicated daily intelligence briefing (separate from operational briefings)
synthesizing IntelX research across all 5 knowledge domains:
1. Overnight Completed Research (findings summary grouped by domain)
2. Disputed Claims & Contradictions requiring human attention
3. Research-Driven Operational Insights (Market -> Open Positions, Security -> Open Findings, Competitive -> Nexus Strategy)
4. Recommended Follow-Up Research based on identified knowledge gaps
5. Spoken debrief formatted for natural voice delivery following morning operational briefings
- Invariant: All content tagged TrustLevel.UNTRUSTED_EXTERNAL
"""

import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.memory.research_library import ResearchLibrary
from friday.skills.intelx_manager import IntelXManagerSkill

logger = get_logger("workflows.intelligence_briefing")


@dataclass
class IntelligenceBriefingSnapshot:
    """Snapshot record of a generated daily intelligence briefing."""
    briefing_id: str
    generated_at: str
    spoken_briefing: str
    markdown_report: str
    completed_runs_count: int
    findings_count: int
    contradictions_count: int
    recommended_topics: list[str]
    trust_level: str = TrustLevel.UNTRUSTED_EXTERNAL.value


class IntelligenceBriefingWorkflow:
    """Compiles and formats daily intelligence briefings from IntelX research archives."""

    def __init__(
        self,
        intelx_skill: IntelXManagerSkill | None = None,
        library: ResearchLibrary | None = None,
    ) -> None:
        self.intelx = intelx_skill or IntelXManagerSkill()
        self.library = library or ResearchLibrary()
        self._lock = threading.RLock()

    def generate_daily_intelligence_briefing(
        self,
        active_ecosystem_context: dict[str, Any] | None = None,
    ) -> IntelligenceBriefingSnapshot:
        """Generates comprehensive daily intelligence debrief and executive report."""
        with self._lock:
            now = datetime.now(timezone.utc)
            briefing_id = f"intel-briefing-{now.strftime('%Y%m%d-%H%M%S')}"

            # 1. Fetch recent research findings and contradictions
            findings = self.intelx.get_research_findings()
            contras = self.intelx.get_contradictions()
            completed_runs = [r for r in self.intelx._runs.values() if r.phase in {"COMPLETED", "DEGRADED"}]
            runs_by_id = {r.run_id: r for r in completed_runs}

            # Group findings by domain
            domain_findings: dict[str, list[dict[str, Any]]] = {
                "security": [],
                "market": [],
                "technical": [],
                "competitive": [],
                "general": [],
            }
            for f in findings:
                matched_run = runs_by_id.get(str(f.get("run_id") or ""))
                matched_domain = matched_run.domain_hint if matched_run else "general"
                if matched_domain not in domain_findings:
                    domain_findings[matched_domain] = []
                domain_findings[matched_domain].append(f)

            # 2. Recommended Follow-Up Research Gaps
            # No recommendations are inferred when this process has no
            # recorded research gaps to support them.
            recommended_topics: list[str] = []

            # 3. Formulate Spoken Briefing (Natural Voice)
            top_finding_claim = findings[0]["claim"] if findings else "No IntelX findings are recorded in this process; current world conditions are unknown."
            contra_count_str = f"{len(contras)} disputed claim requiring attention" if len(contras) == 1 else f"{len(contras)} disputed claims"

            spoken = (
                f"Now your intelligence briefing: FRIDAY has {len(completed_runs)} completed or degraded IntelX run(s), "
                f"with {len(findings)} returned finding(s) and {contra_count_str}. "
                f"{top_finding_claim} "
                "No live operational alignment check is included in this briefing."
            )

            # 4. Formulate Markdown Executive Report
            md_lines = [
                "# 🔬 FRIDAY Daily Intelligence Briefing",
                f"**Date:** `{now.strftime('%Y-%m-%d %H:%M UTC')}` | **Briefing ID:** `{briefing_id}`",
                "**Trust Classification:** `UNTRUSTED_EXTERNAL`\n",
                f"## 1. Research Results ({len(completed_runs)} Completed or Degraded Runs)",
            ]

            for r in completed_runs:
                md_lines.append(f"### 📌 {r.question}")
                md_lines.append(f"- **Domain:** `{r.domain_hint.capitalize()}` | **Depth:** `{r.depth}` | **Progress:** `{r.progress_pct:.0f}%`")
                md_lines.append(f"- **Findings returned by IntelX:** `{len(r.findings)}` | **Contradiction records:** `{len(r.contradictions)}`")
                if r.findings:
                    f0 = r.findings[0]
                    confidence = f"{round(f0.confidence * 100)}% reported confidence" if f0.confidence is not None else "confidence not reported"
                    md_lines.append(f"- **Top IntelX result:** *\"{f0.claim}\"* ({confidence}, {len(f0.citations)} citations)\n")

            md_lines.append(f"## 2. Disputed Claims & Contradictions ({len(contras)})")
            if contras:
                for c in contras:
                    p_a = c['perspective_a']
                    p_b = c['perspective_b']
                    md_lines.append(f"### ⚠️ {c['topic']}")
                    md_lines.append(f"- **Side A ({p_a['source']})**: \"{p_a['claim']}\"")
                    md_lines.append(f"  - *Evidence*: {p_a['evidence']}")
                    md_lines.append(f"- **Side B ({p_b['source']})**: \"{p_b['claim']}\"")
                    md_lines.append(f"  - *Evidence*: {p_b['evidence']}\n")
            else:
                md_lines.append("*No contradiction records were returned by IntelX; this does not establish source agreement.*\n")

            md_lines.append("## 3. Operational Intelligence Alignment")
            md_lines.append("- Operational status and agent decisions were not checked by this research-only briefing.\n")

            md_lines.append("## 4. Recommended Follow-Up Research")
            if recommended_topics:
                for rec in recommended_topics:
                    md_lines.append(f"- 🔍 **Follow-up**: {rec}")
            else:
                md_lines.append("- No follow-up topic was generated from a recorded research gap.")

            markdown_report = "\n".join(md_lines)

            snapshot = IntelligenceBriefingSnapshot(
                briefing_id=briefing_id,
                generated_at=now.isoformat(),
                spoken_briefing=spoken,
                markdown_report=markdown_report,
                completed_runs_count=len(completed_runs),
                findings_count=len(findings),
                contradictions_count=len(contras),
                recommended_topics=recommended_topics,
            )

            logger.info(f"[INTELLIGENCE_BRIEFING] Generated snapshot '{briefing_id}' with {len(findings)} findings.")
            return snapshot
