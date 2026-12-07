"""Cross-System Research Coordination Workflow for FRIDAY.

Orchestrates automated research triggers across the entire ecosystem:
1. SECURITY_RESEARCH_TRIGGER:
   - Trigger: Sentinel discovers CRITICAL vulnerability / CVE.
   - Action: Submits IntelX deep security research on exploitability, threat actors, and mitigations.
   - Returns sourced findings to the caller for review.
2. MARKET_RESEARCH_TRIGGER:
   - Trigger: Trading Bot advisory detects volatility spike or drawdown event.
   - Action: Submits IntelX market research on macroeconomic catalysts and liquidity drivers.
   - Strictly advisory context for trading decisions (never auto-trade on research).
3. COMPETITIVE_RESEARCH_TRIGGER:
   - Trigger: Nexus visitor session mentions competitor or operator asks.
   - Action: Submits IntelX competitive intelligence research on competitor features and pricing.
   - Returns sourced findings to the caller; does not claim to update Nexus.
4. TECHNICAL_RESEARCH_TRIGGER:
   - Trigger: Forge receives build request with unfamiliar tech stack or complex architecture.
   - Action: Submits IntelX technical comparison research (e.g. WebSocket vs SSE vs polling).
   - Returns sourced findings to the caller; does not claim to update Forge.
"""

import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.memory.research_library import ResearchLibrary
from friday.skills.intelx_manager import IntelXManagerSkill

logger = get_logger("workflows.research_coordination")


@dataclass
class ResearchCoordinationEvent:
    """Record of an automated cross-system research coordination event."""
    event_id: str
    trigger_type: str  # SECURITY_RESEARCH, MARKET_RESEARCH, COMPETITIVE_RESEARCH, TECHNICAL_RESEARCH
    subsystem_source: str
    target_topic: str
    run_id: str
    findings_count: int
    contradictions_count: int
    injected_into_subsystem: bool
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    trust_level: str = TrustLevel.UNTRUSTED_EXTERNAL.value


