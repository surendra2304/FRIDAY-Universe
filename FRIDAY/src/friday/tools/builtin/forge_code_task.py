"""TASK-FOR-002: real code tasks through FRIDAY chat, executed by Forge.

"Friday, write me a script that does X" must reach Forge — the fleet's
software engineering agent — and return the REAL result of its sandboxed
build (plan, files, verification manifest), never a fabricated "done".
Forge's sandbox was security-reviewed under TASK-FOR-001 (approved; see
docs/security/FORGE_SANDBOX_REVIEW_2026-11-10.md).

Truthfulness rules:
- the reply carries Forge's actual result (plan summary, verification
  stages, artifacts) — nothing invented;
- a FAILED/PARTIAL_FAILURE delegation is reported as such;
- a dispatch failure is an honest error, never a fake success;
- the sandboxed execution is Forge's own (allow_network stays off by
  default; git push requires separate authorization inside Forge).
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from friday.core.types import SafetyLevel, ToolResult
from friday.tools.base import BaseTool
from friday.tools.builtin.fleet_dispatch import record_specialist_dispatch

logger = logging.getLogger(__name__)
_SOURCE_TOOL_CONTRACT = "forge.source-lookup/v1"


def _consume_source_tool_artifact(
    data: dict[str, Any], *, consumed_at: str | None = None
) -> dict[str, Any] | None:
    """Validate Forge source evidence and create the FRIDAY consumer receipt."""
    import hashlib
    from datetime import datetime, timezone
    from urllib.parse import urlparse

    if data.get("tool_contract") != _SOURCE_TOOL_CONTRACT:
        return None
    revision = str(data.get("artifact_revision") or "")
    base = {"artifact_revision": revision or None, "source": None}
    manifest = data.get("artifact_manifest")
    if not isinstance(manifest, list) or not manifest:
        return dict(base, status="rejected", error="artifact manifest is missing")
    for entry in manifest:
        if (
            not isinstance(entry, dict)
            or not str(entry.get("path") or "")
            or len(str(entry.get("sha256") or "")) != 64
            or type(entry.get("size")) is not int
        ):
            return dict(base, status="rejected", error="artifact manifest is malformed")
    encoded = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    expected = hashlib.sha256(encoded).hexdigest()
    if revision != expected:
        return dict(base, status="rejected", error="artifact revision does not match manifest")

    source = data.get("source_receipt")
    if source is None:
        return dict(base, status="input_missing", error="source receipt is required")
    if not isinstance(source, dict):
        return dict(base, status="rejected", error="source receipt must be an object")
    if source.get("permission") != "permitted":
        return dict(base, status="rejected", error="source receipt is not permitted")
    url = str(source.get("url") or "").strip()
    parsed_url = urlparse(url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        return dict(base, status="rejected", error="source receipt URL is invalid")
    observed_at = str(source.get("observed_at") or "").strip()
    try:
        observed = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
    except ValueError:
        return dict(base, status="rejected", error="source receipt timestamp is invalid")
    if observed.tzinfo is None:
        return dict(base, status="rejected", error="source receipt timestamp has no timezone")

    verification = data.get("verification_manifest") or {}
    stages = verification.get("stages") if isinstance(verification, dict) else None
    stage_values = list(stages.values()) if isinstance(stages, dict) else stages
    if not isinstance(stage_values, list) or not stage_values or not all(
        isinstance(stage, dict)
        and stage.get("passed") is True
        and type(stage.get("exit_code")) is int
        and stage["exit_code"] == 0
        for stage in stage_values
    ):
        return dict(base, status="rejected", error="tool test evidence is not passing")

    consumed_at = consumed_at or datetime.now(timezone.utc).isoformat()
    receipt_id = hashlib.sha256(
        f"{revision}|{url}|{observed_at}|{consumed_at}".encode()
    ).hexdigest()[:24]
    return {
        "status": "consumed",
        "artifact_revision": revision,
        "source": {"url": url, "observed_at": observed_at},
        "test_result": stage_values[0],
        "consumer_receipt": {
            "receipt_id": f"friday-{receipt_id}",
            "consumed_at": consumed_at,
        },
    }


def _format_build(
    data: dict[str, Any],
    summary: str,
    consumer_source_receipt: dict[str, Any] | None = None,
) -> str:
    """Render Forge's build result for the owner."""
    if consumer_source_receipt is None:
        consumer_source_receipt = _consume_source_tool_artifact(data)
    if consumer_source_receipt is not None and consumer_source_receipt.get("status") != "consumed":
        return (
            "FRIDAY did not accept Forge's source handoff: "
            f"{consumer_source_receipt.get('error', 'invalid evidence')}."
        )
    lines: list[str] = []
    if summary:
        lines.append(summary)
    plan = data.get("plan") or {}
    if isinstance(plan, dict):
        steps = plan.get("steps") or plan.get("subtasks") or []
        if steps:
            lines.append("")
            lines.append("Plan:")
            for i, s in enumerate(steps[:6], 1):
                text = s.get("description", s.get("title", s)) if isinstance(s, dict) else str(s)
                lines.append(f"  {i}. {str(text)[:120]}")
    manifest = data.get("verification_manifest") or data.get("manifest") or {}
    stages = manifest.get("stages") if isinstance(manifest, dict) else None
    if isinstance(stages, dict):
        stages = [dict(value, check_name=value.get("check_name", name))
                  if isinstance(value, dict) else value for name, value in stages.items()]
    if isinstance(stages, list) and stages:
        passed = sum(1 for st in stages if isinstance(st, dict) and (st.get("passed") is True or str(st.get("status", "")).lower() in {"passed", "pass", "success"}))
        lines.append("")
        lines.append(f"Verification: {passed}/{len(stages)} stages passed.")
        for stage in stages:
            if not isinstance(stage, dict):
                continue
            name = str(stage.get("check_name", ""))
            if str(stage.get("category", stage.get("stage", ""))).lower() != "test" and "test" not in name.lower():
                continue
            exit_code = stage.get("exit_code")
            rendered_exit = str(exit_code) if type(exit_code) is int else "not recorded"
            lines.append(f"Test exit code: {rendered_exit} ({name or 'test stage'})")
            command = stage.get("command")
            if isinstance(command, str) and command.strip():
                lines.append(f"Test command: {command}")
    artifacts = data.get("artifacts") or []
    if artifacts:
        names = [str(a.get("name", a.get("path", a))) if isinstance(a, dict) else str(a) for a in artifacts[:6]]
        lines.append(f"Artifacts: {', '.join(names)}")
    if consumer_source_receipt is not None:
        source = consumer_source_receipt["source"]
        receipt = consumer_source_receipt["consumer_receipt"]
        lines.extend(
            [
                "",
                f"Source URL: {source['url']}",
                f"Source observed at: {source['observed_at']}",
                f"Artifact revision: {consumer_source_receipt['artifact_revision']}",
                f"FRIDAY consumer receipt: {receipt['receipt_id']}",
            ]
        )
    source_block = _source_block(data)
    if source_block:
        lines.append("")
        lines.append(source_block)
    if not lines:
        lines.append("Forge returned no build details; execution and verification cannot be established from this response.")
    lines.append("")
    lines.append("Executed inside Forge's sandboxed workspace (security-reviewed, TASK-FOR-001).")
    return "\n".join(lines)


