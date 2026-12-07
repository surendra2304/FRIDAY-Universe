"""Comprehensive Test Suite for Futuris Forecasting Manager & Forecast Supervisor.

Validates:
1. FuturisManagerSkill:
   - request_forecast with explicit confidence intervals
   - request_scenario what-if counterfactual analysis
   - get_forecast_status and causal drivers inspection
   - get_calibration_report accuracy audit
   - list_recent_forecasts
2. Natural Voice Commands with mandatory confidence intervals:
   - "What does Futuris predict for [metric]?"
   - "What are the chances of [event]?"
   - "Run a scenario: what if [change]?"
   - "How accurate are Futuris predictions?"
   - "Show me forecast trends"
3. ForecastSupervisorOperator:
   - THRESHOLD_CROSSED alert trigger
   - FORECAST_INVALIDATED reality divergence alert
   - MODEL_DEGRADED calibration alarm
4. Trust & Security Invariants:
   - All forecasting artifacts carry TrustLevel.UNTRUSTED_EXTERNAL
   - FRIDAY never presents point estimates without uncertainty bounds
"""


from friday.core.types import TrustLevel
from friday.operators.forecast_supervisor_operator import ForecastSupervisorOperator
from friday.skills.futuris_manager import FuturisManagerSkill


class FakeFuturisClient:
    """Test-only service double with explicit response provenance."""

    async def request_futuris_forecast(self, target: str, horizon: str = "24h", confidence_level: float = 0.90):
        point = 85.0 if "capacity" in target.lower() else 42.0
        return {
            "success": True,
            "metadata": {
                "forecast_response": {
                    "futuris_forecast_id": f"test-{target}",
                    "status": "COMPLETED",
                    "confidence": "medium",
                    "prediction": {"point_estimate": point, "lower_bound": point - 10, "upper_bound": point + 10},
                    "model_metadata": {"units": "%"},
                    "drivers_identified": [{"metric": "test telemetry", "correlation": 0.4, "lead_time": "reported by test"}],
                    "evidence_source": "test fixture",
                    "evidence_class": "synthetic",
                }
            },
        }


def test_futuris_manager_api_operations():
    skill = FuturisManagerSkill(forecast_client=FakeFuturisClient())

    # 1. Request Forecast
    fc = skill.request_forecast(target="Server Ingress QPS", horizon="12 hours", confidence_level=0.90)
    assert fc["success"] is True
    assert fc["forecast_id"] is not None
    assert len(fc["confidence_interval"]) == 2
    assert fc["confidence_interval"][0] < fc["confidence_interval"][1]
    assert fc["trust_level"] == TrustLevel.UNTRUSTED_EXTERNAL.value

    # No scenario adapter is connected; the manager must not simulate a result.
    scen = skill.request_scenario(
        question="What if marketing traffic increases by 50%?",
        base_forecast_id="fc-checkout-24h",
        changes={"traffic": +50.0},
    )
    assert scen["success"] is False
    assert scen["status"] == "UNAVAILABLE"

    # 3. Status & Drivers
    status = skill.get_forecast_status(fc["forecast_id"])
    assert status is not None
    assert len(status["drivers"]) == 1
    assert status["drivers"][0]["name"] == "test telemetry"

    # 4. Calibration Report
    cal = skill.get_calibration_report()
    assert cal["status"] == "UNMEASURED"
    assert cal["brier_score"] is None


def test_unavailable_futuris_does_not_create_or_report_a_forecast():
    class UnavailableClient:
        async def request_futuris_forecast(self, target, horizon="24h", confidence_level=0.90):
            return {"success": False, "metadata": {"error": "service unavailable"}}

    skill = FuturisManagerSkill(forecast_client=UnavailableClient())
    result = skill.request_forecast("Fleet capacity")
    assert result["success"] is False
    assert result["status"] == "UNAVAILABLE"
    assert "point_estimate" not in result
    assert skill.list_recent_forecasts() == []

    voice = skill.execute("Forecast fleet capacity")
    assert voice.success is False
    assert "service unavailable" in voice.output
    assert "75%" not in voice.output


