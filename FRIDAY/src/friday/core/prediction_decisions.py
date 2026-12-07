"""Prediction-Informed Decision Engine for FRIDAY.

Consults relevant Futuris probabilistic forecasts before making ecosystem decisions:
- Forge Task Submission: Checks capacity forecast; suggests queuing if resource saturation >= 80%
- Trading Decisions: Injects volatility and drawdown forecast bounds into trading advisory context
- Nexus Campaigns: Checks traffic forecast to recommend optimal timing
- Sentinel Scans: Checks threat escalation & exploitation probability forecast to set scan urgency
- INVARIANT: Predictions are always inputs to decisions, never autonomous decision-makers.
- All forecast artifacts carry TrustLevel.UNTRUSTED_EXTERNAL.
"""

import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.skills.futuris_manager import FuturisManagerSkill

logger = get_logger("core.prediction_decisions")


@dataclass
class DecisionContext:
    """Enriched decision context containing probabilistic forecasts."""
    domain: str  # forge, trading, nexus, sentinel
    recommendation: str  # PROCEED, QUEUE, DEFER, ADJUST_TIMING, ESCALATE
    forecast_id: str | None
    target_metric: str
    point_estimate: float | None
    confidence_interval: list[float]
    rationale: str
    trust_level: str = TrustLevel.UNTRUSTED_EXTERNAL.value
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PredictionInformedDecisionEngine:
    """Provides predictive decision support across all ecosystem operations."""

    def __init__(self, futuris_skill: FuturisManagerSkill | None = None) -> None:
        self.futuris = futuris_skill or FuturisManagerSkill()
        self._lock = threading.RLock()

    @staticmethod
    def _unavailable(domain: str, target: str, forecast: dict[str, Any]) -> DecisionContext:
        reason = str(forecast.get("error") or "Futuris returned no usable forecast.")
        return DecisionContext(
            domain=domain,
            recommendation="FORECAST_UNAVAILABLE",
            forecast_id=forecast.get("forecast_id"),
            target_metric=target,
            point_estimate=None,
            confidence_interval=[],
            rationale=reason,
        )

    def evaluate_forge_task_submission(self, task_spec: dict[str, Any]) -> DecisionContext:
        """Evaluates compiler capacity forecast before submitting a Forge build task."""
        target = "Forge Cluster CPU & Memory Capacity"
        fc = self.futuris.request_forecast(target=target, horizon="2 hours", confidence_level=0.90)
        if not fc.get("success"):
            return self._unavailable("forge", target, fc)
        p_high = fc["confidence_interval"][1]

        if p_high >= 80.0:
            rec = "QUEUE"
            rat = (
                f"Futuris returned {fc['point_estimate']} [{fc['confidence_interval'][0]} - {p_high}]. "
                "The reported upper bound crosses the configured queue threshold; review before scheduling."
            )
        else:
            rec = "PROCEED"
            rat = (
                f"Futuris returned {fc['point_estimate']} [{fc['confidence_interval'][0]} - {p_high}]. "
                "The reported upper bound is below the configured queue threshold; this is advisory, not a safety guarantee."
            )

        logger.info(f"[PREDICTION_DECISION] Forge Evaluation: {rec} — {rat}")
        return DecisionContext(
            domain="forge",
            recommendation=rec,
            forecast_id=fc["forecast_id"],
            target_metric=target,
            point_estimate=fc["point_estimate"],
            confidence_interval=fc["confidence_interval"],
            rationale=rat,
        )

    def enrich_trading_advisory_context(self, market_state: dict[str, Any]) -> DecisionContext:
        """Injects volatility forecast into trading advisory context (advisory only)."""
        target = "Crypto Market Volatility Index"
        fc = self.futuris.request_forecast(target=target, horizon="24 hours", confidence_level=0.90)
        if not fc.get("success"):
            return self._unavailable("trading", target, fc)
        p_high = fc["confidence_interval"][1]

        rat = (
            f"Futuris returned a 24h market volatility forecast of {fc['point_estimate']} "
            f"[{fc['confidence_interval'][0]} - {p_high}]. "
            f"Your trading bot's advisory will receive this context for risk evaluation."
        )

        logger.info(f"[PREDICTION_DECISION] Trading Advisory Context Enriched: {rat}")
        return DecisionContext(
            domain="trading",
            recommendation="ADVISORY_CONTEXT_INJECTED",
            forecast_id=fc["forecast_id"],
            target_metric=target,
            point_estimate=fc["point_estimate"],
            confidence_interval=fc["confidence_interval"],
            rationale=rat,
        )

    def evaluate_nexus_campaign_timing(self, campaign_spec: dict[str, Any]) -> DecisionContext:
        """Evaluates website visitor traffic forecast to recommend optimal campaign launch timing."""
        target = "Nexus Website Visitor Traffic"
        fc = self.futuris.request_forecast(target=target, horizon="48 hours", confidence_level=0.90)
        if not fc.get("success"):
            return self._unavailable("nexus", target, fc)
        p_low, p_high = fc["confidence_interval"]

        rat = (
            f"Futuris returned a visitor traffic estimate of {fc['point_estimate']} [{p_low} - {p_high}] "
            "for the requested horizon. This forecast does not identify a peak conversion time."
        )

        logger.info(f"[PREDICTION_DECISION] Nexus Campaign Timing: {rat}")
        return DecisionContext(
            domain="nexus",
            recommendation="ADVISORY_CONTEXT_ONLY",
            forecast_id=fc["forecast_id"],
            target_metric=target,
            point_estimate=fc["point_estimate"],
            confidence_interval=fc["confidence_interval"],
            rationale=rat,
        )

    def evaluate_sentinel_scan_urgency(self, asset_target: str, cve_id: str) -> DecisionContext:
        """Evaluates exploitation probability forecast to configure Sentinel scan mode & urgency."""
        target = f"Exploitation Probability for {cve_id}"
        fc = self.futuris.request_forecast(target=target, horizon="24 hours", confidence_level=0.90)
        if not fc.get("success"):
            return self._unavailable("sentinel", target, fc)
        p_high = fc["confidence_interval"][1]

        if p_high >= 70.0:
            rec = "ESCALATE_IMMEDIATE"
            rat = (
                f"Futuris's reported upper bound {p_high} crosses the configured review threshold "
                f"for {cve_id}. This forecast alone does not establish an exploitation probability."
            )
        else:
            rec = "STANDARD_SCHEDULE"
            rat = (
                f"Futuris returned {fc['point_estimate']} [{fc['confidence_interval'][0]} - {p_high}] "
                "and its upper bound is below the configured review threshold. This is advisory only."
            )

        logger.info(f"[PREDICTION_DECISION] Sentinel Urgency: {rec} — {rat}")
        return DecisionContext(
            domain="sentinel",
            recommendation=rec,
            forecast_id=fc["forecast_id"],
            target_metric=target,
            point_estimate=fc["point_estimate"],
            confidence_interval=fc["confidence_interval"],
            rationale=rat,
        )
