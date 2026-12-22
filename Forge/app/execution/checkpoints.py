"""TASK-IG-FRG-05: project-context digest + checkpoint/rollback.

Corpus source: DX8TWC9yGUh — Unity's in-editor AI assistant, whose two
transferable properties are (1) it *sees the whole project* when it
generates, and (2) generated changes land behind *checkpoints* the
developer can roll back.

Forge's generation historically worked file-by-file with no way to
undo a wave, and no compact whole-project view to hand a model. This
module adds both, on top of the existing bounded inventory in
``app.verification.source_integrity.project_snapshot`` (which already
fails closed on symlinks, non-regular files, and oversize trees — the
checkpoints inherit those guarantees rather than re-inventing them):

* :func:`create_checkpoint` — snapshot + byte copies of a project into
  a checkpoint store **outside** the project tree (a store inside the
  tree would snapshot itself; that configuration is refused).
* :func:`diff_since_checkpoint` — added / modified / deleted, exactly.
* :func:`rollback` — restore the checkpoint exactly (restore modified
  and deleted files, remove added ones) and then *verify* by
  re-snapshotting: if the restored tree does not hash-match the
  checkpoint, rollback raises instead of claiming success.
* :func:`project_context_digest` — a compact, deterministic
  whole-project view (entry points first, then every file with its
  size and hash prefix) sized to hand to a generation prompt, so the
  model sees the project it is changing instead of one file at a time.

Bounds are the snapshot's bounds (2048 files / 32MB); a project beyond
them cannot be checkpointed and the refusal is explicit.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Dict, List

from app.verification.source_integrity import EXCLUDED, MAX_FILES, project_snapshot

_ENTRY_POINT_NAMES = frozenset(
    {
        "main.py",
        "app.py",
        "index.html",
        "index.js",
        "index.ts",
        "package.json",
        "pyproject.toml",
        "requirements.txt",
    }
)


class CheckpointError(RuntimeError):
    """A checkpoint operation could not be completed or verified."""


@dataclass
class Checkpoint:
    id: str
    label: str
    file_count: int
    snapshot: Dict[str, str]  # relpath -> sha256 (project_snapshot's files map)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "label": self.label,
            "file_count": self.file_count,
            "files": sorted(self.snapshot.keys()),
        }


@dataclass
class CheckpointDiff:
    added: List[str] = field(default_factory=list)
    modified: List[str] = field(default_factory=list)
    deleted: List[str] = field(default_factory=list)

    @property
    def is_clean(self) -> bool:
        return not (self.added or self.modified or self.deleted)

    def to_dict(self) -> dict:
        return {
            "added": self.added,
            "modified": self.modified,
            "deleted": self.deleted,
            "is_clean": self.is_clean,
        }


# ---------------------------------------------------------------------------
# Store layout: <store_root>/<checkpoint-id>/manifest.json + files/<relpath>
# ---------------------------------------------------------------------------


def _store_dir(store_root: Path, checkpoint_id: str) -> Path:
    return Path(store_root) / checkpoint_id


def _check_store_outside_project(project: Path, store_root: Path) -> None:
    project_resolved = Path(project).resolve()
    store_resolved = Path(store_root).resolve()
    if store_resolved == project_resolved or project_resolved in store_resolved.parents:
        raise ValueError(
            "checkpoint store must live outside the project tree "
            "(a store inside the tree would snapshot itself)"
        )


def _next_checkpoint_id(store_root: Path) -> str:
    existing = []
    root = Path(store_root)
    if root.is_dir():
        for child in root.iterdir():
            if child.name.isdigit():
                existing.append(int(child.name))
    return f"{(max(existing) + 1) if existing else 1:04d}"


def _unique_manifest_object(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate manifest key")
        result[key] = value
    return result


def _load_manifest(store_root: Path, checkpoint_id: str) -> dict:
    if not isinstance(checkpoint_id, str) or re.fullmatch(r"[0-9]{4,}", checkpoint_id) is None:
        raise CheckpointError("invalid checkpoint identity")
    manifest_path = _store_dir(store_root, checkpoint_id) / "manifest.json"
    if not manifest_path.is_file():
        raise CheckpointError(f"unknown checkpoint: {checkpoint_id}")
    try:
        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8"), object_pairs_hook=_unique_manifest_object,
        )
    except (OSError, ValueError) as exc:
        raise CheckpointError(f"checkpoint {checkpoint_id} manifest unreadable: {exc}")
    files = manifest.get("files") if isinstance(manifest, dict) else None
    if (
        not isinstance(manifest, dict)
        or type(manifest.get("version")) is not int
        or manifest.get("version") != 1
        or not isinstance(files, dict)
        or not files
    ):
        raise CheckpointError(f"checkpoint {checkpoint_id} manifest is malformed")
    if manifest.get("id") != checkpoint_id:
        raise CheckpointError(f"checkpoint {checkpoint_id} identity mismatch")
    # A checkpoint must describe the same canonical relative file inventory
    # the snapshotter creates. Corruption must be detected before rollback
    # uses a manifest path, and invalid digests must not be listed as usable.
    if len(files) > MAX_FILES:
        raise CheckpointError(f"checkpoint {checkpoint_id} inventory is malformed")
    for rel, digest in files.items():
        path = PurePosixPath(rel)
        if (
            not path.parts
            or path.is_absolute()
            or path.as_posix() != rel
            or ".." in path.parts
            or "\x00" in rel
            or any(part in EXCLUDED for part in path.parts[:-1])
            or path.name.endswith((".pyc", ".pyo"))
            or not isinstance(digest, str)
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            raise CheckpointError(f"checkpoint {checkpoint_id} inventory is malformed")
    executable_bits = manifest.get("executable_bits")
    if "executable_bits" in manifest and (
        not isinstance(executable_bits, dict)
        or executable_bits.keys() != files.keys()
        or any(type(bits) is not int or bits < 0 or bits & ~0o111 for bits in executable_bits.values())
    ):
        raise CheckpointError(f"checkpoint {checkpoint_id} executable metadata is malformed")
    return manifest


def _executable_bits(project: Path, files) -> dict[str, int]:
    return {rel: (project / rel).stat().st_mode & 0o111 for rel in files}


def list_checkpoints(store_root: Path) -> List[Checkpoint]:
    root = Path(store_root)
    out: List[Checkpoint] = []
    if not root.is_dir():
        return out
    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        try:
            manifest = _load_manifest(root, child.name)
        except CheckpointError:
            continue  # a corrupt entry is skipped here; loading it by id raises
        out.append(
            Checkpoint(
                id=child.name,
                label=str(manifest.get("label", "")),
                file_count=len(manifest["files"]),
                snapshot=dict(manifest["files"]),
            )
        )
    return out


# ---------------------------------------------------------------------------
# Operations
# ---------------------------------------------------------------------------


def create_checkpoint(project: Path, store_root: Path, label: str = "") -> Checkpoint:
    """Snapshot a project into the store. Fails closed (ValueError
    from the inventory layer) on unsafe or empty trees."""
    project = Path(project)
    store_root = Path(store_root)
    _check_store_outside_project(project, store_root)
    snapshot = project_snapshot(project)  # raises on unsafe/empty/oversize
    executable_bits = _executable_bits(project, snapshot["files"])
    store_root.mkdir(parents=True, exist_ok=True)
    while True:
        checkpoint_id = _next_checkpoint_id(store_root)
        dest = _store_dir(store_root, checkpoint_id)
        try:
            dest.mkdir()
            break
        except FileExistsError:
            # Another creator reserved this ID after our directory scan.
            continue

    try:
        files_dir = dest / "files"
        files_dir.mkdir()
        for rel, expected_digest in sorted(snapshot["files"].items()):
            target = files_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(project / rel, target)
            with target.open("rb") as stream:
                copied_digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if copied_digest != expected_digest:
                raise CheckpointError(
                    f"project changed while capturing checkpoint {checkpoint_id}: {rel}"
                )

        # A copy can match its starting digest even if an editor changes
        # that file after it was copied, or adds another file mid-capture.
        try:
            final_files = project_snapshot(project)["files"]
            final_bits = _executable_bits(project, final_files)
        except (OSError, ValueError) as exc:
            raise CheckpointError(f"project changed while capturing checkpoint {checkpoint_id}") from exc
        if final_files != snapshot["files"]:
            raise CheckpointError(f"project changed while capturing checkpoint {checkpoint_id}")
        if final_bits != executable_bits:
            raise CheckpointError(f"project executable bits changed while capturing checkpoint {checkpoint_id}")
        manifest = {
            "version": 1,
            "executable_bits": executable_bits,
            "id": checkpoint_id,
            "label": label,
            "files": snapshot["files"],
        }
        # The final name is the publication marker. A killed process can leave
        # a reserved ID, but readers will never see its half-written manifest.
        pending_manifest = dest / "manifest.pending"
        pending_manifest.write_text(
            json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
        )
        pending_manifest.replace(dest / "manifest.json")
    except OSError as exc:
        shutil.rmtree(dest, ignore_errors=True)
        raise CheckpointError(
            f"could not save checkpoint {checkpoint_id}; resolve the storage error and retry"
        ) from exc
    except Exception:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    return Checkpoint(
        id=checkpoint_id,
        label=label,
        file_count=len(snapshot["files"]),
        snapshot=dict(snapshot["files"]),
    )


def diff_since_checkpoint(
    project: Path, store_root: Path, checkpoint_id: str
) -> CheckpointDiff:
    _check_store_outside_project(project, store_root)
    manifest = _load_manifest(store_root, checkpoint_id)
    return _diff_from_manifest(Path(project), manifest)


def _diff_from_manifest(project: Path, manifest: dict) -> CheckpointDiff:
    """Compare against the exact manifest snapshot already read by the caller."""
    then: Dict[str, str] = dict(manifest["files"])
    now = project_snapshot(project, allow_empty=True)["files"]
    added = sorted(set(now) - set(then))
    deleted = sorted(set(then) - set(now))
    shared = set(now) & set(then)
    expected_bits = manifest.get("executable_bits")
    current_bits = _executable_bits(Path(project), shared) if expected_bits is not None else {}
    modified = sorted(
        rel for rel in shared
        if now[rel] != then[rel] or (expected_bits is not None and current_bits[rel] != expected_bits[rel])
    )
    return CheckpointDiff(added=added, modified=modified, deleted=deleted)


def _directories_blocking_restore(project: Path, restore_paths: list[str], added: list[str]) -> list[Path]:
    """Preflight a file replaced by a directory before removing any project files."""
    added_paths = set(added)
    directories: set[Path] = set()

    def walk_error(exc: OSError) -> None:
        raise CheckpointError("cannot inspect a directory blocking rollback") from exc

    for rel in restore_paths:
        target = project / rel
        if not target.is_dir():
            continue
        for root, child_dirs, names in os.walk(target, onerror=walk_error, followlinks=False):
            folder = Path(root)
            directories.add(folder)
            for name in child_dirs:
                child = folder / name
                if name in EXCLUDED or child.is_symlink():
                    raise CheckpointError(f"untracked directory blocks restoring {rel}")
            for name in names:
                child = folder / name
                relative = child.relative_to(project).as_posix()
                if relative not in added_paths or child.is_symlink():
                    raise CheckpointError(f"untracked file blocks restoring {rel}")
    return sorted(directories, key=lambda path: (-len(path.parts), path.as_posix()))


def _restore_file(source: Path, target: Path, expected_digest: str, executable_bits: int | None = None) -> None:
    """Publish a complete restored file or leave the prior file intact."""
    pending: Path | None = None
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=target.parent, prefix=".forge-restore-", delete=False
        ) as stream:
            pending = Path(stream.name)
        shutil.copyfile(source, pending)
        with pending.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != expected_digest:
            raise CheckpointError("restored file does not match the checkpoint")
        shutil.copymode(target if target.exists() else source, pending)
        if executable_bits is not None:
            current_mode = stat.S_IMODE(pending.stat().st_mode)
            pending.chmod((current_mode & ~0o111) | executable_bits)
        pending.replace(target)
    except OSError as exc:
        raise CheckpointError(f"could not restore {target.name}; retry rollback") from exc
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def rollback(project: Path, store_root: Path, checkpoint_id: str) -> CheckpointDiff:
    """Restore the checkpoint exactly, then verify by re-snapshotting.

    Returns the diff that was undone. Raises CheckpointError if the
    restored tree does not hash-match the checkpoint — a rollback that
    cannot be verified is reported as failed, never as done.
    """
    project = Path(project)
    _check_store_outside_project(project, store_root)
    manifest = _load_manifest(store_root, checkpoint_id)
    then: Dict[str, str] = dict(manifest["files"])
    expected_bits = manifest.get("executable_bits", {})
    # Do not re-read the manifest during rollback: a concurrent replacement
    # could otherwise supply a different deletion/restore plan than the
    # manifest whose hashes and executable metadata we verify below.
    undone = _diff_from_manifest(project, manifest)
    files_dir = _store_dir(store_root, checkpoint_id) / "files"
    # Validate every required copy before touching the working tree.
    # An incomplete or damaged backup must not remove newer local work.
    restore_paths = undone.modified + undone.deleted
    for rel in restore_paths:
        source = files_dir / rel
        try:
            with source.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
        except OSError as exc:
            raise CheckpointError(
                f"checkpoint {checkpoint_id} cannot read its stored copy of {rel}"
            ) from exc
        if digest != then[rel]:
            raise CheckpointError(
                f"checkpoint {checkpoint_id} stored copy does not match its manifest: {rel}"
            )
    blocking_dirs = _directories_blocking_restore(project, restore_paths, undone.added)
    # Remove only paths that block a restore before copying checkpoint files.
    # If a restore fails, unrelated new files must still be available for retry.
    blocking_dir_set = set(blocking_dirs)
    restore_ancestors = {parent for rel in restore_paths for parent in (project / rel).parents}
    prune: set[Path] = set()

    def remove_added(target: Path) -> None:
        if target.is_file() and not target.is_symlink():
            target.unlink()
            prune.update(parent for parent in target.parents if project in parent.parents)

    deferred = []
    for rel in undone.added:
        target = project / rel
        if blocking_dir_set.intersection(target.parents) or target in restore_ancestors:
            remove_added(target)
        else:
            deferred.append(target)
    for directory in blocking_dirs:
        directory.rmdir()
    for rel in restore_paths:
        source = files_dir / rel
        target = project / rel
        _restore_file(source, target, then[rel], expected_bits.get(rel))
    for target in deferred:
        remove_added(target)
    for path in sorted(prune, key=lambda directory: (-len(directory.parts), directory.as_posix())):
        try:
            path.rmdir()  # only succeeds when empty
        except OSError:
            pass
    # Verify: the restored tree must hash-match the checkpoint exactly.
    try:
        now = project_snapshot(project)["files"]
        matching_bits = not expected_bits or _executable_bits(project, now) == expected_bits
    except (OSError, ValueError) as exc:
        raise CheckpointError(f"rollback verification failed: {exc}")
    if now != then or not matching_bits:
        raise CheckpointError(
            "rollback verification failed: restored tree does not match "
            f"checkpoint {checkpoint_id}"
        )
    return undone


# ---------------------------------------------------------------------------
# Whole-project context digest
# ---------------------------------------------------------------------------


def project_context_digest(project: Path, max_files: int = 200) -> str:
    """A compact whole-project view for a generation prompt.

    Deterministic: entry points first (in path order), then every
    other file in path order, each with byte size and hash prefix.
    Truncation past ``max_files`` is stated in the digest itself —
    never silent.
    """
    project = Path(project)
    snapshot = project_snapshot(project)["files"]
    rels = sorted(snapshot)
    entry_points = [r for r in rels if Path(r).name in _ENTRY_POINT_NAMES]
    rest = [r for r in rels if Path(r).name not in _ENTRY_POINT_NAMES]
    ordered = entry_points + rest
    shown = ordered[:max_files]
    lines = [
        f"Project context: {len(rels)} file(s)"
        + (f", showing {len(shown)}" if len(shown) < len(ordered) else ""),
        "Entry points: " + (", ".join(entry_points) if entry_points else "(none)"),
        "Files:",
    ]
    for rel in shown:
        size = (project / rel).stat().st_size
        lines.append(f"- {rel} ({size} bytes, sha256 {snapshot[rel][:12]})")
    if len(shown) < len(ordered):
        lines.append(
            f"[... {len(ordered) - len(shown)} more file(s) not shown — "
            "the digest is truncated, the project is larger than shown ...]"
        )
    return "\n".join(lines)