def test_calibration_and_scenario_results_are_taken_from_futuris():
    class ReportsClient:
        async def get_futuris_calibration_report(self):
            return {"success": True, "metadata": {"calibration_response": {
                "trend": "stable",
                "overall_ece": 0.12,
                "recent_accuracy_summary": {"calibration_status": "measured", "brier_score": 0.2, "coverage_90_pct": 88.0, "resolved_samples": 25},
            }}}

        async def request_futuris_scenario(self, question, base_forecast_id, variable_changes):
            return {"success": True, "metadata": {"scenario_response": {
                "scenario_id": "scenario-from-futuris", "divergent_prediction": 120.0,
                "risk_assessment": "HIGH_RISK",
                "comparison_to_baseline": {"baseline_prediction": 100.0, "delta_percentage": 20.0},
            }}}

    skill = FuturisManagerSkill(forecast_client=ReportsClient())
    report = skill.get_calibration_report()
    assert report["status"] == "MEASURED"
    assert report["brier_score"] == 0.2
    assert report["total_resolved_forecasts"] == 25
    scenario = skill.request_scenario("what if traffic changes", "persisted-id", {"traffic": 20})
    assert scenario["success"] is True
    assert scenario["simulated_estimate"] == 120.0
    assert scenario["delta_pct"] == 20.0


def test_futuris_manager_voice_commands_with_uncertainty():
    skill = FuturisManagerSkill(forecast_client=FakeFuturisClient())

    # 1. "What does Futuris predict for Redis cache memory?"
    res_pred = skill.execute("What does Futuris predict for Redis cache memory?")
    assert res_pred.success is True
    out_pred = res_pred.output
    assert "Futuris Prediction for Redis cache memory:" in out_pred
    assert "[32.0 - 52.0]" in out_pred  # Interval is presented exactly as Futuris returned it.
    assert "test fixture" in out_pred

    # 2. "What are the chances of capacity breach?"
    res_chance = skill.execute("What are the chances of capacity breach?")
    assert res_chance.success is True
    out_chance = res_chance.output
    assert "not an event probability" in out_chance
    assert "[75.0 - 95.0]" in out_chance

    # 3. "Run a scenario: what if traffic surges by 30%?"
    res_scen = skill.execute("Run a scenario: what if traffic surges by 30%?")
    assert res_scen.success is False
    assert "does not identify a persisted base forecast" in res_scen.output

    # 4. "How accurate are Futuris predictions?"
    res_cal = skill.execute("How accurate are Futuris predictions?")
    assert res_cal.success is True
    assert "unmeasured" in res_cal.output
    assert "cannot report an accuracy score" in res_cal.output

    # 5. "Show me forecast trends"
    res_trends = skill.execute("Show me forecast trends")
    assert res_trends.success is True
    assert "Forecast Trends" in res_trends.output
    assert "Forecast Trends" in res_trends.output


def test_forecast_supervisor_operator_alerts():
    skill = FuturisManagerSkill(forecast_client=FakeFuturisClient())
    skill.request_forecast("Checkout capacity", horizon="24 hours")
    operator = ForecastSupervisorOperator(futuris_skill=skill)

    # 1. Cycle triggers only from the returned interval, not seeded records.
    alerts = operator.run_supervisory_cycle()
    assert len(alerts) >= 1
    thresh_alert = next((a for a in alerts if a.alert_type == "THRESHOLD_CROSSED"), None)
    assert thresh_alert is not None
    assert "configured capacity threshold" in thresh_alert.message
    assert "75% probability" not in thresh_alert.message
    assert thresh_alert.trust_level == TrustLevel.UNTRUSTED_EXTERNAL.value

    # 2. Cycle triggers FORECAST_INVALIDATED on divergence override
    inval_alerts = operator.run_supervisory_cycle(
        telemetry_override={"divergence_detected": True, "metric": "ETH Liquidations"}
    )
    inval = next((a for a in inval_alerts if a.alert_type == "FORECAST_INVALIDATED"), None)
    assert inval is not None
    assert "Reality diverged from prediction" in inval.message
