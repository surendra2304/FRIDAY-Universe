"""
Unit tests for WorkspaceManager (app/core/workspace.py).
"""

from pathlib import Path
import subprocess

import pytest

from app.core.config import Settings
from app.core.workspace import WorkspaceManager


def test_create_workspace_subdirectories(temp_dir: Path):
    settings = Settings()
    settings.workspaces_dir = temp_dir / "workspaces"
    wm = WorkspaceManager(settings=settings)

    task_id = "test_task_001"
    paths = wm.create_workspace(task_id)

    assert paths.root.exists()
    assert (paths.root / "project").is_dir()
    assert (paths.root / "artifacts").is_dir()
    assert (paths.root / "logs").is_dir()
    assert (paths.root / "state").is_dir()
    assert (paths.root / "cache").is_dir()
    assert (paths.root / ".forge_workspace").is_file()


def test_write_and_read_project_file(temp_dir: Path):
    settings = Settings()
    settings.workspaces_dir = temp_dir / "workspaces"
    wm = WorkspaceManager(settings=settings)

    task_id = "test_task_002"
    file_rel_path = "src/calculator.py"
    code = "def add(a, b):\n    return a + b\n"

    written_path = wm.write_project_file(task_id, file_rel_path, code)
    assert written_path.exists()

    content = wm.read_project_file(task_id, file_rel_path)
    assert content == code


def test_path_traversal_protection(temp_dir: Path):
    settings = Settings()
    settings.workspaces_dir = temp_dir / "workspaces"
    wm = WorkspaceManager(settings=settings)

    task_id = "test_task_003"
    with pytest.raises(ValueError, match="Path traversal detected"):
        wm.write_project_file(task_id, "../../outside.txt", "malicious content")


def test_save_artifact_and_append_log(temp_dir: Path):
    settings = Settings()
    settings.workspaces_dir = temp_dir / "workspaces"
    wm = WorkspaceManager(settings=settings)

    task_id = "test_task_004"
    artifact_path = wm.save_artifact(task_id, "build_report.json", '{"status": "ok"}')
    assert artifact_path.exists()
    assert artifact_path.read_text(encoding="utf-8") == '{"status": "ok"}'

    wm.append_log(task_id, "agent.log", "Step 1 started")
    wm.append_log(task_id, "agent.log", "Step 1 finished")

    paths = wm.get_workspace_paths(task_id)
    log_content = (paths.logs / "agent.log").read_text(encoding="utf-8")
    assert "Step 1 started" in log_content
    assert "Step 1 finished" in log_content


def test_cleanup_workspace(temp_dir: Path):
    settings = Settings()
    settings.workspaces_dir = temp_dir / "workspaces"
    wm = WorkspaceManager(settings=settings)

    task_id = "test_task_cleanup"
    paths = wm.create_workspace(task_id)
    assert paths.root.exists()

    cleaned = wm.cleanup_workspace(task_id)
    assert cleaned is True
    assert not paths.root.exists()


def test_create_workspace_rejects_task_id_path_traversal(tmp_path: Path):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)

    with pytest.raises(ValueError, match="Invalid task ID"):
        wm.create_workspace("task/../../outside")

    assert not (tmp_path / "outside").exists()


def test_create_workspace_rejects_symlinked_task_root_outside_workspaces(tmp_path: Path):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)
    workspaces = tmp_path / "workspaces"
    workspaces.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (workspaces / "task_escape").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="escapes trusted workspaces root"):
        wm.create_workspace("escape")

    assert list(outside.iterdir()) == []


def test_get_workspace_paths_rejects_project_symlink_outside_task_root(tmp_path: Path):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)
    paths = wm.create_workspace("project_escape")
    outside = tmp_path / "outside_project"
    outside.mkdir()
    (outside / "keep.txt").write_text("outside data", encoding="utf-8")

    project = paths.root / "project"
    project.rmdir()
    project.symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="Workspace project path escapes task root"):
        wm.get_workspace_paths("project_escape")

    assert (outside / "keep.txt").read_text(encoding="utf-8") == "outside data"


@pytest.mark.parametrize("child", ["project", "artifacts", "logs", "state", "cache"])
def test_create_workspace_rejects_child_symlink_before_writing(tmp_path: Path, child: str):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)
    root = tmp_path / "workspaces" / f"task_{child}_escape"
    root.mkdir(parents=True)
    outside = tmp_path / f"outside_{child}"
    outside.mkdir()
    (root / child).symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match=rf"Workspace {child} path escapes task root"):
        wm.create_workspace(f"{child}_escape")

    assert list(outside.iterdir()) == []


def test_create_workspace_stages_clone_when_project_symlink_is_swapped(
    tmp_path: Path, monkeypatch
):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)
    task_id = "clone_symlink_race"
    root = tmp_path / "workspaces" / f"task_{task_id}"
    outside = tmp_path / "outside_clone"
    outside.mkdir()

    def fake_clone(command, **_kwargs):
        destination = Path(command[-1])
        assert destination != root / "project"
        (root / "project").symlink_to(outside, target_is_directory=True)
        (destination / "cloned.txt").write_text("staged", encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", fake_clone)
    paths = wm.create_workspace(task_id, repo_url="https://github.com/example/repo.git")

    assert not (root / "project").is_symlink()
    assert (paths.project / "cloned.txt").read_text(encoding="utf-8") == "staged"
    assert list(outside.iterdir()) == []


def test_create_workspace_replaces_manifest_symlink_without_following_it(tmp_path: Path):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)
    root = tmp_path / "workspaces" / "task_manifest_escape"
    root.mkdir(parents=True)
    outside = tmp_path / "outside_manifest"
    outside.write_text("preserve", encoding="utf-8")
    (root / ".forge_workspace").symlink_to(outside)

    wm.create_workspace("manifest_escape")

    assert outside.read_text(encoding="utf-8") == "preserve"
    assert not (root / ".forge_workspace").is_symlink()
    assert "task_id: manifest_escape" in (root / ".forge_workspace").read_text(
        encoding="utf-8"
    )


def test_create_workspace_manifest_swap_is_replaced_atomically(tmp_path: Path, monkeypatch):
    settings = Settings()
    settings.base_dir = tmp_path
    settings.workspaces_dir = Path("workspaces")
    wm = WorkspaceManager(settings=settings)
    root = tmp_path / "workspaces" / "task_manifest_swap"
    outside = tmp_path / "outside_manifest_swap"
    outside.write_text("preserve", encoding="utf-8")
    real_replace = __import__("os").replace

    def swap_then_replace(source, destination):
        if Path(destination) == root / ".forge_workspace":
            (root / ".forge_workspace").symlink_to(outside)
        return real_replace(source, destination)

    monkeypatch.setattr("os.replace", swap_then_replace)
    wm.create_workspace("manifest_swap")

    assert outside.read_text(encoding="utf-8") == "preserve"
    assert not (root / ".forge_workspace").is_symlink()
