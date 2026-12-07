"""Comprehensive Test Suite for Predictive Briefings and Ecosystem Forecast Dashboard.

Validates:
1. PredictiveBriefingWorkflow:
   - Daily predictive briefing generation with spoken summary and markdown report
   - Multi-system outlook (Nexus traffic, Forge capacity, Trading volatility)
   - 48-hour probability-weighted risk horizon
   - Opportunity signals
   - Weekly predictive review compilation with per-system breakdown
2. Natural Voice Commands:
   - "What's the forecast for tomorrow?"
   - "What risks are coming?"
   - "How reliable are these predictions?"
3. EcosystemForecastDashboard:
   - Full dashboard rendering
   - Active forecast tables, risk heatmap, scenario explorer, and calibration matrix
4. Trust & Security Invariants:
   - Predictions always presented with explicit confidence intervals
   - Tagged TrustLevel.UNTRUSTED_EXTERNAL
"""


from friday.core.types import TrustLevel
from friday.skills.futuris_manager import FuturisManagerSkill
from friday.ui.forecast_panel import EcosystemForecastDashboard
from friday.workflows.predictive_briefing import PredictiveBriefingWorkflow


class _ForecastFixture:
    async def request_futuris_forecast(self, target: str, horizon: str = "24h", confidence_level: float = 0.90):
        return {"success": True, "metadata": {"forecast_response": {
            "futuris_forecast_id": f"fixture-{target}", "status": "COMPLETED",
            "prediction": {"point_estimate": 42.0, "lower_bound": 32.0, "upper_bound": 52.0},
            "drivers_identified": [], "evidence_class": "synthetic", "evidence_source": "test fixture",
        }}}


def test_daily_predictive_briefing_generation():
    skill = FuturisManagerSkill(forecast_client=_ForecastFixture())
    workflow = PredictiveBriefingWorkflow(futuris_skill=skill)

    snapshot = workflow.generate_daily_predictive_briefing()
    assert snapshot.briefing_type == "DAILY_PREDICTIVE"
    assert snapshot.trust_level == TrustLevel.UNTRUSTED_EXTERNAL.value

    # Spoken summary contains outlook, risk, calibration
    spoken = snapshot.spoken_summary
    assert "Nexus traffic:" in spoken
    assert "Forge load:" in spoken
    assert "Market volatility:" in spoken
    assert "[32.0 - 52.0]" in spoken  # Uncertainty interval as returned by the fixture.
    assert "Calibration is unmeasured" in spoken

    # Markdown report contains structured sections
    md = snapshot.markdown_report
    assert "1. Tomorrow's Multi-System Outlook" in md
    assert "2. Risk Horizon" in md
    assert "3. Opportunity Signals" in md
    assert "4. Calibration" in md
    assert "75% probability" not in md


def test_weekly_predictive_review_compilation():
    skill = FuturisManagerSkill(forecast_client=_ForecastFixture())
    workflow = PredictiveBriefingWorkflow(futuris_skill=skill)

    review = workflow.generate_weekly_predictive_review()
    assert review["period"] == "Past 7 Days"
    assert review["overall_accuracy_pct"] is None
    assert review["breakdown_by_system"] == {}
    assert review["upcoming_week_forecast"] == []
    assert review["calibration_status"] == "UNMEASURED"


def test_predictive_voice_queries():
    skill = FuturisManagerSkill(forecast_client=_ForecastFixture())
    workflow = PredictiveBriefingWorkflow(futuris_skill=skill)

    # 1. "What's the forecast for tomorrow?"
    res_tomorrow = workflow.execute_voice_query("What's the forecast for tomorrow?")
    assert "Nexus traffic:" in res_tomorrow
    assert "[32.0 - 52.0]" in res_tomorrow

    # 2. "What risks are coming?"
    res_risks = workflow.execute_voice_query("What risks are coming?")
    assert "Probability-Weighted Risks:" in res_risks
    assert "No separate risk probabilities" in res_risks

    # 3. "How reliable are these predictions?"
    res_rel = workflow.execute_voice_query("How reliable are these predictions?")
    assert "No measured Brier score" in res_rel


def test_ecosystem_forecast_dashboard_rendering():
    skill = FuturisManagerSkill(forecast_client=_ForecastFixture())
    dashboard = EcosystemForecastDashboard(futuris_skill=skill)

    view = dashboard.render_full_dashboard()
    assert "FRIDAY Ecosystem Probabilistic Forecast Dashboard" in view
    assert "1. Active Forecasts & Uncertainty Intervals" in view
    assert "2. Probability-Weighted Multi-System Risk Heatmap" in view
    assert "3. Counterfactual Scenario Explorer" in view
    assert "4. Domain Calibration Matrix & Key Drivers" in view
    assert "not measured" in view
    assert "75%" not in view
    assert "94.2%" not in view