def _source_block(data: dict[str, Any]) -> str:
    """Render the primary generated source file (TASK-REL-023).

    Forge's delegate result carries ``primary_source`` (the real file
    content, bounded server-side) since REL-023 — before that the reply
    could only name files, so "show me the code" was unanswerable.
    Returns "" when Forge sent no source (older build / no file made).
    """
    source = data.get("primary_source")
    if not isinstance(source, dict):
        return ""
    content = str(source.get("content") or "")
    if not content.strip():
        return ""
    name = str(source.get("name") or "source")
    lang = name.rsplit(".", 1)[-1] if "." in name else ""
    note = " (truncated)" if source.get("truncated") else ""
    return f"Code — {name}{note}:\n```{lang}\n{content}\n```"


class ForgeCodeTool(BaseTool):
    """Delegate a real code task to Forge and return its sandboxed build result."""

    name = "forge_code_task"
    description = (
        "Send a software engineering task to Forge, the fleet's code agent: "
        "write a script/program/function, build a tool, fix a bug, refactor, "
        "or review code. Forge plans and executes the task inside its "
        "security-reviewed sandboxed workspace and returns the real result "
        "(plan, artifacts, verification). Use for requests like 'write me a "
        "script that renames files', 'build a small web page', 'fix this "
        "bug', 'refactor this function'."
    )
    safety_level = SafetyLevel.SAFE
    timeout = 240.0
    parameters = {
        "type": "object",
        "properties": {
            "goal": {
                "type": "string",
                "description": "The code task, described naturally (e.g. 'write a Python script that converts CSV to JSON').",
            },
            "requirements": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional explicit requirements.",
                "default": [],
            },
        },
        "required": ["goal"],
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

    def _dispatch(self, goal: str, requirements: list[str]) -> Any:
        from friday.core.task_envelope import TaskEnvelope

        envelope = TaskEnvelope(
            capability="forge.build",
            objective=goal,
            action="build",
            target_agent="forge",
            payload={"goal": goal, "requirements": requirements, "execute_now": True},
        )
        return asyncio.run(self._client().dispatch_task(envelope))

    def execute(self, goal: str = "", requirements: list[str] | None = None, **kwargs: Any) -> ToolResult:
        goal = (goal or "").strip()
        requirements = [str(r) for r in (requirements or []) if str(r).strip()]
        if not goal:
            return ToolResult(
                name=self.name,
                content="I need the code task described to send it to Forge.",
                is_error=True,
                safety_level=self.safety_level,
            )
        try:
            result = self._dispatch(goal, requirements)
        except Exception as exc:
            record_specialist_dispatch("", "forge", goal, "failed", error=f"{type(exc).__name__}: {exc}")
            return ToolResult(
                name=self.name,
                content=(
                    f"I could not reach Forge for that code task "
                    f"({type(exc).__name__}: {exc}). The outcome is unconfirmed — check Forge task history before retrying."
                ),
                is_error=True,
                safety_level=self.safety_level,
                metadata={"error": f"{type(exc).__name__}: {exc}"},
            )

        status_value = getattr(result, "status", "")
        status = str(getattr(status_value, "value", status_value)).upper()
        if status not in {"SUCCESS", "COMPLETED"}:
            error = getattr(result, "error", None) or f"status {status or 'unknown'}"
            record_specialist_dispatch(getattr(result, "task_id", "") or "", "forge", goal, status.lower(), error=str(error))
            summary = getattr(result, "summary", "") or ""
            # TASK-REL-023: a failed build still produced real artifacts —
            # show them. Round 3's palindrome task failed its verification
            # gate, but its working main.py existed and the user, who had
            # asked to see the code, was shown nothing at all.
            inner = getattr(result, "result", None) or {}
            if isinstance(inner, dict) and isinstance(inner.get("result"), dict):
                inner = inner["result"]
            if not isinstance(inner, dict):
                inner = {}
            artifact_note = ""
            failed_artifacts = inner.get("artifacts") or []
            if failed_artifacts:
                names = [str(a.get("name", a.get("path", a))) if isinstance(a, dict) else str(a) for a in failed_artifacts[:6]]
                artifact_note = f" Artifacts produced: {', '.join(names)}."
            source_block = _source_block(inner)
            if source_block:
                artifact_note += f"\n\nThe code Forge produced before the failure:\n{source_block}"
            return ToolResult(
                name=self.name,
                content=(
                    f"Forge could not complete that code task: {error}."
                    + (f" {summary}" if summary else "")
                    + artifact_note
                    + " That is the real outcome — nothing was fabricated."
                ),
                is_error=True,
                safety_level=self.safety_level,
                metadata={"status": status, "error": error,
                          "forge": {"task_id": getattr(result, "task_id", ""), "status": status},
                          "verification_manifest": (getattr(result, "result", None) or {}).get("verification_manifest")
                          if isinstance(getattr(result, "result", None), dict) else None},
            )

        data = getattr(result, "result", None) or {}
        if not isinstance(data, dict):
            data = {"summary": str(data)}
        if isinstance(data.get("result"), dict) and "status" in data:
            outer = data
            data = dict(outer["result"])
            if isinstance(outer.get("verification_manifest"), dict):
                data.setdefault("verification_manifest", outer["verification_manifest"])
        manifest = data.get("verification_manifest") or data.get("manifest") or {}
        if isinstance(manifest, dict) and (manifest.get("all_passed") is False or manifest.get("failed_stages", 0)):
            record_specialist_dispatch(getattr(result, "task_id", "") or "", "forge", goal, "failed", error="verification stages failed")
            return ToolResult(name=self.name, content="Forge returned failing verification evidence. The build is not verified.",
                              is_error=True, safety_level=self.safety_level, metadata={"verification_manifest": manifest})
        stages = manifest.get("stages") if isinstance(manifest, dict) else None
        stages = list(stages.values()) if isinstance(stages, dict) else stages
        verified_stages = isinstance(stages, list) and bool(stages) and all(
            isinstance(stage, dict) and (
                stage.get("passed") is True if "passed" in stage else
                str(stage.get("status", "")).lower() in {"passed", "pass", "success"})
            and ("exit_code" not in stage or type(stage["exit_code"]) is int and stage["exit_code"] == 0)
            for stage in stages)
        if not verified_stages:
            record_specialist_dispatch(getattr(result, "task_id", "") or "", "forge", goal, "failed", error="verification stages unverified")
            return ToolResult(name=self.name,
                              content="Forge did not provide nonempty passing verification stages. Execution and test completion are unverified.",
                              is_error=True, safety_level=self.safety_level,
                              metadata={"verification_manifest": manifest, "completion_verified": False})
        summary = str(getattr(result, "summary", "") or data.get("summary", ""))
        task_id = getattr(result, "task_id", "") or ""
        consumer_source_receipt = _consume_source_tool_artifact(data)
        consumer_error = bool(
            consumer_source_receipt
            and consumer_source_receipt.get("status") != "consumed"
        )
        if consumer_error:
            record_specialist_dispatch(
                task_id, "forge", goal, "failed",
                error=f"source handoff: {consumer_source_receipt.get('error', 'invalid evidence')}",
            )
        else:
            record_specialist_dispatch(task_id, "forge", goal, "success")
        content = _format_build(data, summary, consumer_source_receipt)
        return ToolResult(
            name=self.name,
            content=content,
            is_error=consumer_error,
            safety_level=self.safety_level,
            metadata={
                "forge": {
                    "task_id": getattr(result, "task_id", ""),
                    "execution_time_ms": getattr(result, "execution_time_ms", 0),
                    "status": status,
                },
                "verification_manifest": manifest,
                "artifacts": data.get("artifacts") or [],
                "raw": json.dumps(data, default=str)[:4000],
                "consumer_source_receipt": consumer_source_receipt,
                **({"completion_verified": False} if consumer_error else {}),
            },
        )
