"""Futuris Forecasting Manager Skill for FRIDAY Operating System.

Provides full REST API client wrapping Futuris's probabilistic forecasting SDK:
- request_forecast(target, horizon, confidence_level): Submits probabilistic forecast
- request_scenario(question, base_forecast_id, changes): Runs what-if counterfactual simulation
- get_forecast_status(forecast_id): Retrieves distribution percentiles (p10, p50, p90) and causal drivers
- get_calibration_report(): Retrieves Brier score and empirical calibration curve
- list_recent_forecasts(limit): Lists recent forecasts vs actuals
- Natural voice routing with mandatory confidence intervals (never bare point estimates)
- Invariant: All forecast payloads carry TrustLevel.UNTRUSTED_EXTERNAL
"""

import asyncio
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel
from friday.skills.base_skill import BaseSkill, SkillExecutionResult

logger = get_logger("skills.futuris_manager")


def _run_awaitable(awaitable: Any) -> Any:
    """Run async fleet calls from both sync skills and active event loops."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(awaitable)
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=1, thread_name_prefix="friday-futuris") as pool:
        return pool.submit(asyncio.run, awaitable).result()


@dataclass
class ForecastDriver:
    """Causal driver contributing to probabilistic forecast variance."""
    name: str
    impact_pct: float
    direction: str  # POSITIVE, NEGATIVE, VOLATILITY
    evidence: str


@dataclass
class ProbabilisticForecast:
    """Probabilistic forecast record with explicit confidence intervals."""
    forecast_id: str
    target_metric: str
    horizon: str
    confidence_level: float  # e.g. 0.90 (90%)
    point_estimate: float
    lower_bound: float  # e.g. p05 or p10
    upper_bound: float  # e.g. p95 or p90
    units: str
    drivers: list[ForecastDriver] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: str = "COMPLETED"  # RUNNING, COMPLETED, FAILED, INVALIDATED
    actual_realized: float | None = None
    trust_level: str = TrustLevel.UNTRUSTED_EXTERNAL.value


class FuturisManagerSkill(BaseSkill):
    """Full REST API client & voice interface for Futuris Probabilistic Forecasting Engine."""

    name = "futuris_manager"
    description = "Requests probabilistic metric forecasts, what-if scenarios, and calibration reports from Futuris."
    required_capabilities = ["network_access", "futuris_control"]

    def __init__(self, base_url: str = "http://localhost:8005", forecast_client: Any | None = None) -> None:
        super().__init__()
        self.base_url = base_url
        self.forecast_client = forecast_client
        self._forecasts: dict[str, ProbabilisticForecast] = {}
        self._scenarios: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

    def _live_forecast_request(self, target: str, horizon: str, confidence_level: float) -> dict[str, Any]:
        """Request a forecast from Futuris through the shared fleet client."""
        client = self.forecast_client
        if client is None:
            from friday.ecosystem.fleet_client import get_shared_fleet_client

            client = get_shared_fleet_client()
        return _run_awaitable(client.request_futuris_forecast(
            target=target, horizon=horizon, confidence_level=confidence_level
        ))

    # =========================================================================
    # 1. Core API Methods
    # =========================================================================

    def request_forecast(
        self,
        target: str,
        horizon: str = "24 hours",
        confidence_level: float = 0.90,
    ) -> dict[str, Any]:
        """Delegate to Futuris and preserve its status, uncertainty, and provenance."""
        horizon_code = {
            "1 hour": "1h", "2 hours": "1h", "12 hours": "24h", "24 hours": "24h",
            "48 hours": "7d", "7 days": "7d", "30 days": "30d",
        }.get(horizon.lower(), horizon.lower())
        result = self._live_forecast_request(target, horizon_code, confidence_level)
        result = result if isinstance(result, dict) else {}
        metadata = result.get("metadata") if isinstance(result, dict) else None
        metadata = metadata if isinstance(metadata, dict) else {}
        response = metadata.get("forecast_response")
        response = response if isinstance(response, dict) else {}
        prediction = response.get("prediction") if isinstance(response.get("prediction"), dict) else {}
        status = str(response.get("status") or metadata.get("status") or "UNAVAILABLE")
        presentation = response.get("presentation") if isinstance(response.get("presentation"), dict) else {}
        model_metadata = response.get("model_metadata") if isinstance(response.get("model_metadata"), dict) else {}
        raw_drivers = response.get("drivers_identified")
        raw_drivers = raw_drivers if isinstance(raw_drivers, list) else []
        point = prediction.get("point_estimate")
        low = prediction.get("lower_bound")
        high = prediction.get("upper_bound")
        forecast_id = str(response.get("futuris_forecast_id") or metadata.get("forecast_id") or "")
        if not result.get("success") or status.upper() in {"BLOCKED", "INSUFFICIENT_DATA"} or point is None or low is None or high is None:
            return {
                "success": False,
                "status": status,
                "target": target,
                "horizon": horizon_code,
                "error": metadata.get("error") or presentation.get("summary") or "Futuris did not return a forecast with an uncertainty interval.",
                "forecast_id": forecast_id or None,
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                "provenance": response.get("evidence_source"),
            }

        drivers = [
            ForecastDriver(
                name=str(driver.get("metric", "unreported")),
                impact_pct=float(driver["correlation"]) * 100.0,
                direction="POSITIVE" if float(driver["correlation"]) > 0 else "NEGATIVE",
                evidence=str(driver.get("lead_time", "evidence detail not reported")),
            )
            for driver in raw_drivers
            if isinstance(driver, dict) and isinstance(driver.get("correlation"), (int, float))
        ]
        fc = ProbabilisticForecast(
            forecast_id=forecast_id,
            target_metric=target,
            horizon=horizon_code,
            confidence_level=confidence_level,
            point_estimate=float(point),
            lower_bound=float(low),
            upper_bound=float(high),
            units=str(model_metadata.get("units", "not reported")),
            drivers=drivers,
            status=status,
        )
        with self._lock:
            self._forecasts[forecast_id] = fc
        return {
            "success": True,
            "forecast_id": forecast_id,
            "target": target,
            "horizon": horizon_code,
            "confidence_level": confidence_level,
            "point_estimate": fc.point_estimate,
            "confidence_interval": [fc.lower_bound, fc.upper_bound],
            "drivers_count": len(drivers),
            "status": status,
            "provenance": response.get("evidence_source"),
            "evidence_class": response.get("evidence_class"),
            "confidence": response.get("confidence"),
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def request_scenario(
        self,
        question: str,
        base_forecast_id: str,
        changes: dict[str, Any],
    ) -> dict[str, Any]:
        """Request a scenario from Futuris using the recorded base forecast."""
        client = self.forecast_client
        if client is None:
            from friday.ecosystem.fleet_client import get_shared_fleet_client

            client = get_shared_fleet_client()
        method = getattr(client, "request_futuris_scenario", None)
        if method is None:
            return {"success": False, "status": "UNAVAILABLE", "error": "Live scenario API is not available on the configured client."}
        changes_list = [
            {"metric": str(metric), "change_pct": float(value)}
            for metric, value in changes.items()
            if isinstance(value, (int, float)) and not isinstance(value, bool)
        ]
        result = _run_awaitable(method(question, base_forecast_id, changes_list))
        result = result if isinstance(result, dict) else {}
        metadata = result.get("metadata") if isinstance(result.get("metadata"), dict) else {}
        data = metadata.get("scenario_response") if isinstance(metadata.get("scenario_response"), dict) else {}
        if not result.get("success") or not data:
            return {
                "success": False, "status": "UNAVAILABLE",
                "error": str(metadata.get("error") or "Futuris returned no scenario result."),
                "question": question, "base_forecast_id": base_forecast_id,
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }
        comparison = data.get("comparison_to_baseline") if isinstance(data.get("comparison_to_baseline"), dict) else {}
        baseline = comparison.get("baseline_prediction")
        divergent = data.get("divergent_prediction")
        scenario = {
            "success": True,
            "scenario_id": str(data.get("scenario_id") or ""),
            "question": question,
            "base_forecast_id": base_forecast_id,
            "simulated_estimate": divergent,
            "simulated_interval": data.get("presentation", {}).get("range") if isinstance(data.get("presentation"), dict) else None,
            "delta_pct": comparison.get("delta_percentage"),
            "risk_assessment": data.get("risk_assessment"),
            "baseline_estimate": baseline,
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }
        self._scenarios[scenario["scenario_id"]] = scenario
        return scenario

    def get_forecast_status(self, forecast_id: str) -> dict[str, Any] | None:
        """Retrieves forecast status, distribution bounds, and drivers."""
        with self._lock:
            fc = self._forecasts.get(forecast_id)
            if not fc:
                return None
            return {
                "forecast_id": fc.forecast_id,
                "target_metric": fc.target_metric,
                "horizon": fc.horizon,
                "confidence_level": fc.confidence_level,
                "point_estimate": fc.point_estimate,
                "confidence_interval": [fc.lower_bound, fc.upper_bound],
                "units": fc.units,
                "drivers": [
                    {"name": d.name, "impact_pct": d.impact_pct, "direction": d.direction, "evidence": d.evidence}
                    for d in fc.drivers
                ],
                "status": fc.status,
                "created_at": fc.created_at,
                "trust_level": fc.trust_level,
            }

    def get_calibration_report(self) -> dict[str, Any]:
        """Read the measured calibration report, or state that no report arrived."""
        client = self.forecast_client
        if client is None:
            from friday.ecosystem.fleet_client import get_shared_fleet_client

            client = get_shared_fleet_client()
        method = getattr(client, "get_futuris_calibration_report", None)
        empty = {
            "engine": "Futuris Probabilistic Forecaster", "brier_score": None,
            "calibration_error_pct": None, "total_resolved_forecasts": 0,
            "empirical_coverage_90ci": None, "status": "UNMEASURED",
            "interpretation": "Futuris calibration was not returned to this FRIDAY process.",
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }
        if method is None:
            return empty
        result = _run_awaitable(method())
        result = result if isinstance(result, dict) else {}
        metadata = result.get("metadata") if isinstance(result.get("metadata"), dict) else {}
        data = metadata.get("calibration_response") if isinstance(metadata.get("calibration_response"), dict) else {}
        if not result.get("success") or not data:
            return empty
        recent = data.get("recent_accuracy_summary") if isinstance(data.get("recent_accuracy_summary"), dict) else {}
        ece = data.get("overall_ece")
        brier = recent.get("brier_score")
        coverage = recent.get("coverage_90_pct")
        return {
            "engine": "Futuris Probabilistic Forecaster",
            "brier_score": brier if isinstance(brier, (int, float)) else None,
            "calibration_error_pct": ece * 100 if isinstance(ece, (int, float)) else None,
            "total_resolved_forecasts": recent.get("resolved_samples", 0),
            "empirical_coverage_90ci": coverage if isinstance(coverage, (int, float)) else None,
            "status": recent.get("calibration_status", "UNMEASURED").upper(),
            "interpretation": str(recent.get("summary") or "Calibration values are those returned by Futuris."),
            "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
        }

    def list_recent_forecasts(self, limit: int = 5) -> list[dict[str, Any]]:
        """Lists forecasts returned by Futuris, or an empty list if none arrived."""
        client = self.forecast_client
        if client is None:
            from friday.ecosystem.fleet_client import get_shared_fleet_client

            client = get_shared_fleet_client()
        method = getattr(client, "list_futuris_forecasts", None)
        if method is not None:
            result = _run_awaitable(method(limit))
            result = result if isinstance(result, dict) else {}
            metadata = result.get("metadata") if isinstance(result.get("metadata"), dict) else {}
            items = metadata.get("forecasts")
            if result.get("success") and isinstance(items, list):
                converted = []
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    status = str(item.get("status") or "unknown")
                    if status.upper() in {"BLOCKED", "INSUFFICIENT_DATA", "FAILED", "CANCELLED"}:
                        continue
                    low, high = item.get("range_lower"), item.get("range_upper")
                    if low is None or high is None:
                        continue
                    converted.append({
                        "forecast_id": str(item.get("forecast_id") or ""),
                        "target_metric": str(item.get("target") or "unknown"),
                        "horizon": str(item.get("horizon") or "not reported"),
                        "point_estimate": item.get("prediction"),
                        "interval": [low, high] if low is not None and high is not None else [],
                        "units": "not reported", "status": status,
                        "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                    })
                return converted
            return []
        with self._lock:
            fcs = list(self._forecasts.values())[-limit:]
            return [
                {
                    "forecast_id": f.forecast_id,
                    "target_metric": f.target_metric,
                    "horizon": f.horizon,
                    "point_estimate": f.point_estimate,
                    "interval": [f.lower_bound, f.upper_bound],
                    "units": f.units,
                    "status": f.status,
                    "created_at": f.created_at,
                    "trust_level": f.trust_level,
                }
                for f in fcs
            ]

    # =========================================================================
    # 2. Skill Execution & Natural Voice Routing
    # =========================================================================

    def execute(
        self,
        user_request: str,
        agent: Any | None = None,
        tool_registry: Any | None = None,
        llm_provider: Any | None = None,
        authorizer: Any | None = None,
        **kwargs: Any,
    ) -> SkillExecutionResult:
        """Processes natural language forecasting commands with strict uncertainty intervals."""
        clean = user_request.strip()
        clean_lower = clean.lower()

        try:
            # 1. "How accurate are Futuris predictions?"
            if any(k in clean_lower for k in ["how accurate", "calibration report", "accuracy of futuris"]):
                cal = self.get_calibration_report()
                spoken = "Futuris calibration is unmeasured in this FRIDAY client; I cannot report an accuracy score yet."
                return SkillExecutionResult(skill_name=self.name, success=True, output=spoken, step_results=[{"action": "calibration", "data": cal}])

            # 2. "Show me forecast trends"
            if any(k in clean_lower for k in ["forecast trends", "show me forecast trends", "recent forecasts"]):
                recent = self.list_recent_forecasts(limit=3)
                lines = ["📈 **Futuris Probabilistic Forecast Trends:**"]
                for f in recent:
                    interval = f.get("interval") or []
                    uncertainty = f"[{interval[0]} - {interval[1]} {f['units']}]" if len(interval) == 2 else "interval not reported"
                    lines.append(f"• **{f['target_metric']}** ({f['horizon']}): `{f['point_estimate']}` {uncertainty} — Status: `{f['status']}`")
                if not recent:
                    lines.append("No forecasts have been received by this FRIDAY process yet.")
                spoken = "\n".join(lines)
                return SkillExecutionResult(skill_name=self.name, success=True, output=spoken, step_results=[{"action": "forecast_trends", "data": recent}])

            # 3. "Run a scenario: what if [change]?"
            if "run a scenario" in clean_lower or "what if" in clean_lower:
                message = "This voice request does not identify a persisted base forecast and explicit scenario inputs; no scenario was run."
                return SkillExecutionResult(skill_name=self.name, success=False, output=message, step_results=[{"action": "scenario", "data": {"success": False, "status": "UNAVAILABLE", "error": message}}], error=message)

            # 4. "What are the chances of [event]?"
            if clean_lower.startswith("what are the chances of") or "chances of" in clean_lower:
                target = clean_lower.replace("what are the chances of", "").strip()
                fc_res = self.request_forecast(target=target, horizon="24 hours", confidence_level=0.90)
                if not fc_res.get("success"):
                    return SkillExecutionResult(skill_name=self.name, success=False, output=f"Futuris did not return a usable forecast: {fc_res.get('error', 'unavailable')}.", step_results=[{"action": "chances", "data": fc_res}], error=str(fc_res.get("error", "unavailable")))
                spoken = (
                    f"Futuris returned an estimate of {fc_res['point_estimate']} [{fc_res['confidence_interval'][0]} - {fc_res['confidence_interval'][1]}] "
                    f"for {target}. This is not an event probability unless Futuris reports a probability field."
                )
                return SkillExecutionResult(skill_name=self.name, success=True, output=spoken, step_results=[{"action": "chances", "data": fc_res}])

            # 5. "What does Futuris predict for [metric]?" / Default Forecast
            target_metric = clean
            for prefix in ["what does futuris predict for", "predict", "forecast"]:
                if clean_lower.startswith(prefix):
                    target_metric = clean[len(prefix):].strip()
                    break

            target_metric = target_metric.rstrip("?.!:")
            if not target_metric:
                target_metric = "System Capacity"

            fc_res = self.request_forecast(target=target_metric, horizon="24 hours", confidence_level=0.90)
            if not fc_res.get("success"):
                return SkillExecutionResult(skill_name=self.name, success=False, output=f"Futuris did not return a usable forecast: {fc_res.get('error', 'unavailable')}.", step_results=[{"action": "predict", "data": fc_res}], error=str(fc_res.get("error", "unavailable")))
            p_low, p_high = fc_res["confidence_interval"]
            spoken = (
                f"Futuris Prediction for {target_metric}: Estimated value is {fc_res['point_estimate']} "
                f"[{p_low} - {p_high}] over {fc_res['horizon']}. "
                f"Data provenance: {fc_res.get('evidence_class') or 'not reported'}; source: {fc_res.get('provenance') or 'not reported'}."
            )
            return SkillExecutionResult(skill_name=self.name, success=True, output=spoken, step_results=[{"action": "predict", "data": fc_res}])

        except Exception as e:
            logger.error(f"[FUTURIS_MANAGER] Execution error: {e}", exc_info=True)
            return SkillExecutionResult(skill_name=self.name, success=False, output=f"Futuris forecasting error: {e}", error=str(e))
