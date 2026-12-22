"""TASK-IG-FRG-05: project-context digest + checkpoint/rollback.

Corpus source: DX8TWC9yGUh (Unity AI: whole-project context +
checkpoint/rollback of generated changes).
Pinned properties: a checkpoint captures the tree exactly; the diff
names added/modified/deleted precisely; rollback restores the tree
byte-for-byte and *verifies* by hash; a store inside the project is
refused; the digest is deterministic and states its own truncation.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from app.execution.checkpoints import (
    CheckpointError,
    create_checkpoint,
    diff_since_checkpoint,
    list_checkpoints,
    project_context_digest,
    rollback,
)
from app.verification.source_integrity import project_snapshot


def _write(root: Path, rel: str, content: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


@pytest.fixture()
def project(tmp_path):
    proj = tmp_path / "proj"
    proj.mkdir()
    _write(proj, "main.py", "print('v1')\n")
    _write(proj, "lib/util.py", "X = 1\n")
    return proj, tmp_path / "store"


def test_create_and_list_checkpoint(project):
    proj, store = project
    cp = create_checkpoint(proj, store, label="before-wave")
    assert cp.file_count == 2
    listed = list_checkpoints(store)
    assert [c.id for c in listed] == [cp.id]
    assert listed[0].label == "before-wave"


def test_diff_names_added_modified_deleted(project):
    proj, store = project
    cp = create_checkpoint(proj, store)
    _write(proj, "main.py", "print('v2')\n")  # modified
    _write(proj, "new_file.py", "Y = 2\n")  # added
    (proj / "lib" / "util.py").unlink()  # deleted
    diff = diff_since_checkpoint(proj, store, cp.id)
    assert diff.added == ["new_file.py"]
    assert diff.modified == ["main.py"]
    assert diff.deleted == ["lib/util.py"]
    assert not diff.is_clean


def test_rollback_restores_exactly_and_verifies(project):
    proj, store = project
    cp = create_checkpoint(proj, store)
    before = project_snapshot(proj)
    _write(proj, "main.py", "print('broken')\n")
    _write(proj, "junk.py", "junk\n")
    (proj / "lib" / "util.py").unlink()
    undone = rollback(proj, store, cp.id)
    assert undone.added == ["junk.py"]
    assert project_snapshot(proj) == before
    assert (proj / "main.py").read_text() == "print('v1')\n"
    assert (proj / "lib" / "util.py").read_text() == "X = 1\n"
    assert not (proj / "junk.py").exists()
    assert diff_since_checkpoint(proj, store, cp.id).is_clean


def test_clean_tree_diff_and_rollback_noop(project):
    proj, store = project
    cp = create_checkpoint(proj, store)
    assert diff_since_checkpoint(proj, store, cp.id).is_clean
    undone = rollback(proj, store, cp.id)
    assert undone.is_clean


def test_store_inside_project_refused(project):
    proj, _store = project
    with pytest.raises(ValueError):
        create_checkpoint(proj, proj / ".forge-checkpoints")


def test_unknown_checkpoint_raises(project):
    proj, store = project
    with pytest.raises(CheckpointError):
        diff_since_checkpoint(proj, store, "9999")


def test_symlink_tree_fails_closed(project):
    proj, store = project
    (proj / "link.py").symlink_to(proj / "main.py")
    with pytest.raises(ValueError):
        create_checkpoint(proj, store)


def test_empty_project_fails_closed(tmp_path):
    proj = tmp_path / "empty"
    proj.mkdir()
    with pytest.raises(ValueError):
        create_checkpoint(proj, tmp_path / "store")


def test_digest_lists_entry_points_first_and_is_deterministic(project):
    proj, _store = project
    digest_a = project_context_digest(proj)
    digest_b = project_context_digest(proj)
    assert digest_a == digest_b
    assert "Entry points: main.py" in digest_a
    assert "lib/util.py" in digest_a
    assert "2 file(s)" in digest_a


def test_digest_states_truncation(project):
    proj, _store = project
    digest = project_context_digest(proj, max_files=1)
    assert "not shown" in digest
    assert "showing 1" in digest


@pytest.mark.parametrize("damage", ["missing", "corrupt"])
def test_invalid_backup_is_detected_before_rollback_touches_project(project, damage):
    proj, store = project
    checkpoint = create_checkpoint(proj, store)
    _write(proj, "main.py", "print('new work')\n")
    _write(proj, "notes.txt", "uncommitted notes\n")
    snapshot = project_snapshot(proj)
    stored = store / checkpoint.id / "files" / "main.py"
    if damage == "missing":
        stored.unlink()
    else:
        stored.write_text("corrupt but readable\n", encoding="utf-8")

    with pytest.raises(CheckpointError):
        rollback(proj, store, checkpoint.id)

    assert project_snapshot(proj) == snapshot


def test_checkpoint_cannot_publish_if_project_changes_during_copy(project, monkeypatch):
    from app.execution import checkpoints

    proj, store = project
    copy_file = checkpoints.shutil.copyfile

    def racing_copy(source, destination):
        if source.name == "main.py":
            source.write_text("changed during checkpoint\n", encoding="utf-8")
        return copy_file(source, destination)

    monkeypatch.setattr(checkpoints.shutil, "copyfile", racing_copy)
    with pytest.raises(CheckpointError, match="project changed"):
        create_checkpoint(proj, store)
    assert list_checkpoints(store) == []
    assert (proj / "main.py").read_text() == "changed during checkpoint\n"

    monkeypatch.setattr(checkpoints.shutil, "copyfile", copy_file)
    assert create_checkpoint(proj, store).snapshot == project_snapshot(proj)["files"]


def test_interrupted_manifest_is_not_published_and_next_checkpoint_works(project, monkeypatch):
    proj, store = project
    write_text = Path.write_text

    def interrupt_manifest(path, data, *args, **kwargs):
        if path.name.startswith("manifest."):
            write_text(path, data[:15], *args, **kwargs)
            raise KeyboardInterrupt
        return write_text(path, data, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", interrupt_manifest)
    with pytest.raises(KeyboardInterrupt):
        create_checkpoint(proj, store)
    assert not (store / "0001" / "manifest.json").exists()
    assert list_checkpoints(store) == []

    monkeypatch.setattr(Path, "write_text", write_text)
    committed = create_checkpoint(proj, store)
    assert [cp.id for cp in list_checkpoints(store)] == [committed.id]


def test_legacy_malformed_manifest_does_not_hide_valid_checkpoints(project):
    proj, store = project
    valid = create_checkpoint(proj, store)
    invalid_manifest = store / "0000" / "manifest.json"
    invalid_manifest.parent.mkdir()
    invalid_manifest.write_text("[]", encoding="utf-8")
    assert [cp.id for cp in list_checkpoints(store)] == [valid.id]


def test_rollback_restores_a_file_replaced_by_a_directory(project):
    proj, store = project
    checkpoint = create_checkpoint(proj, store)
    (proj / "main.py").unlink()
    _write(proj, "main.py/nested/generated.txt", "generated")
    assert (proj / "main.py").is_dir()

    diff = rollback(proj, store, checkpoint.id)
    assert diff.added == ["main.py/nested/generated.txt"]
    assert diff.deleted == ["main.py"]
    assert (proj / "main.py").read_text() == "print('v1')\n"
    assert diff_since_checkpoint(proj, store, checkpoint.id).is_clean


def test_blocking_directory_with_excluded_content_is_untouched(project):
    proj, store = project
    checkpoint = create_checkpoint(proj, store)
    (proj / "main.py").unlink()
    _write(proj, "main.py/nested/generated.txt", "generated")
    _write(proj, "main.py/.cache/preserved.txt", "not tracked")
    _write(proj, "unrelated.txt", "keep on failed preflight")
    before = project_snapshot(proj)

    with pytest.raises(CheckpointError, match="untracked directory"):
        rollback(proj, store, checkpoint.id)
    assert project_snapshot(proj) == before
    assert (proj / "main.py/.cache/preserved.txt").read_text() == "not tracked"



def test_rollback_restores_directory_replaced_by_flat_file(project):
    proj, store = project
    checkpoint = create_checkpoint(proj, store)
    (proj / "lib/util.py").unlink()
    (proj / "lib").rmdir()
    _write(proj, "lib", "temporary flat file")

    diff = rollback(proj, store, checkpoint.id)
    assert diff.added == ["lib"]
    assert diff.deleted == ["lib/util.py"]
    assert (proj / "lib/util.py").read_text() == "X = 1\n"


def test_rollback_restores_checkpoint_after_all_tracked_files_are_deleted(project):
    root, store = project
    expected = {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*") if path.is_file()
    }
    checkpoint = create_checkpoint(root, store, label="before deletion")
    for relative in expected:
        (root / relative).unlink()
    _write(root, "node_modules/cache.txt", "not part of the checkpoint")

    delta = diff_since_checkpoint(root, store, checkpoint.id)
    assert delta.deleted == sorted(expected)
    assert not delta.added and not delta.modified
    assert rollback(root, store, checkpoint.id) == delta
    assert diff_since_checkpoint(root, store, checkpoint.id).is_clean
    assert {relative: (root / relative).read_bytes() for relative in expected} == expected
    assert (root / "node_modules/cache.txt").read_text() == "not part of the checkpoint"


@pytest.mark.parametrize("failure", ["raised", "short_write"])
def test_interrupted_restore_copy_leaves_modified_file_intact_and_retries(project, monkeypatch, failure):
    from app.execution import checkpoints

    proj, store = project
    target = proj / "main.py"
    target.chmod(0o751)
    cp = create_checkpoint(proj, store)
    _write(proj, "main.py", "print('newer working copy')\n")
    target.chmod(0o640)

    def interrupt(_source, destination):
        Path(destination).write_bytes(b"partial")
        if failure == "raised":
            raise OSError("simulated write interruption")

    with monkeypatch.context() as edit:
        edit.setattr(checkpoints.shutil, "copyfile", interrupt)
        with pytest.raises((CheckpointError, OSError)):
            rollback(proj, store, cp.id)
    assert target.read_text() == "print('newer working copy')\n"
    assert target.stat().st_mode & 0o777 == 0o640
    assert not list(proj.glob(".forge-restore-*"))

    assert rollback(proj, store, cp.id).modified == ["main.py"]
    assert target.read_text() == "print('v1')\n"
    assert target.stat().st_mode & 0o777 == 0o751


def test_rollback_prunes_only_parents_of_removed_files(project):
    proj, store = project
    empty = proj / "empty-user-folder"
    empty.mkdir()
    excluded = proj / "node_modules" / "empty-cache"
    excluded.mkdir(parents=True)
    cp = create_checkpoint(proj, store)
    _write(proj, "generated/deep/draft.py", "scratch")
    _write(proj, "main.py", "new content")

    undone = rollback(proj, store, cp.id)
    assert undone.added == ["generated/deep/draft.py"]
    assert not (proj / "generated").exists()
    assert empty.is_dir()
    assert excluded.is_dir()

    assert rollback(proj, store, cp.id).is_clean
    assert empty.is_dir()
    assert excluded.is_dir()


def test_rollback_keeps_unrelated_new_work_until_restore_succeeds(project, monkeypatch):
    from app.execution import checkpoints

    root, store = project
    cp = create_checkpoint(root, store)
    _write(root, "main.py", "new working version")
    _write(root, "drafts/notes.txt", "keep until rollback can finish")
    restore = checkpoints._restore_file

    def fail_restore(*_args):
        raise CheckpointError("simulated storage error")

    with monkeypatch.context() as edit:
        edit.setattr(checkpoints, "_restore_file", fail_restore)
        with pytest.raises(CheckpointError, match="simulated storage error"):
            rollback(root, store, cp.id)

    assert checkpoints._restore_file is restore
    assert (root / "drafts/notes.txt").read_text() == "keep until rollback can finish"
    assert (root / "main.py").read_text() == "new working version"
    assert rollback(root, store, cp.id).added == ["drafts/notes.txt"]
    assert not (root / "drafts").exists()
    assert diff_since_checkpoint(root, store, cp.id).is_clean


def test_rollback_restores_executable_bits_after_chmod_only_and_deletion(project):
    proj, store = project
    _write(proj, "launch.sh", "#!/bin/sh\necho ready\n")
    launcher = proj / "launch.sh"
    launcher.chmod(0o751)
    ordinary = proj / "lib/util.py"
    ordinary.chmod(0o644)
    entry = proj / "main.py"
    entry.chmod(0o700)
    checkpoint = create_checkpoint(proj, store)

    launcher.chmod(0o640)
    ordinary.chmod(0o755)
    entry.unlink()
    diff = diff_since_checkpoint(proj, store, checkpoint.id)
    assert diff.modified == ["launch.sh", "lib/util.py"]
    assert diff.deleted == ["main.py"]

    assert rollback(proj, store, checkpoint.id) == diff
    assert launcher.stat().st_mode & 0o111 == 0o111
    assert ordinary.stat().st_mode & 0o111 == 0
    assert entry.stat().st_mode & 0o111 == 0o100
    assert diff_since_checkpoint(proj, store, checkpoint.id).is_clean


def test_legacy_checkpoint_without_executable_metadata_is_still_usable(project):
    import json

    proj, store = project
    checkpoint = create_checkpoint(proj, store)
    manifest_path = store / checkpoint.id / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest.pop("executable_bits", None)
    manifest_path.write_text(json.dumps(manifest))
    _write(proj, "main.py", "modified content")
    assert rollback(proj, store, checkpoint.id).modified == ["main.py"]
    assert (proj / "main.py").read_text() == "print('v1')\n"


@pytest.mark.parametrize("change", ["new_file", "edited_after_copy"])
def test_checkpoint_declines_project_drift_before_publication(project, monkeypatch, change):
    from app.execution import checkpoints

    proj, store = project
    original_copy = checkpoints.shutil.copyfile

    def copy_with_editor_activity(source, target):
        result = original_copy(source, target)
        if source.name == "main.py":
            if change == "new_file":
                _write(proj, "new.py", "X = 2\n")
            else:
                _write(proj, "main.py", "print('edited')\n")
        return result

    with monkeypatch.context() as edit:
        edit.setattr(checkpoints.shutil, "copyfile", copy_with_editor_activity)
        with pytest.raises(CheckpointError, match="project changed"):
            create_checkpoint(proj, store)
    assert list_checkpoints(store) == []
    recovered = create_checkpoint(proj, store)
    assert recovered.snapshot == project_snapshot(proj)["files"]
    assert diff_since_checkpoint(proj, store, recovered.id).is_clean


@pytest.mark.parametrize("stage", ["copy", "publish"])
def test_checkpoint_storage_error_keeps_previous_checkpoint_and_allows_retry(project, monkeypatch, stage):
    import errno
    import shutil

    proj, store = project
    previous = create_checkpoint(proj, store, "before edit")
    _write(proj, "main.py", "print('v2')\n")
    original_replace = Path.replace

    def fail_copy(source, target):
        raise OSError(errno.ENOSPC, "fixture checkpoint store is full")

    def fail_publish(source, target):
        if source.name == "manifest.pending":
            raise OSError(errno.ENOSPC, "fixture checkpoint store is full")
        return original_replace(source, target)

    with monkeypatch.context() as patch:
        if stage == "copy":
            patch.setattr(shutil, "copyfile", fail_copy)
        else:
            patch.setattr(Path, "replace", fail_publish)
        with pytest.raises(CheckpointError, match="could not save checkpoint") as error:
            create_checkpoint(proj, store, "unsaved edit")
    assert isinstance(error.value.__cause__, OSError)
    assert error.value.__cause__.errno == errno.ENOSPC
    assert [item.id for item in list_checkpoints(store)] == [previous.id]
    assert (proj / "main.py").read_text() == "print('v2')\n"
    assert not (store / "0002").exists()
    latest = create_checkpoint(proj, store, "retry")
    assert latest.id != previous.id
    assert diff_since_checkpoint(proj, store, latest.id).is_clean


@pytest.mark.parametrize("malformed", ["noncanonical_path", "excluded_directory", "invalid_digest", "nontext_digest"])
def test_malformed_checkpoint_inventory_rejected_before_restore(project, malformed):
    import json

    proj, store = project
    checkpoint = create_checkpoint(proj, store)
    manifest_path = store / checkpoint.id / "manifest.json"
    original = manifest_path.read_text()
    content = json.loads(original)
    content.pop("executable_bits", None)
    if malformed == "noncanonical_path":
        content["files"]["./main.py"] = content["files"].pop("main.py")
    elif malformed == "excluded_directory":
        content["files"]["node_modules/cache.js"] = content["files"].pop("main.py")
    elif malformed == "invalid_digest":
        content["files"]["main.py"] = "not-a-sha256"
    else:
        content["files"]["main.py"] = 17
    manifest_path.write_text(json.dumps(content))
    _write(proj, "main.py", "local edit")
    assert list_checkpoints(store) == []
    with pytest.raises(CheckpointError, match="inventory is malformed"):
        diff_since_checkpoint(proj, store, checkpoint.id)
    assert (proj / "main.py").read_text() == "local edit"
    manifest_path.write_text(original)
    assert rollback(proj, store, checkpoint.id).modified == ["main.py"]
    assert diff_since_checkpoint(proj, store, checkpoint.id).is_clean


@pytest.mark.parametrize("operation", ["diff", "rollback"])
def test_existing_checkpoint_store_moved_inside_project_is_rejected(project, operation):
    proj, store = project
    cp = create_checkpoint(proj, store)
    _write(proj, "main.py", "local edit")
    _write(proj, "new.py", "uncommitted file")
    moved = proj / "checkpoint_store"
    store.rename(moved)
    before = project_snapshot(proj)["files"]
    func = diff_since_checkpoint if operation == "diff" else rollback
    with pytest.raises(ValueError, match="checkpoint store must live outside"):
        func(proj, moved, cp.id)
    assert project_snapshot(proj)["files"] == before
    assert [item.id for item in list_checkpoints(moved)] == [cp.id]
    moved.rename(store)
    undone = rollback(proj, store, cp.id)
    assert undone.added == ["new.py"]
    assert undone.modified == ["main.py"]
    assert diff_since_checkpoint(proj, store, cp.id).is_clean
    assert [item.id for item in list_checkpoints(store)] == [cp.id]


def test_checkpoint_identity_mismatch_is_not_a_valid_rollback(project):
    proj, store = project
    first = create_checkpoint(proj, store, "first")
    _write(proj, "main.py", "newer checkpoint")
    second = create_checkpoint(proj, store, "second")
    _write(proj, "main.py", "current unsaved edit")
    _write(proj, "new.py", "uncommitted work")
    before = project_snapshot(proj)
    location = store / first.id
    other = store / second.id
    saved = store / "temporary-moved-checkpoint"
    location.rename(saved)
    other.rename(location)
    # The files and manifest agree internally, but this is the other checkpoint.
    assert not any(cp.id == first.id for cp in list_checkpoints(store))
    for operation in (diff_since_checkpoint, rollback):
        with pytest.raises(CheckpointError, match="identity mismatch"):
            operation(proj, store, first.id)
        assert project_snapshot(proj) == before
    location.rename(other)
    saved.rename(location)
    assert rollback(proj, store, first.id).modified == ["main.py"]
    assert diff_since_checkpoint(proj, store, first.id).is_clean


def test_rollback_uses_one_pinned_manifest_snapshot(project, monkeypatch):
    from app.execution import checkpoints

    proj, store = project
    cp = create_checkpoint(proj, store)
    _write(proj, "main.py", "current edit")
    _write(proj, "new.py", "local work")
    loads = []
    original = checkpoints._load_manifest

    def load_once(root, checkpoint_id):
        loads.append(checkpoint_id)
        if len(loads) > 1:
            # Simulate a concurrent disappearance/replacement after the first
            # read. A coherent rollback should use its pinned manifest.
            raise CheckpointError("checkpoint changed between manifest reads")
        return original(root, checkpoint_id)

    with monkeypatch.context() as patch:
        patch.setattr(checkpoints, "_load_manifest", load_once)
        undone = rollback(proj, store, cp.id)
    assert loads == [cp.id]
    assert undone.modified == ["main.py"]
    assert undone.added == ["new.py"]
    assert diff_since_checkpoint(proj, store, cp.id).is_clean


@pytest.mark.parametrize("duplicate", ["root", "inventory", "executable"])
def test_rollback_rejects_duplicate_manifest_keys_without_touching_workspace(project, duplicate):
    import json

    proj, store = project
    cp = create_checkpoint(proj, store)
    manifest_path = store / cp.id / "manifest.json"
    original = manifest_path.read_text()
    raw = json.loads(original)
    if duplicate == "root":
        prefix = original.replace('"version": 1', '"version": 1, "version": 1', 1)
    elif duplicate == "inventory":
        entry = '"main.py": ' + json.dumps(raw["files"]["main.py"])
        assert original.count(entry) == 1
        prefix = original.replace(entry, entry + ", " + entry, 1)
    else:
        entry = '"main.py": ' + str(raw["executable_bits"]["main.py"])
        assert original.count(entry) == 1
        prefix = original.replace(entry, entry + ", " + entry, 1)
    assert json.loads(prefix) == raw  # a last-key-wins parser hides corruption
    manifest_path.write_text(prefix)
    _write(proj, "main.py", "unsaved work")
    _write(proj, "new.py", "keep until verified")
    before = project_snapshot(proj)
    assert list_checkpoints(store) == []
    for operation in (diff_since_checkpoint, rollback):
        with pytest.raises(CheckpointError, match="duplicate manifest key"):
            operation(proj, store, cp.id)
        assert project_snapshot(proj) == before
    manifest_path.write_text(original)
    undone = rollback(proj, store, cp.id)
    assert undone.modified == ["main.py"] and undone.added == ["new.py"]
    assert diff_since_checkpoint(proj, store, cp.id).is_clean
