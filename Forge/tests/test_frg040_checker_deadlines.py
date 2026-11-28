"""
TASK-FRG-040: verification battery deadlines (post-Leg-B hardening).

The battery used to await every checker -- and the independent review
stage's provider call -- with no bound. One hung checker therefore hung
the whole battery silently: no report, no manifest, and the
single-worker Forge service stopped answering /health (FRG-036 Leg B
runs 1-3; FRG-039 ckpt 2: ruff subprocess at 0.0% CPU for 14 min,
battery emitted no checker results, task FAILED with no named reason).

These tests prove the slice:

* a hung checker becomes a named failed evidence at its deadline and
  the battery still returns evidence for every checker, in order;
* the executing phase keeps its serial semantics under deadlines;
* the review stage fails closed at its deadline instead of hanging;
* cancelling a terminal command (what a checker deadline does to a
  subprocess wait) kills and reaps the child tree instead of
  orphaning it;
* budgets default sensibly and honour environment overrides.

No test touches the network or a real provider: checkers and the
review function are injected fakes, and the one subprocess test runs a
sleeper script inside a throwaway workspace.
"""

import asyncio
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.core.config import Settings
from app.core.workspace import WorkspaceManager
from app.execution.terminal import TerminalTool
from app.verification.checkers import BaseChecker
from app.verification.engine import (
    VerificationEngine,
    _checker_timeout_seconds,
    _review_timeout_seconds,
)
from app.verification.evidence import CheckCategory, VerificationEvidence


class FastChecker(BaseChecker):
    def __init__(self, name: str = "Fast Check"):
        super().__init__(name=name, category=CheckCategory.BUILD)

    async def run_check(self, task_id, engine):
        return VerificationEvidence(
            check_name=self.name,
            category=self.category,
            exit_code=0,
            passed=True,
            stdout="ok",
        )


class HungChecker(BaseChecker):
    """A checker whose await never returns (wedged subprocess wait)."""

    def __init__(self, name: str = "Hung Check"):
        super().__init__(name=name, category=CheckCategory.LINT)

    async def run_check(self, task_id, engine):
        await asyncio.sleep(30)
        raise AssertionError("hung checker must be cancelled at its deadline")


class TestChecker(BaseChecker):
    """Executing-phase fake: the type name is what _EXECUTING_CHECKERS keys on."""

    __test__ = False

    def __init__(self, events: list[str]):
        super().__init__(name="Executing Check", category=CheckCategory.TEST)
        self._events = events

    async def run_check(self, task_id, engine):
        self._events.append("executing-start")
        await asyncio.sleep(0.05)
        self._events.append("executing-end")
        return VerificationEvidence(
            check_name=self.name,
            category=self.category,
            exit_code=0,
            passed=True,
            stdout="ok",
        )


def _engine(checkers, **kwargs) -> VerificationEngine:
    kwargs.setdefault("engine", SimpleNamespace())
    kwargs.setdefault("wm", SimpleNamespace(save_artifact=lambda *a, **k: None))
    kwargs.setdefault("heavy_task_coordinator", SimpleNamespace())
    return VerificationEngine(custom_checkers=checkers, **kwargs)


# --- budgets ---------------------------------------------------------------


def test_budgets_default_and_honour_env(monkeypatch):
    monkeypatch.delenv("FORGE_CHECKER_TIMEOUT_SECONDS", raising=False)
    monkeypatch.delenv("FORGE_EXECUTING_CHECKER_TIMEOUT_SECONDS", raising=False)
    monkeypatch.delenv("FORGE_REVIEW_TIMEOUT_SECONDS", raising=False)
    assert _checker_timeout_seconds(FastChecker()) == 300.0
    assert _checker_timeout_seconds(TestChecker([])) == 1800.0
    assert _review_timeout_seconds() == 600.0

    monkeypatch.setenv("FORGE_CHECKER_TIMEOUT_SECONDS", "12.5")
    monkeypatch.setenv("FORGE_EXECUTING_CHECKER_TIMEOUT_SECONDS", "45")
    monkeypatch.setenv("FORGE_REVIEW_TIMEOUT_SECONDS", "9")
    assert _checker_timeout_seconds(FastChecker()) == 12.5
    assert _checker_timeout_seconds(TestChecker([])) == 45.0
    assert _review_timeout_seconds() == 9.0

    # Garbage and non-positive values fall back to the defaults, never
    # to an unbounded or zero budget.
    monkeypatch.setenv("FORGE_CHECKER_TIMEOUT_SECONDS", "soon")
    assert _checker_timeout_seconds(FastChecker()) == 300.0
    monkeypatch.setenv("FORGE_CHECKER_TIMEOUT_SECONDS", "0")
    assert _checker_timeout_seconds(FastChecker()) == 300.0


# --- battery deadlines -----------------------------------------------------


def test_hung_checker_becomes_named_failure_and_battery_completes(monkeypatch):
    monkeypatch.setenv("FORGE_CHECKER_TIMEOUT_SECONDS", "0.2")
    engine = _engine([FastChecker("First"), HungChecker(), FastChecker("Third")])

    started = time.perf_counter()
    evidence = asyncio.run(engine._run_checkers("frg040_task"))
    elapsed = time.perf_counter() - started

    # The battery returns promptly with evidence for every checker, in
    # the original checker order -- the pre-fix shape hung forever here.
    assert elapsed < 5.0
    assert [ev.check_name for ev in evidence] == ["First", "Hung Check", "Third"]
    assert evidence[0].passed and evidence[2].passed
    hung = evidence[1]
    assert hung.passed is False
    assert hung.exit_code == 1
    assert "timed out after 0.2 seconds" in hung.stderr
    assert "Hung Check" in hung.stderr


def test_executing_phase_stays_serial_under_deadlines(monkeypatch):
    monkeypatch.setenv("FORGE_CHECKER_TIMEOUT_SECONDS", "5")
    monkeypatch.setenv("FORGE_EXECUTING_CHECKER_TIMEOUT_SECONDS", "5")
    events: list[str] = []
    engine = _engine([FastChecker(), TestChecker(events)])

    evidence = asyncio.run(engine._run_checkers("frg040_task"))

    assert [ev.check_name for ev in evidence] == ["Fast Check", "Executing Check"]
    assert all(ev.passed for ev in evidence)
    assert events == ["executing-start", "executing-end"]


def test_review_stage_fails_closed_at_its_deadline(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("FORGE_REVIEW_TIMEOUT_SECONDS", "0.2")

    async def hung_review(prompt: str) -> str:
        await asyncio.sleep(30)
        raise AssertionError("review must be cancelled at its deadline")

    # A reviewable file is required: with an empty tree the audit
    # collects nothing and never calls the provider, so the deadline
    # would never be exercised.
    (tmp_path / "module.py").write_text(
        "def answer():\n    return 42\n", encoding="utf-8"
    )
    engine = _engine(
        [],
        review_fn=hung_review,
        review_author_model="author-model",
        review_reviewer_model="reviewer-model",
    )

    started = time.perf_counter()
    evidence = asyncio.run(engine._run_review_stage("frg040_task", tmp_path))
    elapsed = time.perf_counter() - started

    assert elapsed < 5.0
    assert evidence is not None
    assert evidence.passed is False
    assert evidence.exit_code == 1
    assert "timed out after 0.2 seconds" in evidence.stderr
    assert "failing closed" in evidence.stderr


# --- terminal cancellation -------------------------------------------------


def test_cancelled_command_kills_and_reaps_child_tree(tmp_path: Path):
    settings = Settings()
    settings.workspaces_dir = tmp_path / "workspaces"
    wm = WorkspaceManager(settings=settings)
    terminal = TerminalTool(wm=wm)
    task_id = "frg040_cancel_task"
    paths = wm.create_workspace(task_id)
    (paths.project / "sleeper.py").write_text(
        "import os, pathlib, time\n"
        "pathlib.Path('child.pid').write_text(str(os.getpid()))\n"
        "time.sleep(30)\n",
        encoding="utf-8",
    )

    async def scenario() -> int:
        task = asyncio.create_task(
            terminal.run_command(
                task_id, f'"{sys.executable}" sleeper.py', role="tester"
            )
        )
        pid_file = paths.project / "child.pid"
        for _ in range(100):
            if pid_file.exists():
                break
            await asyncio.sleep(0.05)
        assert pid_file.exists(), "sleeper never started"
        pid = int(pid_file.read_text(encoding="utf-8"))
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        return pid

    pid = asyncio.run(scenario())

    # The child is dead and reaped -- not orphaned (the FRG-039 wedge
    # shape) and not lingering as a zombie.
    deadline = time.perf_counter() + 5.0
    while True:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            break
        if time.perf_counter() > deadline:
            raise AssertionError(f"cancelled child {pid} is still alive")
        time.sleep(0.05)
    assert terminal._active_processes == set()
