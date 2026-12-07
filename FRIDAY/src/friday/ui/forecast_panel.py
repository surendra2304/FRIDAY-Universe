"""Ecosystem Forecast Dashboard Panel for FRIDAY.

Renders rich GitHub-Flavored Markdown visual panel:
- Active forecasts with live probability bounds
- Forecast history with actual overlay (predicted vs actual)
- Scenario explorer (saved what-if counterfactual analyses)
- Risk heatmap (probability-weighted risks across Trading, Forge, Nexus, Sentinel)
- Calibration matrix (Brier scores & empirical coverage per target domain)
- Key driver analysis (causal breakdown by percentage contribution)
"""


from friday.skills.futuris_manager import FuturisManagerSkill


class EcosystemForecastDashboard:
    """Renders comprehensive terminal and web UI dashboard markdown views."""

    def __init__(self, futuris_skill: FuturisManagerSkill | None = None) -> None:
        self.futuris = futuris_skill or FuturisManagerSkill()

    def render_full_dashboard(self) -> str:
        """Synthesizes the complete Ecosystem Forecast Dashboard."""
        recent = self.futuris.list_recent_forecasts(limit=5)
        cal = self.futuris.get_calibration_report()

        lines = [
            "# 🔮 FRIDAY Ecosystem Probabilistic Forecast Dashboard",
            "",
            f"**Engine Posture:** `{cal.get('status', 'UNMEASURED')}` | **Brier Score:** `{cal.get('brier_score') if cal.get('brier_score') is not None else 'not measured'}` | **Empirical coverage:** `{cal.get('empirical_coverage_90ci') if cal.get('empirical_coverage_90ci') is not None else 'not measured'}`",
            "",
            "---",
            "",
            "## 📊 1. Active Forecasts & Uncertainty Intervals",
            "| Subsystem Target | Horizon | Point Estimate | Reported Interval | Status |",
            "| :--- | :---: | :---: | :---: | :---: |",
        ]
        for f in recent:
            interval = f.get("interval") or []
            interval_text = f"[{interval[0]} - {interval[1]} {f['units']}]" if len(interval) == 2 else "not reported"
            lines.append(
                f"| **{f['target_metric']}** | `{f['horizon']}` | `{f['point_estimate']}` | `{interval_text}` | `{f['status']}` |"
            )
        if not recent:
            lines.append("| No forecasts received by this FRIDAY process | — | — | — | unavailable |")

        lines.extend([
            "",
            "---",
            "",
            "## 🔥 2. Probability-Weighted Multi-System Risk Heatmap",
            "| System Tier | Identified Risk Vector | Breach Probability | 90% Bounds | Risk Level |",
            "| :--- | :--- | :---: | :---: | :---: |",
            "No risk probabilities are currently available from returned forecast records.",
            "",
            "---",
            "",
            "## 🧪 3. Counterfactual Scenario Explorer",
            "No scenario result is available from a live Futuris scenario request.",
            "",
            "---",
            "",
            "## 🎯 4. Domain Calibration Matrix & Key Drivers",
            "| Target Domain | Brier Score | Empirical 90% Coverage | Primary Causal Driver | Impact |",
            "| :--- | :---: | :---: | :--- | :---: |",
            f"Calibration metrics returned by Futuris: `{cal}`",
        ])

        return "\n".join(lines)
