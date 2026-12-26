"""Synthetic root-owned release trees and mount metadata; no production IO."""
from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from friday.autonomous import runtime_source_identity as identity

REV = "a" * 40
RELEASES = Path("/fixture/releases")
SOURCE = RELEASES / REV / "friday-src"
TARGET = Path("/fixture/import/friday")
MANIFEST = SOURCE.parent / "source-manifest.json"
MOUNTINFO = Path("/proc/self/mountinfo")
DEVICE = os.makedev(8, 1)


class FixtureFS:
    def __init__(self):
        self.infos = {}
        self.contents = {}
        self.reads = []
        self._inode = 100
        self.mount = f"33 30 8:1 {SOURCE} {TARGET} ro,relatime - ext4 /dev/fixture rw\n".encode()
        for parent in reversed(RELEASES.parents):
            self.directory(parent, mode=0o755)
        self.directory(RELEASES, mode=0o755)
        self.directory(SOURCE.parent)
        self.directory(SOURCE)
        self.infos[TARGET] = self.infos[SOURCE]
        self.directory(SOURCE / "autonomous")
        self.infos[TARGET / "autonomous"] = self.infos[SOURCE / "autonomous"]
        self.files = {"__init__.py": b"pass\n", "autonomous/sample.py": b"answer = 42\n"}
        self.rows = []
        for rel, data in self.files.items():
            path = SOURCE / rel
            self.file(path, data)
            self.infos[TARGET / rel] = self.infos[path]
            self.contents[TARGET / rel] = data
            self.rows.append({
                "path": identity._ROOT + rel, "git_mode": "100644",
                "git_blob_sha1": hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest(),
                "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
            })
        self.body = {"source_revision": REV, "root": identity._ROOT.rstrip("/"),
                     "archive_sha256": "b"*64, "files": self.rows}
        self.update_manifest()

    def directory(self, path, mode=0o555):
        self._inode += 1
        self.infos[path] = SimpleNamespace(st_mode=stat.S_IFDIR|mode, st_uid=0,
            st_dev=DEVICE, st_ino=self._inode, st_size=0, st_mtime_ns=1, st_ctime_ns=1)

    def file(self, path, data, mode=0o444, uid=0):
        self._inode += 1
        self.infos[path] = SimpleNamespace(st_mode=stat.S_IFREG|mode, st_uid=uid,
            st_dev=DEVICE, st_ino=self._inode, st_size=len(data), st_mtime_ns=1, st_ctime_ns=1)
        self.contents[path] = data

    def update_manifest(self, raw=None):
        self.file(MANIFEST, json.dumps(self.body).encode() if raw is None else raw)

    def lstat(self, path):
        if path not in self.infos:
            raise FileNotFoundError()
        return self.infos[path]

    def names(self, path):
        return (p.name for p in self.infos if p.parent == path and p != path)

    def read(self, path, cap, *, regular=True):
        self.reads.append(path)
        data = self.mount if path == MOUNTINFO else self.contents[path]
        if len(data) > cap:
            raise identity.IdentityError("file_drift_or_bound_exceeded")
        return data


def verify(fs, **overrides):
    defaults = dict(mountinfo=fs.mount, package_file=str(TARGET / "__init__.py"),
                    package_spec_origin=str(TARGET / "__init__.py"), package_paths=(str(TARGET),),
                    expected_mount=TARGET, releases_root=RELEASES)
    defaults.update(overrides)
    return identity._verify(fs, **defaults)


def test_exact_root_owned_bind_manifest_tree_is_verified_but_process_is_not():
    fs = FixtureFS()
    result = verify(fs)
    assert result.status == "mounted_source_verified", result
    assert result.source_revision == REV and result.file_count == 2
    assert result.verified_bytes == sum(len(x) for x in fs.files.values())
    # Independent Git tree payload construction for these two fixture files.
    blob0 = bytes.fromhex(fs.rows[0]["git_blob_sha1"])
    blob1 = bytes.fromhex(fs.rows[1]["git_blob_sha1"])
    sub = b"100644 sample.py\0" + blob1
    subhash = hashlib.sha1(f"tree {len(sub)}\0".encode() + sub).digest()
    root = b"100644 __init__.py\0" + blob0 + b"40000 autonomous\0" + subhash
    expected = hashlib.sha1(f"tree {len(root)}\0".encode() + root).hexdigest()
    assert result.source_tree_sha1 == expected
    assert result.manifest_sha256 == hashlib.sha256(fs.contents[MANIFEST]).hexdigest()
    assert not result.process_revision_verified and not result.canonical_checkout_verified
    assert not result.independent_commit_tree_binding_verified and not result.archive_bytes_verified


@pytest.mark.parametrize("wrong", ["rw", "missing", "nested", "duplicate", "device", "foreign"])
def test_wrong_or_ambiguous_mount_rejected_before_manifest_read(wrong):
    fs = FixtureFS()
    if wrong == "rw":
        fs.mount = fs.mount.replace(b"ro,relatime", b"rw,relatime")
    elif wrong == "missing":
        fs.mount = b""
    elif wrong == "nested":
        fs.mount += f"34 33 8:1 /different {TARGET}/autonomous ro - ext4 /dev/fixture rw\n".encode()
    elif wrong == "duplicate":
        fs.mount += fs.mount
    elif wrong == "device":
        fs.mount = fs.mount.replace(b"8:1", b"8:2")
    else:
        fs.mount = fs.mount.replace(str(SOURCE).encode(), b"/foreign/release")
    assert not verify(fs).mounted_source_verified
    assert fs.reads == []


