"""TASK-INT-002: IntelX research briefs through FRIDAY chat.

"Friday, research X and give me the highlights" must reach IntelX — the
fleet's Macro Research & Evidence Engine — and return its REAL brief with
citations, never a synthesized guess. This tool dispatches a research query
to IntelX through the shared FleetClient (circuit breaker, real HTTP) and
formats the evidence-based brief for the owner.

Truthfulness rules:
- the brief content comes from IntelX's response only;
- "no conclusive evidence" from IntelX is reported as-is (it is a finding,
  not a failure);
- a dispatch failure is an honest error with the reason — never a fabricated
  summary.
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any
from urllib.parse import urlsplit

from friday.core.types import SafetyLevel, ToolResult
from friday.tools.base import BaseTool
from friday.tools.builtin.fleet_dispatch import record_specialist_dispatch

logger = logging.getLogger(__name__)


def _format_brief(data: dict[str, Any]) -> str:
    """Render IntelX's research result as the owner's highlights."""
    query = data.get("query", "")
    text = str(data.get("text_response") or data.get("response") or "").strip()
    spoken = str(data.get("spoken_summary") or "").strip()
    citations = data.get("citations_count")
    sources = data.get("sources") or []

    lines = [f"Research brief — {query}" if query else "Research brief"]
    if spoken:
        lines.append(f"Bottom line: {spoken}")
    if text:
        lines.append("")
        lines.append(text)
    if citations is not None:
        lines.append("")
        lines.append(f"Evidence: {citations} citation(s) from IntelX.")
    if sources:
        lines.append("Sources:")
        for source in sources[:8]:
            if not isinstance(source, dict):
                continue
            title = str(source.get("title") or source.get("name") or source.get("source") or "Source")[:160]
            url = str(source.get("url") or source.get("source_url") or "").strip()
            try:
                parsed = urlsplit(url)
                safe = parsed.scheme in {"https", "http"} and bool(parsed.hostname) and not parsed.username and not parsed.password
            except ValueError:
                safe = False
            lines.append(f"- {title}: {url}" if safe else f"- {title} (no public source URL returned)")
    if not spoken and not text:
        lines.append(
            "IntelX returned an empty brief for this query. That is its real "
            "answer — I won't invent highlights."
        )
    return "\n".join(lines)


def _has_cited_raw_findings(data: dict[str, Any]) -> bool:
    """TASK-P22-09: True only for IntelX's labelled unsynthesised payload
    whose every finding cites a retrieved public source.

    Mirrors IntelX's own envelope gate (public sources + fully cited
    findings) so the tool renders raw excerpts only when the citations
    check out here too — never on the payload's say-so alone. Anything
    else keeps the honest hard-fail.
    """
    if str(data.get("answer_kind") or "") != "unsynthesised_raw_findings":
        return False
    sources = data.get("sources")
    findings = data.get("findings")
    if not isinstance(sources, list) or not sources:
        return False
    if not isinstance(findings, list) or not findings:
        return False
    source_urls: set[str] = set()
    for source in sources:
        if not isinstance(source, dict):
            return False
        url = str(source.get("url") or source.get("source_url") or "")
        try:
            parsed = urlsplit(url)
        except ValueError:
            return False
        if parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username or parsed.password:
            return False
        source_urls.add(url)
    for finding in findings:
        if not isinstance(finding, dict):
            return False
        if not str(finding.get("statement") or "").strip():
            return False
        citations = finding.get("citations")
        if not isinstance(citations, list) or not citations:
            return False
        for citation in citations:
            if not isinstance(citation, dict) or citation.get("source_url") not in source_urls:
                return False
    return bool(str(data.get("text_response") or "").strip() or str(data.get("spoken_summary") or "").strip())


class IntelXResearchTool(BaseTool):
    """Dispatch a research query to IntelX and return its evidence-based brief."""

    name = "intelx_research"
    description = (
        "Send a research request to IntelX, the fleet's Macro Research & "
        "Evidence Engine, and get back an evidence-based brief with citations. "
        "Use this when the owner asks to research a topic, get the highlights "
        "on something, or wants sourced findings — e.g. 'research the crypto "
        "market and give me the highlights'."
    )
    safety_level = SafetyLevel.SAFE
    timeout = 125.0
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The research question or topic to investigate.",
            },
            "scope": {
                "type": "string",
                "description": "Optional scope hint for the research (e.g. 'quick check', 'deep dive').",
            },
        },
        "required": ["query"],
    }

    def __init__(self, fleet_client: Any | None = None) -> None:
        super().__init__()
        self._fleet_client = fleet_client

    def _client(self) -> Any:
        if self._fleet_client is not None:
            return self._fleet_client
        # TASK-REL-007D: shared client (warm caches/pool), not a fresh one per call.
        from friday.ecosystem.fleet_client import get_shared_fleet_client

        return get_shared_fleet_client()

    def _dispatch(self, query: str, scope: str) -> Any:
        from friday.core.task_envelope import TaskEnvelope

        envelope = TaskEnvelope(
            capability="intelx.research",
            objective=f"Research: {query}",
            action="research_live",
            target_agent="intelx",
            payload={"topic": query, **({"scope": scope} if scope else {})},
        )
        return asyncio.run(self._client().dispatch_task(envelope))

    def execute(self, query: str = "", scope: str = "", **kwargs: Any) -> ToolResult:
        query = (query or "").strip()
        if not query:
            return ToolResult(
                name=self.name,
                content="I need a research question to send to IntelX.",
                is_error=True,
                safety_level=self.safety_level,
            )
        try:
            result = self._dispatch(query, scope.strip())
        except Exception as exc:
            record_specialist_dispatch("", "intelx", query, "failed", error=f"{type(exc).__name__}: {exc}")
            return ToolResult(
                name=self.name,
                content=(
                    f"I could not reach IntelX for that research "
                    f"({type(exc).__name__}: {exc}). I won't guess — try again shortly."
                ),
                is_error=True,
                safety_level=self.safety_level,
                metadata={"error": f"{type(exc).__name__}: {exc}"},
            )

        status_value = getattr(result, "status", "")
        status = str(getattr(status_value, "value", status_value)).lower()
        data = getattr(result, "result", None) or {}
        if not isinstance(data, dict):
            data = {"text_response": str(data)}
        # FleetClient preserves the remote task envelope. Old test doubles and
        # integrations may still supply an already-flat result.
        if isinstance(data.get("result"), dict) and "status" in data:
            data = data["result"]
        # TASK-P22-09: a DEGRADED envelope carrying fully cited raw
        # findings (synthesis failed, evidence retrieved) renders the
        # labelled unsynthesised brief instead of discarding the payload.
        # The citation gate is re-checked here; anything else hard-fails
        # exactly as before.
        cited_raw = status not in {"success", "completed"} and _has_cited_raw_findings(data)
        synthesis_error = data.get("synthesis_error") if isinstance(data.get("synthesis_error"), dict) else {}
        record_specialist_dispatch(
            getattr(result, "task_id", "") or "",
            "intelx",
            query,
            status,
            error="" if status in {"success", "completed"} else str(
                synthesis_error.get("reason") or getattr(result, "error", None) or f"status {status or 'unknown'}"),
        )
        if status not in {"success", "completed"} and not cited_raw:
            error = getattr(result, "error", None) or f"status {status or 'unknown'}"
            return ToolResult(
                name=self.name,
                content=(
                    f"IntelX could not complete that research: {error}. "
                    "That is the real outcome — no highlights were fabricated."
                ),
                is_error=True,
                safety_level=self.safety_level,
                metadata={"status": status, "error": error},
            )

        brief = _format_brief(data)
        if cited_raw:
            brief = (
                "Note: IntelX retrieved cited sources but its synthesis step "
                "failed, so these are labelled unsynthesised raw findings — "
                "verbatim source excerpts, not a synthesised brief.\n\n" + brief
            )
        return ToolResult(
            name=self.name,
            content=brief,
            is_error=False,
            safety_level=self.safety_level,
            metadata={
                "intelx": {
                    "task_id": getattr(result, "task_id", ""),
                    "execution_time_ms": getattr(result, "execution_time_ms", 0),
                    "citations_count": data.get("citations_count"),
                    "query": data.get("query", query),
                },
                "spoken_summary": str(data.get("spoken_summary") or ""),
                "sources": data.get("sources") or [],
                # TASK-P22-09: degraded cited-raw renders stay labelled in
                # metadata too, so no consumer can mistake excerpts for a
                # synthesised brief.
                "degraded": cited_raw,
                "answer_kind": str(data.get("answer_kind") or ""),
                "synthesis_error": synthesis_error.get("reason", "") if cited_raw else "",
                # Keep the structured evidence for internal consumers such as
                # IntelXManagerSkill. `raw` below is intentionally capped for
                # logs/diagnostics and must not be used as the data contract.
                "research_payload": {
                    key: data[key]
                    for key in (
                        "run_id", "task_id", "query", "status", "findings",
                        "contradictions", "sources", "spoken_summary",
                        "text_response", "answer_kind",
                    )
                    if key in data
                },
                "raw": json.dumps(data, default=str)[:4000],
            },
        )
