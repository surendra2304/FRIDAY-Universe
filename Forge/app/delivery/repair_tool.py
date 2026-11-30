"""
Source-backed repair dispatch — the TASK-P16-07 tool (WF-009 slice).

Dispatches one bounded repair of a failing Forge workspace through the
validated source-backed path (``DebuggerRole`` with no injected provider,
which routes to ``app.agents.repair.repair_with_inference``) and then
re-runs the workspace's real test suite before reporting anything.

The rule this module exists to enforce: **a repair may only be reported
as verified if the real suite was re-run after the fix and passed.** A
proposed replacement that the validation gate rejects, a missing task
objective, or an unavailable model all fail closed with the rejection
reasons attached — the tool never substitutes a scaffold, never weakens
a test, and never claims success on the model's word alone.

Like :mod:`app.delivery.board_lookup_tool`, the dispatch logic is plain
Python (lazy imports for the agent/checker layers) so it can be tested
without Gradio installed and delivered through the Gradio layer or any
other caller that can hand it an execution engine.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("delivery.repair_tool")

_STDERR_TAIL = 400


async def dispatch_source_backed_repair(
    *,
    task_id: str,
    goal: str,
    requirements: list[str] | None = None,
    project_files: list[str] | None = None,
    error: str = "",
    engine: Any,
    checker: Any | None = None,
) -> dict[str, Any]:
    """Run one validated source-backed repair and re-verify the workspace.

    ``engine`` is the Forge execution engine whose filesystem owns the
    workspace (``engine.fs``). ``checker`` defaults to the real
    ``TestChecker``; tests may inject a double with the same
    ``run_check(task_id, engine)`` shape.

    Returns a structured result. ``verified`` is True only when at
    least one file was repaired AND the re-run suite passed.
    """
    from app.agents.roles import DebuggerRole

    role = DebuggerRole()
    result = await role.execute_step(
        task_id,
        "repair",
        {
            "goal": goal,
            "requirements": list(requirements or []),
            "project_files": list(project_files or []),
            "error": error,
        },
        engine,
    )

    fixed_files = list(result.get("fixed_files") or [])
    out: dict[str, Any] = {
        "status": result.get("status", "failed"),
        "fixed_files": fixed_files,
        "rejections": list(result.get("rejections") or []),
        "verification_required": bool(result.get("verification_required", True)),
        "agent": result.get("agent", "debugger"),
        "verification": None,
        "verified": False,
    }

    if not fixed_files:
        logger.info(
            "repair dispatch for %s produced no fix (rejections=%s)",
            task_id,
            out["rejections"],
        )
        return out

    if checker is None:
        from app.verification.checkers import TestChecker

        checker = TestChecker()

    evidence = await checker.run_check(task_id, engine)
    out["verification"] = {
        "ran": True,
        "passed": bool(evidence.passed),
        "exit_code": evidence.exit_code,
        "stderr_tail": (evidence.stderr or "")[-_STDERR_TAIL:],
    }
    out["verified"] = bool(evidence.passed)
    return out


def render_repair_report(result: dict[str, Any]) -> str:
    """Render a dispatch result as a short markdown report."""
    fixed = result.get("fixed_files") or []
    rejections = result.get("rejections") or []
    verification = result.get("verification") or {}
    verified = bool(result.get("verified"))

    lines = [
        "## Source-backed repair dispatch",
        "",
        f"- Status: `{result.get('status', 'failed')}`",
        f"- Fixed files: {', '.join(f'`{p}`' for p in fixed) if fixed else 'none'}",
        f"- Rejections: {', '.join(f'`{r}`' for r in rejections) if rejections else 'none'}",
    ]
    if verification.get("ran"):
        lines.append(
            f"- Re-test: exit {verification.get('exit_code')}, "
            f"passed={verification.get('passed')}"
        )
    else:
        lines.append("- Re-test: not run (no fix to verify)")
    lines.append(f"- Verdict: {'VERIFIED' if verified else 'NOT VERIFIED'}")
    return "\n".join(lines) + "\n"
