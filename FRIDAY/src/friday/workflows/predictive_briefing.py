"""Predictive Briefing Workflow for FRIDAY.

Compiles daily and weekly predictive intelligence debriefs alongside operational status:
1. Daily Predictive Briefing:
   - Tomorrow's Outlook: Traffic for Nexus, Capacity for Forge, Volatility for Trading Bot
   - Risk Horizon: Probability-weighted risk matrix across all systems for next 48 hours
   - Opportunity Signals: Forecasted positive trends and high-probability tailwinds
   - Confidence Assessment: Calibration-backed reliability scoring indicating trustworthy forecasts
2. Weekly Predictive Review:
   - Forecast accuracy over past week per system and metric type
   - Trend changes (improving vs degrading calibration)
   - Upcoming week predictions summary
3. Natural Voice Commands:
   - "What's the forecast for tomorrow?" -> Multi-system predictive summary
   - "What risks are coming?" -> Probability-weighted risk list
   - "How reliable are these predictions?" -> Calibration & Brier score summary
- Invariant: Predictions are always presented with explicit confidence intervals; TrustLevel.UNTRUSTED_EXTERNAL.
"""

import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.skills.futuris_manager import FuturisManagerSkill

logger = get_logger("workflows.predictive_briefing")


@dataclass
class PredictiveBriefingSnapshot:
    """Snapshot of a compiled daily or weekly predictive briefing."""
    briefing_id: str
    briefing_type: str  # DAILY_PREDICTIVE, WEEKLY_PREDICTIVE
    spoken_summary: str
    markdown_report: str
    outlook: dict[str, Any]
    risk_horizon: list[dict[str, Any]]
    opportunity_signals: list[dict[str, Any]]
    confidence_assessment: dict[str, Any]
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    trust_level: str = TrustLevel.UNTRUSTED_EXTERNAL.value


class PredictiveBriefingWorkflow:
    """Orchestrates daily predictive briefings and weekly accuracy retrospectives."""

    def __init__(self, futuris_skill: FuturisManagerSkill | None = None) -> None:
        self.futuris = futuris_skill or FuturisManagerSkill()
        self._history: list[PredictiveBriefingSnapshot] = []
        self._lock = threading.RLock()

    def generate_daily_predictive_briefing(self) -> PredictiveBriefingSnapshot:
        """Generates daily multi-pillar predictive briefing."""
        with self._lock:
            bid = f"brf-pred-{len(self._history)+1:03d}"
            fc_nexus = self.futuris.request_forecast("Nexus Website Traffic", "24 hours", 0.90)
            fc_forge = self.futuris.request_forecast("Forge Compiler Node Load", "24 hours", 0.90)
            fc_trade = self.futuris.request_forecast("Crypto Volatility Index", "24 hours", 0.90)
            outlook = {
                "nexus_traffic": fc_nexus,
                "forge_capacity": fc_forge,
                "trading_volatility": fc_trade,
            }
            cal = self.futuris.get_calibration_report()
            conf_assess = {
                "brier_score": cal.get("brier_score"),
                "status": cal.get("status", "UNMEASURED"),
            }
            risk_horizon: list[dict[str, Any]] = []
            opportunity_signals: list[dict[str, Any]] = []

            def describe(label: str, forecast: dict[str, Any]) -> str:
                if not forecast.get("success"):
                    return f"{label}: forecast unavailable — {forecast.get('error', 'Futuris returned no forecast')}"
                lo, hi = forecast["confidence_interval"]
                provenance = forecast.get("evidence_class") or "not reported"
                return f"{label}: {forecast['point_estimate']} [{lo} - {hi}] (Futuris-reported interval; provenance: {provenance})"

            spoken = "Tomorrow's Futuris outlook. " + "; ".join([
                describe("Nexus traffic", fc_nexus),
                describe("Forge load", fc_forge),
                describe("Market volatility", fc_trade),
            ]) + ". Calibration is " + str(conf_assess["status"]).lower() + "."
            lines = [
                f"# 🔮 FRIDAY Daily Predictive Intelligence Briefing — {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
                "",
                "> Forecasts, uncertainty intervals, and provenance below are shown as returned by Futuris.",
                "",
                "## 🌅 1. Tomorrow's Multi-System Outlook",
                f"- {describe('Nexus Website Traffic', fc_nexus)}",
                f"- {describe('Forge Compiler Node Load', fc_forge)}",
                f"- {describe('Trading Volatility', fc_trade)}",
                "",
                "## ⚠️ 2. Risk Horizon",
                "No separate risk probabilities were returned by this briefing request.",
                "",
                "## 🚀 3. Opportunity Signals",
                "No opportunity signals were returned by this briefing request.",
                "",
                "## 🎯 4. Calibration",
                f"- **Status:** `{conf_assess['status']}`",
                f"- **Brier score:** `{conf_assess['brier_score'] if conf_assess['brier_score'] is not None else 'not measured'}`",
            ]

            md_report = "\n".join(lines)
            snapshot = PredictiveBriefingSnapshot(
                briefing_id=bid,
                briefing_type="DAILY_PREDICTIVE",
                spoken_summary=spoken,
                markdown_report=md_report,
                outlook=outlook,
                risk_horizon=risk_horizon,
                opportunity_signals=opportunity_signals,
                confidence_assessment=conf_assess,
            )
            self._history.append(snapshot)
            logger.info(f"[PREDICTIVE_BRIEFING] Generated Daily Predictive Briefing '{bid}'")
            return snapshot

    def generate_weekly_predictive_review(self) -> dict[str, Any]:
        """Reports measured calibration without inventing accuracy history or forecasts."""
        with self._lock:
            cal = self.futuris.get_calibration_report()
            review = {
                "period": "Past 7 Days",
                "overall_accuracy_pct": None,
                "brier_score": cal.get("brier_score"),
                "calibration_status": cal.get("status", "UNMEASURED"),
                "breakdown_by_system": {},
                "upcoming_week_forecast": [],
                "message": "No measured weekly accuracy or upcoming-week forecast is available through this FRIDAY client.",
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }
            logger.info("[PREDICTIVE_BRIEFING] Compiled Weekly Predictive Review")
            return review

    def execute_voice_query(self, query: str) -> str:
        """Handles natural voice queries regarding tomorrow's forecast, upcoming risks, and calibration."""
        q_lower = query.lower().strip()

        # 1. "What's the forecast for tomorrow?"
        if any(k in q_lower for k in ["forecast for tomorrow", "tomorrow's forecast", "predict tomorrow"]):
            snap = self.generate_daily_predictive_briefing()
            return snap.spoken_summary

        # 2. "What risks are coming?"
        if any(k in q_lower for k in ["what risks are coming", "risks coming", "upcoming risks", "risk horizon"]):
            snap = self.generate_daily_predictive_briefing()
            lines = ["⚠️ **Upcoming 48-Hour Probability-Weighted Risks:**"]
            lines.append("No separate risk probabilities were returned by this briefing request.")
            return "\n".join(lines)

        # 3. "How reliable are these predictions?"
        if any(k in q_lower for k in ["how reliable", "reliable are these predictions", "confidence in predictions"]):
            cal = self.futuris.get_calibration_report()
            score = cal.get("brier_score")
            return f"Futuris calibration is {str(cal.get('status', 'unmeasured')).lower()}. " + (f"The reported Brier score is {score}." if score is not None else "No measured Brier score is available through this FRIDAY client.")

        # Fallback to daily forecast
        snap = self.generate_daily_predictive_briefing()
        return snap.spoken_summary