class ResearchCoordinationWorkflow:
    """Automated cross-system research orchestrator across Sentinel, Trading Bot, Nexus, and Forge."""

    def __init__(
        self,
        intelx_skill: IntelXManagerSkill | None = None,
        library: ResearchLibrary | None = None,
    ) -> None:
        self.intelx = intelx_skill or IntelXManagerSkill()
        self.library = library or ResearchLibrary()
        self.event_history: list[ResearchCoordinationEvent] = []
        self._lock = threading.RLock()

    def _research_and_archive(
        self, *, query: str, topic: str, domain: str, depth: str
    ) -> tuple[dict[str, Any] | None, Any | None, str | None]:
        """Return only IntelX's actual result; archive nothing on failure."""
        result = self.intelx.submit_research(question=query, domain_hint=domain, depth=depth)
        if not result.get("success"):
            return None, None, str(result.get("error") or "IntelX did not return a completed research result")
        run_id = str(result.get("run_id") or "").strip()
        if not run_id:
            return None, None, "IntelX returned no run identifier; result cannot be archived."
        findings = result.get("findings")
        if not isinstance(findings, list):
            findings = []
        contradictions = result.get("contradictions")
        if not isinstance(contradictions, list):
            contradictions = []
        archive = self.library.save_research_entry(
            run_id=run_id,
            topic=topic,
            domain=domain,
            depth=depth,
            findings=findings,
            contradictions_count=len(contradictions),
            markdown_report=result.get("summary_report"),
        )
        result["findings"] = findings
        result["contradictions"] = contradictions
        return result, archive, None

    # =========================================================================
    # 1. SECURITY_RESEARCH_TRIGGER
    # =========================================================================

    def handle_security_vulnerability_trigger(
        self,
        cve_id: str,
        vulnerability_title: str,
        severity: str = "CRITICAL",
    ) -> dict[str, Any]:
        """Triggered when Sentinel identifies critical vulnerability; delegates threat intel research."""
        query = (
            f"What is known about {cve_id} ({vulnerability_title}), severity reported as {severity}? "
            f"Active exploitation in the wild? Available mitigations and threat actors?"
        )
        res, arch, error = self._research_and_archive(
            query=query,
            topic=f"Security Threat Intel: {cve_id} - {vulnerability_title}",
            domain="security",
            depth="deep_dive",
        )
        if error or res is None or arch is None:
            return {"success": False, "trigger": "SECURITY_RESEARCH_TRIGGER", "error": error,
                    "cve_id": cve_id, "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value}
        run_id = res["run_id"]
        findings = res["findings"]
        contradictions = res["contradictions"]

        event = ResearchCoordinationEvent(
            event_id=f"evt-sec-res-{len(self.event_history)+1}",
            trigger_type="SECURITY_RESEARCH_TRIGGER",
            subsystem_source="sentinel",
            target_topic=f"{cve_id}: {vulnerability_title}",
            run_id=run_id,
            findings_count=len(findings),
            contradictions_count=len(contradictions),
            injected_into_subsystem=False,
        )
        with self._lock:
            self.event_history.append(event)

        return {
            "success": True,
            "trigger": "SECURITY_RESEARCH_TRIGGER",
            "run_id": run_id,
            "cve_id": cve_id,
            "archive_id": arch.entry_id,
            "findings_count": len(findings),
            "contradictions_count": len(contradictions),
            "intelx_findings": findings,
            "remediation_guidance": "Review IntelX's cited evidence and verify the affected asset before selecting a mitigation.",
            "injected_into_subsystem": False,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    # =========================================================================
    # 2. MARKET_RESEARCH_TRIGGER
    # =========================================================================

    def handle_market_volatility_trigger(
        self,
        asset: str,
        price_change_pct: float,
        condition_note: str = "Unusual volume surge",
    ) -> dict[str, Any]:
        """Triggered when Trading Bot detects volatility; delegates macro/market research."""
        query = (
            f"What events and macroeconomic catalysts are driving {asset} volatility today? "
            f"Condition observed: {condition_note}. Regulatory updates? Large institutional order flow?"
        )
        res, arch, error = self._research_and_archive(
            query=query,
            topic=f"Market Volatility Intelligence: {asset} ({price_change_pct:+.2f}%)",
            domain="market",
            depth="standard",
        )
        if error or res is None or arch is None:
            return {"success": False, "trigger": "MARKET_RESEARCH_TRIGGER", "error": error,
                    "asset": asset, "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value}
        run_id = res["run_id"]
        findings = res["findings"]
        contradictions = res["contradictions"]

        event = ResearchCoordinationEvent(
            event_id=f"evt-mkt-res-{len(self.event_history)+1}",
            trigger_type="MARKET_RESEARCH_TRIGGER",
            subsystem_source="trading_bot",
            target_topic=f"{asset} Volatility ({price_change_pct:+.2f}%)",
            run_id=run_id,
            findings_count=len(findings),
            contradictions_count=len(contradictions),
            injected_into_subsystem=False,
        )
        with self._lock:
            self.event_history.append(event)

        return {
            "success": True,
            "trigger": "MARKET_RESEARCH_TRIGGER",
            "run_id": run_id,
            "asset": asset,
            "archive_id": arch.entry_id,
            "findings_count": len(findings),
            "contradictions_count": len(contradictions),
            "intelx_findings": findings,
            "advisory_context": f"IntelX research for {asset} is advisory only; do not trade on this result alone.",
            "injected_into_subsystem": False,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    # =========================================================================
    # 3. COMPETITIVE_RESEARCH_TRIGGER
    # =========================================================================

    def handle_competitive_intelligence_trigger(
        self,
        competitor_name: str,
        source_context: str = "Nexus high-intent visitor inquiry",
    ) -> dict[str, Any]:
        """Triggered when Nexus detects competitor mentions; delegates competitive intelligence research."""
        query = (
            f"Comprehensive competitive analysis on {competitor_name}: "
            f"Product feature matrix, pricing tiers, strengths, and market positioning. "
            f"Research context: {source_context}."
        )
        res, arch, error = self._research_and_archive(
            query=query,
            topic=f"Competitive Analysis: {competitor_name}",
            domain="competitive",
            depth="standard",
        )
        if error or res is None or arch is None:
            return {"success": False, "trigger": "COMPETITIVE_RESEARCH_TRIGGER", "error": error,
                    "competitor": competitor_name, "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value}
        run_id = res["run_id"]
        findings = res["findings"]
        contradictions = res["contradictions"]

        event = ResearchCoordinationEvent(
            event_id=f"evt-comp-res-{len(self.event_history)+1}",
            trigger_type="COMPETITIVE_RESEARCH_TRIGGER",
            subsystem_source="nexus",
            target_topic=f"Competitor: {competitor_name}",
            run_id=run_id,
            findings_count=len(findings),
            contradictions_count=len(contradictions),
            injected_into_subsystem=False,
        )
        with self._lock:
            self.event_history.append(event)

        return {
            "success": True,
            "trigger": "COMPETITIVE_RESEARCH_TRIGGER",
            "run_id": run_id,
            "competitor": competitor_name,
            "archive_id": arch.entry_id,
            "findings_count": len(findings),
            "contradictions_count": len(contradictions),
            "intelx_findings": findings,
            "injected_into_subsystem": False,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    # =========================================================================
    # 4. TECHNICAL_RESEARCH_TRIGGER
    # =========================================================================

    def handle_technical_architecture_trigger(
        self,
        architecture_question: str,
        forge_task_id: str,
    ) -> dict[str, Any]:
        """Triggered before Forge builds unfamiliar stack; delegates technical architecture research."""
        query = (
            f"Technical architecture analysis: {architecture_question} — "
            f"Performance benchmarks, engineering complexity, and browser compatibility."
        )
        res, arch, error = self._research_and_archive(
            query=query,
            topic=f"Technical Architecture: {architecture_question}",
            domain="technical",
            depth="standard",
        )
        if error or res is None or arch is None:
            return {"success": False, "trigger": "TECHNICAL_RESEARCH_TRIGGER", "error": error,
                    "forge_task_id": forge_task_id, "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value}
        run_id = res["run_id"]
        findings = res["findings"]
        contradictions = res["contradictions"]

        event = ResearchCoordinationEvent(
            event_id=f"evt-tech-res-{len(self.event_history)+1}",
            trigger_type="TECHNICAL_RESEARCH_TRIGGER",
            subsystem_source="forge",
            target_topic=architecture_question,
            run_id=run_id,
            findings_count=len(findings),
            contradictions_count=len(contradictions),
            injected_into_subsystem=False,
        )
        with self._lock:
            self.event_history.append(event)

        return {
            "success": True,
            "trigger": "TECHNICAL_RESEARCH_TRIGGER",
            "run_id": run_id,
            "forge_task_id": forge_task_id,
            "archive_id": arch.entry_id,
            "findings_count": len(findings),
            "contradictions_count": len(contradictions),
            "intelx_findings": findings,
            "injected_into_subsystem": False,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }
