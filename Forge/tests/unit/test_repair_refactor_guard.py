"""
TASK-P20-12 (Forge self-upgrade slice 4): the repair + refactor writers
now enforce the REL-028 write boundary.

Slice 3 (TASK-P9-11) closed the builders + synthesizer. The same residual
remained in the modules that write model-generated or transformed Python
source back to disk:

- app.selfrepair.engine: the repair loop plants each candidate fix, then
  reverts on verification failure. A candidate the guard refuses is now
  recorded as a failed attempt instead of crashing the loop -- and instead
  of landing a top-level raise / sys.modules stand-in that "fixes" a test
  (the TASK-REL-028 run-5 shape). The revert restores the exact
  pre-attempt bytes when the guard refuses the original.
- app.selfrepair.proposer: the candidate patch is applied through the
  guard; a refusal is a failed outcome with the branch cleaned up, and a
  passing candidate still proves itself with a real test run.
- app.refactoring.engine: refactor_file writes through the guard; a
  refusal is reported through the existing error return. refactor_project
  calls refactor_file, so the project walk is covered.
- app.execution.filesystem: guarded_write now matches ".py"
  case-insensitively, like create_file (a ".PY" file no longer slips past
  the guard on a casing technicality).
"""

import ast
import asyncio
import subprocess
import sys
from pathlib import Path

import pytest

from app.execution.filesystem import guarded_write
from app.refactoring.engine import RefactoringEngine
from app.refactoring.models import RefactoringRuleType
from app.selfrepair.engine import SelfRepairEngine
from app.selfrepair.models import RepairStrategyType
from app.selfrepair.proposer import CandidateFix, GitSelfRepairProposer

# Same production shape as the slice-3 tests: literal backslash-n
# sequences where newlines belong (3 escapes, 0 real newlines).
CORRUPTED = "def greet(name):\\n    msg = 'hi ' + name\\n    return msg\\n"
DECODED = "def greet(name):\n    msg = 'hi ' + name\n    return msg\n"


def test_guarded_write_uppercase_py_extension_guarded(tmp_path: Path):
    # A ".PY" file is Python source too: the guard must apply.
    with pytest.raises(ValueError):
        guarded_write(tmp_path / "broken.PY", "def broken(:\n    pass\n")
    upper = tmp_path / "greet.PY"
    guarded_write(upper, CORRUPTED)
    assert upper.read_text(encoding="utf-8") == DECODED
    mixed = tmp_path / "greet.Py"
    guarded_write(mixed, CORRUPTED)
    assert mixed.read_text(encoding="utf-8") == DECODED


def test_refactor_file_routes_through_guard(tmp_path: Path, monkeypatch):
    calls: list[str] = []
    import app.refactoring.engine as engine_mod

    real_guarded_write = engine_mod.guarded_write

    def recording(path, content):
        calls.append(Path(path).name)
        return real_guarded_write(path, content)

    monkeypatch.setattr(engine_mod, "guarded_write", recording)
    target = tmp_path / "mod.py"
    original = "def f(items=[]):\n    return items\n"
    target.write_text(original, encoding="utf-8")
    success, changes, err = RefactoringEngine().refactor_file(
        target, rules=[RefactoringRuleType.MUTABLE_DEFAULT_FIX]
    )
    assert success is True
    assert err is None
    assert changes
    assert calls == ["mod.py"]
    rewritten = target.read_text(encoding="utf-8")
    assert rewritten != original
    ast.parse(rewritten)


def test_refactor_file_guard_refusal_returns_error(tmp_path: Path, monkeypatch):
    import app.refactoring.engine as engine_mod

    def refusing(path, content):
        raise ValueError("Guard refused 'mod.py': boom (test)")

    monkeypatch.setattr(engine_mod, "guarded_write", refusing)
    target = tmp_path / "mod.py"
    original = "def f(items=[]):\n    return items\n"
    target.write_text(original, encoding="utf-8")
    success, changes, err = RefactoringEngine().refactor_file(
        target, rules=[RefactoringRuleType.MUTABLE_DEFAULT_FIX]
    )
    assert success is False
    assert changes
    assert err is not None and "Guard refused" in err
    # The file on disk is untouched.
    assert target.read_text(encoding="utf-8") == original


def test_refactor_project_routes_through_guard(tmp_path: Path):
    target = tmp_path / "mod.py"
    original = "def f(items=[]):\n    return items\n"
    target.write_text(original, encoding="utf-8")
    report = RefactoringEngine().refactor_project(tmp_path, dry_run=False)
    assert report.success is True
    rewritten = target.read_text(encoding="utf-8")
    assert rewritten != original
    ast.parse(rewritten)


def test_refactor_project_does_not_exclude_workspace_parent_named_build(
    tmp_path: Path,
):
    workspace = tmp_path / "build" / "project"
    workspace.mkdir(parents=True)
    source = workspace / "mod.py"
    source.write_text("def f(items=[]):\n    return items\n", encoding="utf-8")

    report = RefactoringEngine().refactor_project(workspace, dry_run=True)

    assert report.total_files_analyzed == 1
    assert report.changes_applied


