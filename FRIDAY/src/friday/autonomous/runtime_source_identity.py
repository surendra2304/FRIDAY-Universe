"""Verify a deployed immutable FRIDAY source bundle without claiming process identity.

The operator supplies trusted mount/release roots, never a caller pathname.
Only package-source files in a root-owned manifest are read. The manifest
claims a Git revision; the verifier independently reconstructs its Git tree,
not the commit object or process start history.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import sys
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any

_ROOT = "FRIDAY/src/friday/"
_SHA1 = re.compile(r"[0-9a-f]{40}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_SAFE_COMPONENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}")
_MAX_MOUNTINFO_BYTES = 2 * 1024 * 1024
_MAX_MANIFEST_BYTES = 2 * 1024 * 1024
_MAX_FILES = 2048
_MAX_ENTRIES = 4096
_MAX_FILE_BYTES = 4 * 1024 * 1024
_MAX_TOTAL_BYTES = 64 * 1024 * 1024
_MAX_DEPTH = 16


class IdentityError(Exception):
    pass


@dataclass(frozen=True)
class SourceIdentity:
    status: str = "unverified"
    reason: str = "unknown"
    mounted_source_verified: bool = False
    source_revision: str | None = None
    source_tree_sha1: str | None = None
    manifest_sha256: str | None = None
    file_count: int = 0
    verified_bytes: int = 0
    # The root-owned manifest's revision claim is not an independently
    # fetched Git commit-to-tree receipt, and a mounted tree does not
    # attest when the already-running process imported its code.
    independent_commit_tree_binding_verified: bool = False
    archive_bytes_verified: bool = False
    canonical_checkout_verified: bool = False
    process_revision_verified: bool = False

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def _stable_stat(st: os.stat_result) -> tuple:
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_mode, st.st_uid)


class _LocalFilesystem:
    """Production OS boundary. No caller input or credential-location reads."""
    def lstat(self, path: Path):
        return path.lstat()

    def names(self, path: Path):
        # Yield without materializing an unbounded directory.
        with os.scandir(path) as entries:
            for entry in entries:
                yield entry.name

    def read(self, path: Path, cap: int, *, regular: bool = True) -> bytes:
        fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            before = os.fstat(fd)
            if regular and (not stat.S_ISREG(before.st_mode) or before.st_size > cap):
                raise IdentityError("unsafe_file")
            with os.fdopen(fd, "rb", closefd=False) as stream:
                data = stream.read(cap + 1)
            after = os.fstat(fd)
            if len(data) > cap or (regular and (
                _stable_stat(before) != _stable_stat(after) or len(data) != before.st_size
            )):
                raise IdentityError("file_drift_or_bound_exceeded")
            return data
        finally:
            os.close(fd)


def _safe_absolute(path: Path) -> bool:
    return path.is_absolute() and ".." not in path.parts and str(path) == os.path.normpath(str(path))


def _directory(fs, path: Path, *, immutable: bool) -> Any:
    info = fs.lstat(path)
    mask = 0o222 if immutable else 0o022
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & mask:
        raise IdentityError("unsafe_release_directory")
    return info


def _immutable_file(fs, path: Path) -> Any:
    info = fs.lstat(path)
    if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o222:
        raise IdentityError("unsafe_release_file")
    return info


def _mount_unescape(value: str) -> str:
    # Linux mountinfo only escapes these four chars. Do not accept arbitrary
    # octal or double-decode user-controlled sequences.
    if re.search(r"\\(?!040|011|012|134)", value):
        raise IdentityError("malformed_mountinfo")
    return re.sub(r"\\(040|011|012|134)", lambda m: chr(int(m[1], 8)), value)


def _bind_record(raw: bytes, target: Path, releases: Path) -> tuple[str, Path, str]:
    if len(raw) > _MAX_MOUNTINFO_BYTES:
        raise IdentityError("mountinfo_bound_exceeded")
    matches = []
    prefix = str(target) + "/"
    for line in raw.decode("utf-8", errors="strict").splitlines():
        fields = line.split(" ")
        if len(fields) < 10 or "-" not in fields:
            raise IdentityError("malformed_mountinfo")
        root, mount_point = _mount_unescape(fields[3]), _mount_unescape(fields[4])
        if mount_point == str(target):
            matches.append((root, fields[5].split(","), fields[2]))
        elif mount_point.startswith(prefix):
            raise IdentityError("nested_package_mount")
    if len(matches) != 1:
        raise IdentityError("expected_unique_package_bind")
    root, flags, device = matches[0]
    if "ro" not in flags or "rw" in flags:
        raise IdentityError("package_bind_not_read_only")
    source = Path(root)
    if not _safe_absolute(source) or source.parent.parent != releases or source.name != "friday-src":
        raise IdentityError("unexpected_release_root")
    revision = source.parent.name
    if not _SHA1.fullmatch(revision) or not re.fullmatch(r"[0-9]+:[0-9]+", device):
        raise IdentityError("invalid_release_identity")
    return revision, source, device


def _strict_json(data: bytes):
    def exact_pairs(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise IdentityError("duplicate_manifest_key")
            out[key] = value
        return out
    return json.loads(data, object_pairs_hook=exact_pairs)


def _manifest(data: bytes, revision: str) -> dict[str, dict]:
    if len(data) > _MAX_MANIFEST_BYTES:
        raise IdentityError("manifest_bound_exceeded")
    body = _strict_json(data)
    if (
        not isinstance(body, dict) or set(body) not in ({"source_revision", "root", "archive_sha256", "files"}, {"source_revision", "root", "archive_sha256", "files", "ui_provenance"})
        or body["source_revision"] != revision or body["root"] != _ROOT.rstrip("/")
        or not isinstance(body["archive_sha256"], str) or not _SHA256.fullmatch(body["archive_sha256"])
        or not isinstance(body["files"], list) or not 1 <= len(body["files"]) <= _MAX_FILES
    ):
        raise IdentityError("invalid_manifest_header")
    # V3 packaging adds a separate UI evidence receipt. It is not used as
    # proof of runtime source; validate its shape and never follow its values.
    if "ui_provenance" in body:
        ui = body["ui_provenance"]
        keys = {"source_revision", "git_tree_sha1", "export_artifact_id",
                "export_sha256", "provenance_artifact_id", "provenance_sha256"}
        if (not isinstance(ui, dict) or set(ui) not in (keys, keys | {"inner_export_sha256"})
            or ("inner_export_sha256" in ui and (not isinstance(ui["inner_export_sha256"], str)
                or not _SHA256.fullmatch(ui["inner_export_sha256"])))
            or any(not isinstance(ui[k], str) or not _SHA1.fullmatch(ui[k])
                   for k in ("source_revision", "git_tree_sha1"))
            or any(not isinstance(ui[k], str) or not _SHA256.fullmatch(ui[k])
                   for k in ("export_sha256", "provenance_sha256"))
            or any(type(ui[k]) is not int or ui[k] < 1 for k in
                   ("export_artifact_id", "provenance_artifact_id"))):
            raise IdentityError("invalid_manifest_ui_receipt")
    files = {}
    total = 0
    for row in body["files"]:
        if not isinstance(row, dict) or set(row) != {"path", "git_mode", "git_blob_sha1", "sha256", "bytes"}:
            raise IdentityError("invalid_manifest_entry")
        path = row["path"]
        if not isinstance(path, str) or not path.startswith(_ROOT):
            raise IdentityError("unsafe_manifest_path")
        rel = path[len(_ROOT):]
        parts = rel.split("/")
        if (
            len(parts) > _MAX_DEPTH or any(not _SAFE_COMPONENT.fullmatch(p) for p in parts)
            or str(PurePosixPath(rel)) != rel
            or parts[-1].lower().endswith((".pem", ".key", ".p12", ".pfx", ".env", ".db", ".sqlite", ".pyc"))
            or "__pycache__" in parts
            or rel in files
        ):
            raise IdentityError("unsafe_or_duplicate_manifest_path")
        if (row["git_mode"] not in ("100644", "100755")
            or not isinstance(row["git_blob_sha1"], str) or not _SHA1.fullmatch(row["git_blob_sha1"])
            or not isinstance(row["sha256"], str) or not _SHA256.fullmatch(row["sha256"])
            or type(row["bytes"]) is not int or not 0 <= row["bytes"] <= _MAX_FILE_BYTES):
            raise IdentityError("invalid_manifest_entry")
        total += row["bytes"]
        if total > _MAX_TOTAL_BYTES:
            raise IdentityError("source_bytes_bound_exceeded")
        files[rel] = row
    if "__init__.py" not in files:
        raise IdentityError("package_init_missing")
    return files


def _tree_hash(files: dict[str, dict]) -> str:
    root: dict[str, Any] = {}
    for rel, row in files.items():
        parts = rel.split("/")
        node = root
        for part in parts[:-1]:
            child = node.setdefault(part, {})
            if not isinstance(child, dict):
                raise IdentityError("manifest_path_conflict")
            node = child
        if parts[-1] in node:
            raise IdentityError("manifest_path_conflict")
        node[parts[-1]] = (row["git_mode"], row["git_blob_sha1"])

    def hash_tree(node: dict) -> str:
        entries = []
        # Git directory order compares the name with a trailing slash.
        ordered = sorted(node.items(), key=lambda pair: (pair[0] + ("/" if isinstance(pair[1], dict) else "")).encode())
        for name, value in ordered:
            mode, digest = ("40000", hash_tree(value)) if isinstance(value, dict) else value
            entries.append(f"{mode} {name}\0".encode() + bytes.fromhex(digest))
        payload = b"".join(entries)
        return hashlib.sha1(f"tree {len(payload)}\0".encode() + payload).hexdigest()
    return hash_tree(root)


def _inventory(fs, root: Path, manifest: dict[str, dict]) -> dict[str, Any]:
    # Establish exact tree shape before reading *any* source bytes. Unknown
    # files, bytecode, symlinks and unexpected directories fail closed.
    allowed_dirs = {str(PurePosixPath(rel).parent) for rel in manifest}
    allowed_dirs |= {str(parent) for rel in manifest for parent in PurePosixPath(rel).parents}
    observed: dict[str, Any] = {}
    stack = [(root, "")]
    seen = 0
    while stack:
        directory, rel_dir = stack.pop()
        _directory(fs, directory, immutable=True)
        for name in fs.names(directory):
            seen += 1
            if seen > _MAX_ENTRIES or not _SAFE_COMPONENT.fullmatch(name) or name == "__pycache__":
                raise IdentityError("unexpected_source_tree_entry")
            rel = f"{rel_dir}/{name}" if rel_dir else name
            path = directory / name
            info = fs.lstat(path)
            if stat.S_ISDIR(info.st_mode):
                if rel not in allowed_dirs or len(rel.split("/")) >= _MAX_DEPTH:
                    raise IdentityError("unexpected_source_directory")
                stack.append((path, rel))
            elif stat.S_ISREG(info.st_mode) and rel in manifest:
                info = _immutable_file(fs, path)
                row = manifest[rel]
                mode = "100755" if info.st_mode & 0o111 else "100644"
                if info.st_size != row["bytes"] or mode != row["git_mode"]:
                    raise IdentityError("source_metadata_mismatch")
                observed[rel] = info
            else:
                raise IdentityError("unexpected_or_unsafe_source_entry")
    if set(observed) != set(manifest):
        raise IdentityError("source_tree_incomplete")
    return observed


def _verify(fs, *, mountinfo: bytes, package_file: str, package_spec_origin: str,
            package_paths: tuple[str, ...], expected_mount: Path, releases_root: Path) -> SourceIdentity:
    try:
        if not _safe_absolute(expected_mount) or not _safe_absolute(releases_root):
            raise IdentityError("invalid_operator_layout")
        if (package_file != str(expected_mount / "__init__.py") or package_spec_origin != package_file
            or package_paths != (str(expected_mount),)):
            raise IdentityError("imported_package_origin_mismatch")
        revision, source, device = _bind_record(mountinfo, expected_mount, releases_root)
        # All release ancestors must be real root-owned dirs. The release
        # itself and package tree are non-writable even by ordinary owner bits.
        for parent in reversed(releases_root.parents):
            _directory(fs, parent, immutable=False)
        _directory(fs, releases_root, immutable=False)
        _directory(fs, source.parent, immutable=True)
        source_stat = _directory(fs, source, immutable=True)
        target_stat = _directory(fs, expected_mount, immutable=True)
        if (source_stat.st_dev, source_stat.st_ino) != (target_stat.st_dev, target_stat.st_ino):
            raise IdentityError("release_bind_inode_mismatch")
        if device != f"{os.major(target_stat.st_dev)}:{os.minor(target_stat.st_dev)}":
            raise IdentityError("release_bind_device_mismatch")
        manifest_path = source.parent / "source-manifest.json"
        info = _immutable_file(fs, manifest_path)
        if info.st_size > _MAX_MANIFEST_BYTES:
            raise IdentityError("manifest_bound_exceeded")
        manifest_bytes = fs.read(manifest_path, _MAX_MANIFEST_BYTES)
        files = _manifest(manifest_bytes, revision)
        tree = _tree_hash(files)
        # Read the actual imported mount, not a possibly different checkout.
        observed = _inventory(fs, expected_mount, files)
        source_seen = _inventory(fs, source, files)
        total = 0
        for rel, row in files.items():
            path = expected_mount / rel
            if (observed[rel].st_dev, observed[rel].st_ino) != (source_seen[rel].st_dev, source_seen[rel].st_ino):
                raise IdentityError("source_file_bind_mismatch")
            data = fs.read(path, row["bytes"])
            if (
                len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]
                or hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != row["git_blob_sha1"]
                or _stable_stat(_immutable_file(fs, path)) != _stable_stat(observed[rel])
            ):
                raise IdentityError("source_hash_or_metadata_mismatch")
            total += len(data)
        if _stable_stat(_immutable_file(fs, manifest_path)) != _stable_stat(info):
            raise IdentityError("manifest_drift")
        # Re-read mountinfo after hashing; remount/rebinding invalidates proof.
        final_mountinfo = fs.read(Path("/proc/self/mountinfo"), _MAX_MOUNTINFO_BYTES, regular=False)
        if _bind_record(final_mountinfo, expected_mount, releases_root) != (revision, source, device):
            raise IdentityError("bind_drift")
        if _stable_stat(_directory(fs, expected_mount, immutable=True)) != _stable_stat(target_stat):
            raise IdentityError("bind_root_drift")
        return SourceIdentity(
            status="mounted_source_verified", reason="exact_root_owned_manifest_tree",
            mounted_source_verified=True, source_revision=revision,
            source_tree_sha1=tree, manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
            file_count=len(files), verified_bytes=total,
        )
    except IdentityError as exc:
        return SourceIdentity(reason=str(exc))
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError):
        return SourceIdentity(reason="source_identity_unavailable")


def verify_runtime_source_identity(*, expected_mount: Path, releases_root: Path) -> SourceIdentity:
    """Inspect actual imported package and its read-only bind.

    Both paths must come from trusted deployment code/config, never a voice
    command or HTTP request. Does not read environment, Git checkout or secrets.
    The result attests measured mounted source only; it never asserts which
    bytes a process loaded at startup or claims independent Git commit proof.
    """
    fs = _LocalFilesystem()
    package = sys.modules.get("friday")
    try:
        mountinfo = fs.read(Path("/proc/self/mountinfo"), _MAX_MOUNTINFO_BYTES, regular=False)
        spec = getattr(package, "__spec__", None)
        return _verify(
            fs, mountinfo=mountinfo, package_file=getattr(package, "__file__", ""),
            package_spec_origin=getattr(spec, "origin", ""), package_paths=tuple(getattr(package, "__path__", ())),
            expected_mount=expected_mount, releases_root=releases_root,
        )
    except (OSError, IdentityError, TypeError, ValueError):
        return SourceIdentity(reason="source_identity_unavailable")
