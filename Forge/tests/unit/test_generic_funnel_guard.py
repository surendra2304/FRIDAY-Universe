"""
TASK-P21-08 (Forge self-upgrade slice 5): the generic funnels now
enforce the REL-028 write boundary.

Slice 4 (TASK-P20-12) routed the repair + refactor writers through
guarded_write. The same hole remained in the four generic funnels,
which wrote arbitrary content with bare write_text:

- app.core.workspace: write_project_file + save_artifact (the generic
  funnel for generated project files and artifacts).
- app.templates.agent_creation: create_agent + rebuild (rendered
  template files, including .py scaffolds).
- app.improvement.idle_loop: _write_files (generated files from the
  idle-improvement loop).
- app.api.marketplace: build_from_template (rendered registry template
  files into a fresh task workspace).

Each funnel now writes through guarded_write; a refusal is never
persisted. The refusal contract differs per funnel, matching its
existing error contract: workspace raises ValueError (like its
traversal refusal), create_agent / rebuild report a failed outcome
without raising, _write_files skips the file, and the marketplace
endpoint answers HTTP 400.

Follows the slice-4 test precedent (test_repair_refactor_guard.py):
the module-level guarded_write name is monkeypatched with a refusing
stub, so the routing — not only the guard itself — is what is tested.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import app.api.marketplace as marketplace_mod
import app.execution.filesystem as filesystem_mod
import app.improvement.idle_loop as idle_loop_mod
import app.templates.agent_creation as agent_creation_mod
from app.core.config import Settings, get_settings
from app.core.workspace import WorkspaceManager
from app.improvement.idle_loop import GoldenBattery
from app.main import app
from app.templates.agent_creation import (
    MANIFEST_PATHS,
    CreatedAgentRegistry,
    create_agent,
    slugify_agent_name,
)

PROMPT = "Track my crypto portfolio and alert me when a coin moves fast"
TOP_LEVEL_RAISE = "raise RuntimeError('boom')\n"
VALID_PY = "def add(a, b):\n    return a + b\n"


def _wm(temp_dir: Path) -> WorkspaceManager:
    settings = Settings()
    settings.workspaces_dir = temp_dir / "workspaces"
    return WorkspaceManager(settings=settings)


def test_write_project_file_routes_through_guard(temp_dir: Path, monkeypatch):
    calls: list[str] = []
    real_guarded_write = filesystem_mod.guarded_write

    def recording(path, content):
        calls.append(Path(path).name)
        return real_guarded_write(path, content)

    # workspace.py imports guarded_write lazily (import cycle), so the
    # origin module attribute is patched, not a workspace module name.
    monkeypatch.setattr(filesystem_mod, "guarded_write", recording)
    wm = _wm(temp_dir)
    wm.write_project_file("test_task_101", "src/calc.py", VALID_PY)
    wm.write_project_file("test_task_101", "notes.txt", "hello\n")
    assert calls == ["calc.py", "notes.txt"]
    assert wm.read_project_file("test_task_101", "src/calc.py") == VALID_PY


def test_write_project_file_guard_refusal_raises_and_writes_nothing(
    temp_dir: Path, monkeypatch
):
    def refusing(path, content):
        raise ValueError("Guard refused 'evil.py': boom (test)")

    monkeypatch.setattr(filesystem_mod, "guarded_write", refusing)
    wm = _wm(temp_dir)
    with pytest.raises(ValueError, match="Guard refused"):
        wm.write_project_file("test_task_102", "evil.py", TOP_LEVEL_RAISE)
    paths = wm.get_workspace_paths("test_task_102")
    assert not (paths.project / "evil.py").exists()


def test_write_project_file_real_guard_refuses_top_level_raise(temp_dir: Path):
    wm = _wm(temp_dir)
    with pytest.raises(ValueError, match="top-level raise"):
        wm.write_project_file("test_task_103", "evil.py", TOP_LEVEL_RAISE)
    paths = wm.get_workspace_paths("test_task_103")
    assert not (paths.project / "evil.py").exists()
    # Valid Python still lands byte-identical.
    wm.write_project_file("test_task_103", "ok.py", VALID_PY)
    assert wm.read_project_file("test_task_103", "ok.py") == VALID_PY


def test_save_artifact_routes_through_guard(temp_dir: Path, monkeypatch):
    calls: list[str] = []
    real_guarded_write = filesystem_mod.guarded_write

    def recording(path, content):
        calls.append(Path(path).name)
        return real_guarded_write(path, content)

    monkeypatch.setattr(filesystem_mod, "guarded_write", recording)
    wm = _wm(temp_dir)
    wm.save_artifact("test_task_104", "report.py", VALID_PY)
    wm.save_artifact("test_task_104", "data.bin", b"\x00\x01\x02")
    assert calls == ["report.py"]
    paths = wm.get_workspace_paths("test_task_104")
    assert (paths.artifacts / "report.py").read_text(encoding="utf-8") == VALID_PY
    assert (paths.artifacts / "data.bin").read_bytes() == b"\x00\x01\x02"


def test_save_artifact_bytes_py_refused_and_non_utf8_fails_closed(
    temp_dir: Path, monkeypatch
):
    def refusing(path, content):
        raise ValueError("Guard refused 'evil.py': boom (test)")

    monkeypatch.setattr(filesystem_mod, "guarded_write", refusing)
    wm = _wm(temp_dir)
    with pytest.raises(ValueError, match="Guard refused"):
        wm.save_artifact("test_task_105", "evil.py", TOP_LEVEL_RAISE.encode("utf-8"))
    paths = wm.get_workspace_paths("test_task_105")
    assert not (paths.artifacts / "evil.py").exists()
    # Non-UTF-8 .py bytes fail closed even with the real guard: they
    # cannot be proven guard-clean, so they never land unguarded.
    monkeypatch.undo()
    with pytest.raises(ValueError):
        wm.save_artifact("test_task_105", "bad.py", b"\xff\xfe\x00bad")


def test_save_artifact_uppercase_py_bytes_guarded(temp_dir: Path, monkeypatch):
    calls: list[tuple[str, str]] = []
    real_guarded_write = filesystem_mod.guarded_write

    def recording(path, content):
        calls.append((Path(path).name, content))
        return real_guarded_write(path, content)

    monkeypatch.setattr(filesystem_mod, "guarded_write", recording)
    wm = _wm(temp_dir)
    wm.save_artifact("test_task_106", "mod.PY", VALID_PY.encode("utf-8"))
    assert calls == [("mod.PY", VALID_PY)]
    paths = wm.get_workspace_paths("test_task_106")
    assert (paths.artifacts / "mod.PY").read_text(encoding="utf-8") == VALID_PY


def test_create_agent_guard_refusal_is_failed_outcome(tmp_path: Path, monkeypatch):
    def refusing(path, content):
        raise ValueError("Guard refused 'agent.py': boom (test)")

    monkeypatch.setattr(agent_creation_mod, "guarded_write", refusing)
    result = create_agent(PROMPT, tmp_path)
    assert result.status == "failed"
    assert [c.name for c in result.checks if not c.passed] == ["write_guard"]
    assert "Guard refused" in result.checks[0].detail
    # The refused file is never written and the registry is untouched.
    project = Path(result.project_dir)
    assert not (project / "agent.py").exists()
    assert not (tmp_path / "created_agents.json").exists()


def test_create_agent_happy_path_still_writes_and_tests(tmp_path: Path):
    result = create_agent(PROMPT, tmp_path)
    assert result.status == "tested", [c.to_dict() for c in result.checks]
    assert all(c.passed for c in result.checks)
    project = Path(result.project_dir)
    on_disk = sorted(
        p.relative_to(project).as_posix()
        for p in project.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    )
    assert on_disk == sorted(MANIFEST_PATHS)
    record = CreatedAgentRegistry(tmp_path / "created_agents.json").get(result.name)
    assert record["status"] == "tested"


def test_rebuild_guard_refusal_skips_file_not_raised(tmp_path: Path, monkeypatch):
    result = create_agent(PROMPT, tmp_path / "first")
    assert result.status == "tested"
    name = result.name
    assert name == slugify_agent_name(PROMPT)
    real_guarded_write = agent_creation_mod.guarded_write

    def py_refusing(path, content):
        if Path(path).suffix.lower() == ".py":
            raise ValueError("Guard refused: boom (test)")
        return real_guarded_write(path, content)

    monkeypatch.setattr(agent_creation_mod, "guarded_write", py_refusing)
    registry = CreatedAgentRegistry(tmp_path / "first" / "created_agents.json")
    comparison = registry.rebuild(name, tmp_path / "second")
    assert comparison == {
        "agent.py": False,
        "tools.py": False,
        "requirements.txt": True,
        "README.md": True,
    }
    second = tmp_path / "second" / name
    assert not (second / "agent.py").exists()
    assert not (second / "tools.py").exists()
    assert (second / "README.md").exists()


def test_idle_write_files_guard_refusal_skips_file(tmp_path: Path, monkeypatch):
    real_guarded_write = idle_loop_mod.guarded_write

    def refusing_raise_only(path, content):
        if "raise RuntimeError" in content:
            raise ValueError("Guard refused: boom (test)")
        return real_guarded_write(path, content)

    monkeypatch.setattr(idle_loop_mod, "guarded_write", refusing_raise_only)
    root = tmp_path / "root"
    root.mkdir()
    written = GoldenBattery._write_files(
        root,
        {
            "bad.py": TOP_LEVEL_RAISE,
            "ok.py": VALID_PY,
            "notes.txt": "hello\n",
        },
    )
    assert written == 2
    assert not (root / "bad.py").exists()
    assert (root / "ok.py").read_text(encoding="utf-8") == VALID_PY
    assert (root / "notes.txt").read_text(encoding="utf-8") == "hello\n"


def test_build_from_template_guard_refusal_is_400(temp_dir: Path, monkeypatch):
    # No DB fixture: this endpoint touches no database — it only renders
    # template files through guarded_write. Redirect the shared Settings
    # singleton's base_dir into the temp dir (the settings half of the
    # isolated_db_manager fixture) so the workspace lands isolated, not in
    # the real checkout. The fixture itself is unusable here: conftest
    # calls DatabaseManager(db_path=...), but the current __init__ takes
    # database_url only — and the manager is Oracle-only, so no temp
    # SQLite database can be built from it (see the evidence doc).
    settings = get_settings()
    monkeypatch.setattr(settings, "base_dir", temp_dir)
    settings.ensure_directories()

    real_guarded_write = marketplace_mod.guarded_write

    def py_refusing(path, content):
        if Path(path).suffix.lower() == ".py":
            raise ValueError("Guard refused: boom (test)")
        return real_guarded_write(path, content)

    monkeypatch.setattr(marketplace_mod, "guarded_write", py_refusing)
    client = TestClient(app)
    res = client.post(
        "/api/tasks/from-template/fastapi-crud",
        json={
            "variables": {
                "project_name": "My Custom Item API",
                "description": "Custom test service",
            }
        },
    )
    assert res.status_code == 400
    assert "write guard" in res.json()["detail"].lower()