def test_selfrepair_candidate_refused_is_recorded_not_raised(tmp_path: Path, monkeypatch):
    import app.selfrepair.engine as engine_mod

    ws = tmp_path / "ws"
    ws.mkdir()
    target = ws / "mod.py"
    original = "import sys\n\n\ndef show():\n    print(json.dumps({\"a\": 1}))\n"
    target.write_text(original, encoding="utf-8")
    error = (
        "Traceback (most recent call last):\n"
        f'  File "{target}", line 5, in <module>\n'
        "    print(json.dumps({\"a\": 1}))\n"
        "NameError: name 'json' is not defined\n"
    )

    def refusing(path, content):
        raise ValueError("Guard refused 'mod.py': boom (test)")

    monkeypatch.setattr(engine_mod, "guarded_write", refusing)
    result = asyncio.run(
        SelfRepairEngine().repair_workspace(ws, initial_error=error, max_attempts=2)
    )
    assert result.success is False
    # Exactly one refusal is recorded: the refusal text carries no
    # diagnosable error, so the next round cannot reproduce the
    # candidate and the loop exits instead of retrying a refusal it
    # would deterministically repeat.
    assert len(result.attempts) == 1
    assert result.rounds_executed == 1
    attempt = result.attempts[0]
    assert attempt.verification_passed is False
    assert attempt.strategy == RepairStrategyType.IMPORT_INJECTION
    assert "Guard refused" in attempt.output_message
    assert result.error_message is not None and "Guard refused" in result.error_message
    # Nothing was planted: the file on disk is untouched.
    assert target.read_text(encoding="utf-8") == original


def test_selfrepair_revert_restores_unparseable_original(tmp_path: Path, monkeypatch):
    ws = tmp_path / "ws"
    ws.mkdir()
    target = ws / "mod.py"
    original = "def broken(:\n    pass\n"
    target.write_text(original, encoding="utf-8")
    engine = SelfRepairEngine()
    monkeypatch.setattr(
        engine,
        "_diagnose_and_generate_fix",
        lambda workspace, error: (
            "mod.py",
            RepairStrategyType.HEURISTIC_PATCH,
            "x = 1\n",
        ),
    )

    async def fake_verify(workspace, target_file, test_command=None):
        return (False, "boom (test)")

    monkeypatch.setattr(engine, "_verify", fake_verify)
    result = asyncio.run(
        engine.repair_workspace(ws, initial_error="boom", max_attempts=1)
    )
    assert result.success is False
    assert len(result.attempts) == 1
    assert result.attempts[0].verification_passed is False
    # The candidate was written, failed verification, and the revert
    # restored the exact pre-attempt bytes even though the guard
    # refuses those bytes.
    assert target.read_text(encoding="utf-8") == original


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout


def _init_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test")
    (repo / "mod.py").write_text("VALUE = 1\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "initial")
    return repo


def test_proposer_guard_refusal_is_failed_outcome(tmp_path: Path, monkeypatch):
    import app.selfrepair.proposer as proposer_mod

    repo = _init_repo(tmp_path)

    def refusing(path, content):
        raise ValueError("Guard refused 'mod.py': boom (test)")

    monkeypatch.setattr(proposer_mod, "guarded_write", refusing)
    candidate = CandidateFix(
        target_file="mod.py",
        original_snippet="VALUE = 1",
        replacement_snippet="VALUE = 2",
        rationale="test",
    )
    outcome = asyncio.run(
        GitSelfRepairProposer().propose(
            repo_path=str(repo),
            base_commit="HEAD",
            branch="forge-test-branch",
            candidate=candidate,
            test_command=f"{sys.executable} -c \"import sys; sys.exit(1)\"",
        )
    )
    assert outcome.fixed is False
    assert "Guard refused" in outcome.reason
    assert (repo / "mod.py").read_text(encoding="utf-8") == "VALUE = 1\n"
    # The scratch branch is dropped and the tree is clean.
    assert _git(repo, "branch", "--list", "forge-test-branch").strip() == ""
    assert _git(repo, "status", "--porcelain").strip() == ""


def test_proposer_happy_path_still_writes_and_proves(tmp_path: Path):
    repo = _init_repo(tmp_path)
    (repo / "check.py").write_text("import mod\nassert mod.VALUE == 2\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "check")
    candidate = CandidateFix(
        target_file="mod.py",
        original_snippet="VALUE = 1",
        replacement_snippet="VALUE = 2",
        rationale="test",
    )
    outcome = asyncio.run(
        GitSelfRepairProposer().propose(
            repo_path=str(repo),
            base_commit="HEAD",
            branch="forge-test-branch",
            candidate=candidate,
            test_command=f"{sys.executable} check.py",
        )
    )
    assert outcome.fixed is True
    assert outcome.before is not None and outcome.before.passed is False
    assert outcome.after is not None and outcome.after.passed is True
    request = outcome.to_request(str(repo))
    assert request.target_file == "mod.py"
    # The proposal is evidence only: the tree is handed back clean.
    assert (repo / "mod.py").read_text(encoding="utf-8") == "VALUE = 1\n"
    assert _git(repo, "branch", "--list", "forge-test-branch").strip() == ""
    assert _git(repo, "status", "--porcelain").strip() == ""