def test_imported_path_and_spec_do_not_match_canonical_bind():
    fs = FixtureFS()
    for kwargs in ({"package_file": "/other/friday/__init__.py"},
                   {"package_spec_origin": "/elsewhere"},
                   {"package_paths": (str(TARGET), "/elsewhere")}):
        assert verify(fs, **kwargs).reason == "imported_package_origin_mismatch"
    assert fs.reads == []


@pytest.mark.parametrize("fault", ["root-owner", "writable", "symlink", "inode", "manifest-owner"])
def test_unsafe_root_ownership_mode_or_symlink_fails_closed(fault):
    fs = FixtureFS()
    if fault == "root-owner":
        fs.infos[SOURCE.parent].st_uid = 1000
    elif fault == "writable":
        fs.infos[SOURCE].st_mode |= 0o020
    elif fault == "symlink":
        fs.infos[SOURCE.parent].st_mode = stat.S_IFLNK | 0o777
    elif fault == "inode":
        fs.infos[TARGET] = SimpleNamespace(**vars(fs.infos[SOURCE]))
        fs.infos[TARGET].st_ino += 1
    else:
        fs.infos[MANIFEST].st_uid = 1000
    assert not verify(fs).mounted_source_verified
    assert fs.reads == []


@pytest.mark.parametrize("fault", ["stale-revision", "duplicate-entry", "path-escape", "duplicate-key", "secret-path", "oversized"])
def test_manifest_rejected_before_source_reads(fault):
    fs = FixtureFS()
    if fault == "stale-revision":
        fs.body["source_revision"] = "c"*40
    elif fault == "duplicate-entry":
        fs.body["files"].append(dict(fs.rows[0]))
    elif fault == "path-escape":
        fs.rows[0]["path"] = identity._ROOT + "../outside"
    elif fault == "secret-path":
        fs.rows[0]["path"] = identity._ROOT + "private.key"
    elif fault == "oversized":
        fs.rows[0]["bytes"] = identity._MAX_FILE_BYTES+1
    if fault == "duplicate-key":
        fs.update_manifest(json.dumps(fs.body).encode()[:-1] + b',"root":"FRIDAY/src/friday"}')
    else:
        fs.update_manifest()
    assert not verify(fs).mounted_source_verified
    assert fs.reads == [MANIFEST]


@pytest.mark.parametrize("fault", ["extra", "bytecode", "missing", "symlink", "wrong-mode", "foreign-inode"])
def test_exact_tree_mismatch_rejected_before_source_reads(fault):
    fs = FixtureFS()
    if fault == "extra":
        fs.file(TARGET / "extra.py", b"private")
    elif fault == "bytecode":
        fs.directory(TARGET / "__pycache__")
    elif fault == "missing":
        del fs.infos[TARGET / "__init__.py"]
    elif fault == "symlink":
        fs.infos[TARGET / "__init__.py"].st_mode = stat.S_IFLNK | 0o777
    elif fault == "wrong-mode":
        fs.infos[TARGET / "__init__.py"].st_mode |= 0o111
    else:
        fs.infos[SOURCE / "__init__.py"] = SimpleNamespace(**vars(fs.infos[TARGET / "__init__.py"]))
        fs.infos[SOURCE / "__init__.py"].st_ino += 1
    assert not verify(fs).mounted_source_verified
    if fault != "foreign-inode":
        assert fs.reads == [MANIFEST]


def test_tampered_same_size_source_and_bind_change_never_verified():
    fs = FixtureFS()
    fs.contents[TARGET / "__init__.py"] = b"fail\n"
    assert verify(fs).reason == "source_hash_or_metadata_mismatch"
    fs = FixtureFS()
    original = fs.mount
    fs.mount = original.replace(b"ro,relatime", b"rw,relatime")
    assert not verify(fs, mountinfo=original).mounted_source_verified

def test_public_wrapper_uses_real_import_origin_and_ignores_environment_revision(monkeypatch):
    import sys

    fs = FixtureFS()
    package = sys.modules["friday"]
    monkeypatch.setattr(package, "__file__", str(TARGET / "__init__.py"), raising=False)
    monkeypatch.setattr(package, "__path__", [str(TARGET)], raising=False)
    monkeypatch.setattr(package, "__spec__", SimpleNamespace(origin=str(TARGET / "__init__.py")), raising=False)
    monkeypatch.setattr(identity, "_LocalFilesystem", lambda: fs)
    monkeypatch.setenv("FRIDAY_BUILD_SHA", "c"*40)
    result = identity.verify_runtime_source_identity(expected_mount=TARGET, releases_root=RELEASES)
    assert result.source_revision == REV and result.mounted_source_verified
    assert not result.process_revision_verified
    monkeypatch.setattr(package, "__file__", "/checkout/friday/__init__.py")
    result = identity.verify_runtime_source_identity(expected_mount=TARGET, releases_root=RELEASES)
    assert result.reason == "imported_package_origin_mismatch" and result.source_revision is None


@pytest.mark.skipif(os.name != "posix" or not Path("/proc/self/mountinfo").exists(), reason="Linux mount metadata")
def test_local_reader_is_bounded_and_does_not_follow_final_symlink():
    fs = identity._LocalFilesystem()
    assert fs.read(Path("/proc/self/mountinfo"), identity._MAX_MOUNTINFO_BYTES, regular=False)
    with pytest.raises(identity.IdentityError):
        fs.read(Path("/dev/null"), 16)
    with pytest.raises(OSError):
        fs.read(Path("/proc/self/exe"), 16)


def test_v3_ui_provenance_manifest_accepted_without_claiming_ui_or_process_proof():
    fs = FixtureFS()
    fs.body["ui_provenance"] = {"source_revision": "d"*40, "git_tree_sha1": "e"*40,
        "export_artifact_id": 12, "export_sha256": "f"*64,
        "provenance_artifact_id": 13, "provenance_sha256": "b"*64}
    fs.update_manifest()
    assert verify(fs).mounted_source_verified
    fs.body["ui_provenance"]["inner_export_sha256"] = "f"*64
    fs.update_manifest()
    assert verify(fs).mounted_source_verified
    fs.body["ui_provenance"]["inner_export_sha256"] = "unsafe"
    fs.update_manifest()
    assert not verify(fs).mounted_source_verified
    fs.body["ui_provenance"]["inner_export_sha256"] = "f"*64
    fs.body["ui_provenance"]["export_sha256"] = "unsafe"
    fs.update_manifest()
    assert not verify(fs).mounted_source_verified


@pytest.mark.parametrize("fault", ["none", "missing-manifest", "tampered", "symlink"])
def test_actual_owner_chat_revision_route(fault, monkeypatch):
    from unittest.mock import AsyncMock, patch
    from fastapi.testclient import TestClient
    from friday.api import server
    from friday.autonomous import owner_capabilities as owner
    fs = FixtureFS()
    if fault == "missing-manifest":
        del fs.infos[MANIFEST]
    elif fault == "tampered":
        fs.contents[TARGET / "__init__.py"] = b"fail\n"
    elif fault == "symlink":
        fs.infos[MANIFEST].st_mode = stat.S_IFLNK | 0o777
    calls = []
    def fixture_verify(**kwargs):
        assert kwargs["expected_mount"] == owner._RUNTIME_PACKAGE
        assert kwargs["releases_root"] == owner._RUNTIME_RELEASES
        calls.append(kwargs)
        return verify(fs)
    monkeypatch.setattr(owner, "_identity_cache", None)
    monkeypatch.setattr(identity, "verify_runtime_source_identity", fixture_verify)
    monkeypatch.setattr(owner, "_revision_status", lambda: "Local source checkout commit: " + "c"*40 + "\nLocal branch: main\nRunning process/deployed revision: unavailable")
    prompt = "FRIDAY, tell me the exact running Git commit and branch. Read-only, do not change anything."
    with patch.object(server.agent, "process_message", side_effect=AssertionError("Brain must not run")), patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), patch.object(server, "_finalize_conversation_entry", AsyncMock()):
        client = TestClient(server.app)
        for cached in (False, True):
            resp = client.post("/api/chat", json={"message": prompt})
            assert resp.status_code == 200, resp.text[:500]
            body = resp.json()
            assert "c"*40 in body["reply"]
            assert body["metadata"]["mounted_source_verified"] is (fault == "none"), body
            assert body["metadata"]["mounted_source_cached"] is cached
            assert body["metadata"]["process_revision_verified"] is False
            assert body["metadata"]["deployed_revision_verified"] is False
            assert str(TARGET) not in body["reply"] and str(MANIFEST) not in body["reply"]
            if fault == "none":
                assert body["metadata"]["mounted_source_revision"] == REV
                assert "Independent commit-to-tree binding and process-start identity are not verified" in body["reply"]
            else:
                assert "mounted_source_revision" not in body["metadata"]
                assert REV not in body["reply"]
    assert len(calls) == 1


def test_cache_expiration_and_concurrent_verification_fail_closed(monkeypatch):
    from friday.autonomous import owner_capabilities as owner
    fs = FixtureFS()
    monkeypatch.setattr(owner, "_identity_cache", None)
    monkeypatch.setattr(identity, "verify_runtime_source_identity", lambda **kwargs: verify(fs))
    assert owner._mounted_identity()[0].mounted_source_verified
    with owner._identity_lock:
        result, checked, cached = owner._mounted_identity()
        assert not result.mounted_source_verified and checked is None and not cached
    fs.contents[TARGET / "__init__.py"] = b"fail\n"
    monkeypatch.setattr(owner, "_IDENTITY_TTL_SECONDS", 0)
    result, checked, cached = owner._mounted_identity()
    assert not result.mounted_source_verified and not cached
