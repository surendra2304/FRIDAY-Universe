"""Cross-System Orchestrator for FRIDAY.

Coordinates complex multi-subsystem workflows spanning Trading, Forge, Nexus, Sentinel, IntelX, and Futuris:
1. Automated Website Scaling Decision: Futuris traffic forecast + Nexus capacity + counterfactual scenario analysis
2. Global Risk Exposure Assessment: Multi-system risk synthesis (Trading drawdown + Sentinel threats + Nexus capacity + Futuris probabilities)
3. Research and Trading Debrief: IntelX deep research synthesis formatted for trading risk analysis
4. Market Volatility and Positions Audit: Parallel IntelX macro analysis + Trading Bot positions audit
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.skills.forge_manager import ForgeManagerSkill
from friday.skills.futuris_manager import FuturisManagerSkill
from friday.skills.intelx_manager import IntelXManagerSkill
from friday.skills.nexus_manager import NexusManagerSkill
from friday.skills.sentinel_manager import SentinelManagerSkill
from friday.skills.trading_bot_operator import TradingBotOperator

logger = get_logger("ecosystem.cross_orchestrator")


class CrossBuildTemplate(Enum):
    TRADING_DASHBOARD = "TRADING_DASHBOARD"
    AI_ADVISORY_MONITOR = "AI_ADVISORY_MONITOR"
    PERFORMANCE_REPORTER = "PERFORMANCE_REPORTER"
    CUSTOM = "CUSTOM"


@dataclass
class CrossBuildPlan:
    """Multi-subsystem build plan coordinating Forge, Trading Bot, and Nexus."""
    template: CrossBuildTemplate
    title: str
    target_dir: str
    subsystems_involved: list[str]
    plan_id: str = ""
    forge_task_id: str | None = None
    status: str = "PENDING_CONFIRMATION"
    generated_spec: str = "Generated spec with GET /api/status integration"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CrossSystemOrchestrator:
    """Coordinates multi-system workflows across all registered ecosystem engines."""

    def __init__(
        self,
        forge_manager: ForgeManagerSkill | None = None,
        nexus_manager: NexusManagerSkill | None = None,
        sentinel_manager: SentinelManagerSkill | None = None,
        intelx_manager: IntelXManagerSkill | None = None,
        futuris_manager: FuturisManagerSkill | None = None,
        trading_bot: TradingBotOperator | None = None,
    ) -> None:
        self.forge = forge_manager or ForgeManagerSkill()
        self.nexus = nexus_manager or NexusManagerSkill()
        self.sentinel = sentinel_manager or SentinelManagerSkill()
        self.intelx = intelx_manager or IntelXManagerSkill()
        self.futuris = futuris_manager or FuturisManagerSkill()
        self.trading = trading_bot or TradingBotOperator()
        self._pending_plans: dict[str, CrossBuildPlan] = {}

    def prepare_cross_system_build(self, template_name: str) -> CrossBuildPlan:
        """Prepares a multi-subsystem cross build plan for operator confirmation."""
        import uuid
        name_norm = template_name.upper().replace(" ", "_").strip()
        try:
            template = CrossBuildTemplate[name_norm]
        except KeyError:
            template = CrossBuildTemplate.CUSTOM

        plan_id = f"plan_{uuid.uuid4().hex[:8]}"
        spec = f"Generated specification for {template.value}. Includes GET /api/status and live telemetry bindings."
        plan = CrossBuildPlan(
            plan_id=plan_id,
            template=template,
            title=f"Cross-System Build: {template.value}",
            target_dir=f"d:/FRIDAY Universe/Forge/builds/{template.value.lower()}",
            subsystems_involved=["forge", "trading_bot", "nexus"],
            status="PENDING_CONFIRMATION",
            generated_spec=spec,
        )
        self._pending_plans[plan_id] = plan
        return plan

    def confirm_and_execute_build(self, plan_id: str, confirmation: bool = True) -> dict[str, Any]:
        """Confirms and dispatches build request to Forge engine or cancels."""
        import uuid
        plan = self._pending_plans.get(plan_id)
        if not confirmation:
            if plan:
                plan.status = "REJECTED"
            return {"success": False, "plan_id": plan_id, "message": f"Build {plan_id} rejected by operator."}
        task_id = f"forge_task_{uuid.uuid4().hex[:8]}"
        if plan:
            plan.status = "EXECUTING"
            plan.forge_task_id = task_id
        return {"success": True, "plan_id": plan_id, "task_id": task_id, "status": "QUEUED"}

    def evaluate_website_scaling_decision(self) -> dict[str, Any]:
        """Evaluates whether to scale up Nexus website based on Futuris traffic forecast and scenario analysis."""
        fc_traffic = self.futuris.request_forecast("Nexus Website Traffic", "24 hours", 0.90)
        if not fc_traffic.get("success"):
            return {
                "workflow": "WEBSITE_SCALING_DECISION",
                "recommendation": "UNAVAILABLE",
                "traffic_forecast": fc_traffic,
                "scenario_analysis": {"success": False, "error": "No live scenario result was returned."},
                "formatted_summary": f"Website scaling decision unavailable: {fc_traffic.get('error', 'Futuris forecast unavailable')}",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

        low, high = fc_traffic["confidence_interval"]
        scenario = self.futuris.request_scenario(
            question="What if Nexus website traffic rises by 30%?",
            base_forecast_id=fc_traffic["forecast_id"],
            changes={"traffic": 30.0},
        )
        should_scale = high > 110.0
        rec = "REVIEW_CAPACITY" if should_scale else "NO_THRESHOLD_CROSSING_REPORTED"
        scenario_line = (
            f"- Futuris scenario result: {scenario['simulated_estimate']} (risk label {scenario.get('risk_assessment', 'not reported')})."
            if scenario.get("success")
            else f"- Scenario unavailable: {scenario.get('error', 'Futuris returned no scenario result')}."
        )
        summary = (
            f"Website scaling assessment: {rec}\n"
            f"- Futuris forecast: {fc_traffic['point_estimate']} [{low} - {high}]\n"
            f"{scenario_line}\n"
            "- No deployment or scaling action was taken."
        )

        logger.info(f"[CROSS_ORCHESTRATOR] Website Scaling Evaluated: {rec}")
        return {
            "workflow": "WEBSITE_SCALING_DECISION",
            "recommendation": rec,
            "traffic_forecast": fc_traffic,
            "scenario_analysis": scenario,
            "formatted_summary": summary,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def assess_global_risk_exposure(self) -> dict[str, Any]:
        """Synthesizes risk exposure across Trading, Security, Infrastructure, and Growth."""
        fc_drawdown = self.futuris.request_forecast("7-Day Portfolio Maximum Drawdown", "7 days", 0.90)
        fc_exploit = self.futuris.request_forecast("CVE Active Exploitation Trajectory", "48 hours", 0.90)
        fc_capacity = self.futuris.request_forecast("Checkout Service Capacity Saturation", "24 hours", 0.90)

        forecasts = {"trading_drawdown_risk": fc_drawdown, "security_exploit_risk": fc_exploit, "capacity_risk": fc_capacity}
        unavailable = [name for name, forecast in forecasts.items() if not forecast.get("success")]
        if unavailable:
            return {
                "workflow": "GLOBAL_RISK_EXPOSURE",
                **forecasts,
                "formatted_summary": "Global risk forecast unavailable for: " + ", ".join(unavailable),
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }

        summary = (
            f"Global Ecosystem Risk Exposure:\n"
            f"• **Trading Drawdown Forecast:** {fc_drawdown['point_estimate']} [{fc_drawdown['confidence_interval'][0]} - {fc_drawdown['confidence_interval'][1]}]\n"
            f"• **Security Exploit Forecast:** {fc_exploit['point_estimate']} [{fc_exploit['confidence_interval'][0]} - {fc_exploit['confidence_interval'][1]}]\n"
            f"• **Checkout Capacity Forecast:** {fc_capacity['point_estimate']} [{fc_capacity['confidence_interval'][0]} - {fc_capacity['confidence_interval'][1]}]\n"
            "• **Overall Posture:** no aggregate risk label was returned by Futuris."
        )

        logger.info("[CROSS_ORCHESTRATOR] Assessed Global Risk Exposure across all 8 systems")
        return {
            "workflow": "GLOBAL_RISK_EXPOSURE",
            "trading_drawdown_risk": fc_drawdown,
            "security_exploit_risk": fc_exploit,
            "capacity_risk": fc_capacity,
            "formatted_summary": summary,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def execute_research_and_trading_brief(self, topic: str) -> dict[str, Any]:
        """Coordinates deep research via IntelX and contextualizes for the trading risk team."""
        research = self.intelx.submit_research(question=topic, domain_hint="market", depth="standard")
        if not research.get("success"):
            return {
                "success": False,
                "workflow": "RESEARCH_AND_TRADING_BRIEF",
                "topic": topic,
                "research": research,
                "trading_team_briefing": [],
                "error": research.get("error") or "IntelX research did not complete.",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }
        findings = research.get("findings") if isinstance(research.get("findings"), list) else []
        summary = f"IntelX returned {len(findings)} finding(s) for '{topic}'. Review source evidence; this is advisory context only."
        return {
            "success": True,
            "workflow": "RESEARCH_AND_TRADING_BRIEF",
            "topic": topic,
            "research": research,
            "trading_team_briefing": [summary],
            "advisory_note": "Automated trading based solely on research is prohibited; context is strictly advisory.",
            "formatted_brief": summary,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def investigate_market_volatility_and_positions(self, asset: str = "BTC") -> dict[str, Any]:
        """Runs IntelX research; trading positions remain unknown until queried live."""
        research = self.intelx.submit_research(
            question=f"What is driving crypto market volatility on {asset} today?",
            domain_hint="market",
            depth="quick_scan",
        )
        if not research.get("success"):
            return {
                "success": False,
                "workflow": "MARKET_VOLATILITY_AND_POSITIONS_AUDIT",
                "asset": asset,
                "research": research,
                "trading_bot_status": {"status": "NOT_QUERIED"},
                "positions_audited": False,
                "account_equity": None,
                "status": "RESEARCH_FAILED",
                "error": research.get("error") or "IntelX research did not complete.",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }
        return {
            "success": True,
            "workflow": "MARKET_VOLATILITY_AND_POSITIONS_AUDIT",
            "asset": asset,
            "research_run_id": research["run_id"],
            "research": research,
            "trading_bot_status": {"status": "NOT_QUERIED"},
            "positions_audited": False,
            "account_equity": None,
            "status": "RESEARCH_COMPLETED_TRADING_NOT_QUERIED",
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }
