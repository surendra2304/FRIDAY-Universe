"""Research Dashboard Panel for FRIDAY User Interface.

Renders rich visual intelligence panels:
- Active in-flight research runs with live progress bar and phase
- Recent findings feed with numerical confidence badges and citation counts
- Side-by-side Contradiction Explorer displaying disputed claims and evidence
- Domain-filtered views (Security, Market, Technical, Competitive, General)
- Trend view with topics researched over time and confidence distributions
- Invariant: All rendered evidence tagged TrustLevel.UNTRUSTED_EXTERNAL
"""

from friday.skills.intelx_manager import IntelXManagerSkill
from friday.skills.research_suggestions import ResearchSuggestionEngine


class ResearchDashboardPanel:
    """Renders GitHub-flavored markdown and ASCII intelligence dashboard cards."""

    def __init__(
        self,
        intelx_skill: IntelXManagerSkill | None = None,
        suggestion_engine: ResearchSuggestionEngine | None = None,
    ) -> None:
        self.intelx = intelx_skill or IntelXManagerSkill()
        self.suggestions = suggestion_engine or ResearchSuggestionEngine()

    def render_panel(
        self,
        domain_filter: str | None = None,
    ) -> str:
        """Renders comprehensive Research & Intelligence Dashboard markdown."""
        health = self.intelx.get_intelx_health()
        findings = self.intelx.get_research_findings()
        contras = self.intelx.get_contradictions()
        all_runs = list(self.intelx._runs.values())
        terminal = {"COMPLETED", "DEGRADED", "FAILED", "CANCELLED"}
        active_runs = [r for r in all_runs if r.phase not in terminal]
        completed_runs = [r for r in all_runs if r.phase in {"COMPLETED", "DEGRADED"}]
        runs_by_id = {r.run_id: r for r in all_runs}
        pending_sugs = self.suggestions.get_pending_suggestions()

        # Domain filtering
        if domain_filter:
            wanted = domain_filter.lower()
            findings = [
                f for f in findings
                if (runs_by_id.get(str(f.get("run_id") or "")) is not None
                    and runs_by_id[str(f.get("run_id"))].domain_hint.lower() == wanted)
            ]

        findings_by_domain: dict[str, list[dict]] = {}
        for finding in self.intelx.get_research_findings():
            run = runs_by_id.get(str(finding.get("run_id") or ""))
            domain = run.domain_hint.lower() if run else "general"
            findings_by_domain.setdefault(domain, []).append(finding)

        lines = [
            "# 🔬 IntelX Autonomous Deep Research & Intelligence Panel",
            f"**Engine Status:** `{health['status']}` | **Research verified by health probe:** `{str(health.get('research_verified', False)).lower()}` | **Runs tracked here:** `{len(all_runs)}`",
            "**Trust Boundary:** `UNTRUSTED_EXTERNAL`; returned evidence may be incomplete or unverified.\n",
            "---",
            "## 🚀 1. Active Research Progress",
        ]

        if active_runs:
            for r in active_runs:
                prog_bars = int(r.progress_pct / 10)
                bar = "█" * prog_bars + "░" * (10 - prog_bars)
                lines.append(f"- **`{r.run_id}`** | *{r.question}*")
                lines.append(f"  `[{bar}] {r.progress_pct:.0f}%` — **Phase:** `{r.phase}` | **Domain:** `{r.domain_hint.capitalize()}` | **Depth:** `{r.depth}`\n")
        else:
            lines.append("*No in-flight run is tracked in FRIDAY's current process; this does not establish that IntelX is idle.*\n")

        lines.append("---")
        lines.append(f"## 💡 2. Recent IntelX Findings Feed ({len(findings)})")
        if findings:
            for f in findings[:4]:
                # 90.0% confidence and 2 citations used to be printed for a
                # finding that carried neither.
                conf_value = f.get("confidence_pct")
                if not isinstance(conf_value, (int, float)) or isinstance(conf_value, bool):
                    confidence_text = "not reported"
                else:
                    confidence_text = f"{float(conf_value):.0f}%"
                citations_cnt = f.get("citations_count")
                citations_text = str(citations_cnt) if isinstance(citations_cnt, int) else "not reported"
                claim = f.get("claim", "")
                badge = f"`[CONFIDENCE: {confidence_text}]` `[CITATIONS: {citations_text}]`"
                lines.append(f"- {badge}")
                lines.append(f"  *\"{claim}\"*")
                if f.get("evidence_spans"):
                    lines.append(f"  - **Evidence Span:** `{f['evidence_spans'][0]}`\n")
                if f.get("citations"):
                    sources = ", ".join(str(source) for source in f["citations"][:4])
                    lines.append(f"  - **Sources returned:** {sources}\n")
        else:
            lines.append("*No findings are available for this view. This does not establish that no relevant world events exist.*\n")

        lines.append("---")
        lines.append(f"## ⚠️ 3. Side-by-Side Contradiction Explorer ({len(contras)})")
        if contras:
            for c in contras:
                lines.append(f"### 📌 Topic: **{c['topic']}**")
                lines.append("| Perspective | Source Claim | Supporting Evidence |")
                lines.append("| :--- | :--- | :--- |")
                p_a = c['perspective_a']
                p_b = c['perspective_b']
                lines.append(f"| **Side A ({p_a['source']})** | {p_a['claim']} | {p_a['evidence']} |")
                lines.append(f"| **Side B ({p_b['source']})** | {p_b['claim']} | {p_b['evidence']} |\n")
        else:
            lines.append("*No contradiction records were returned; this does not establish source agreement.*\n")

        lines.append("---")
        lines.append("## 📈 4. Research Domain Distribution & Trends")
        lines.append("| Domain | Active runs | Completed or degraded runs | Findings | Mean reported confidence |")
        lines.append("| :--- | ---: | ---: | ---: | ---: |")
        domains = ("security", "market", "technical", "competitive", "general")
        for domain in domains:
            domain_active = sum(r.domain_hint.lower() == domain for r in active_runs)
            domain_completed = sum(r.domain_hint.lower() == domain for r in completed_runs)
            domain_findings = findings_by_domain.get(domain, [])
            scores = [
                f["confidence"] for f in domain_findings
                if isinstance(f.get("confidence"), (int, float)) and not isinstance(f.get("confidence"), bool)
            ]
            mean_score = f"{sum(scores) / len(scores):.1%}" if scores else "not reported"
            lines.append(f"| {domain.capitalize()} | {domain_active} | {domain_completed} | {len(domain_findings)} | {mean_score} |")

        lines.append("---")
        lines.append(f"## 🤖 5. Proactive Contextual Suggestions ({len(pending_sugs)})")
        if pending_sugs:
            for s in pending_sugs:
                lines.append(f"- **[{s['subsystem'].upper()}]**: {s['prompt']}")
                lines.append(f"  *Topic:* `{s['suggested_topic']}` | *Domain:* `{s['domain_hint']}` | *ID:* `{s['suggestion_id']}`\n")
        else:
            lines.append("*No suggestions are available from supplied subsystem telemetry; no agent state is inferred.*\n")

        return "\n".join(lines)
