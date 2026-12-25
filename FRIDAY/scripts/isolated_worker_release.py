"""Offline worker-only immutable source packaging. Never touches production."""
from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

ACTIVE = "a1c796497bc36caf1c7b0af9c5db7d5c96780b17"
CANDIDATE = "2221cb8dd3c200e7b539904384f7d2e2f3ccc999"
ROLLBACK = "41bf57048bc2ce05bcc7635a9206c5c1b31b781d"
API = "5fc2e26a2349240c33b2cb38c0bc2eda82e3df9e"
ROOT = "FRIDAY/src/friday"
API_OWNER_SESSION = "d125156cea6494d28c210460e60fd8a8b3512fb2c2ca6d8dc71532c547d02957"
# The 12 paths were checked in the actual Server3 FRIDAY-Voice process mount,
# not in the shell workspace. Complete active root identity was not observed.
EXPECTED = {
    "a1c796497bc36caf1c7b0af9c5db7d5c96780b17": {
        "voice/livekit_worker.py": "639ad11d842d4e5dc4866d7ebd5074fc5af21fe388843ae653c8da1816c28c14",
        "voice/local_drain.py": None,
        "voice/owner_session.py": None,
        "voice/owner_voice_reader.py": None,
        "voice/call_control.py": "1730c0bad552edf986672dca751c11f7aaff56a71ed6e65fa300d535bd934dd6",
        "voice/language_profiles.py": "86512f8c2f70dca0e2875cd9e6d17e4b33da4519f2a12b8a3378582a7bb148e0",
        "voice/device_action_worker.py": None,
        "remote/device_pairing.py": None,
        "remote/scoped_device_transport.py": None,
        "remote/voice_device_actions.py": None,
        "remote/device_action_admission.py": None,
        "voice/brain_bridge.py": "8fa9ac5841803b718b41e18e881dc6596c771ed265bd04a1d973b4f6f87b20e6"
    },
    "2221cb8dd3c200e7b539904384f7d2e2f3ccc999": {
        "voice/livekit_worker.py": "ed831558c5cca0b5082025cd21df5711e48eb2e186d3e8412ea6d75aec47cb39",
        "voice/local_drain.py": "9902038d437ee8d183b5034d4f1858a9eb5372fc2d696db8d6af9a0605525ddb",
        "voice/owner_session.py": "27fb152c42b950eff3211f116f506845dc5c4ff81a02bdea17dae8bd5fdb2fc0",
        "voice/owner_voice_reader.py": "d126e581174ba4f85641d173b75e1608a3a4fd4cbc72df312615174220ff505b",
        "voice/call_control.py": "a114a6bfa2d3ce6fb4d449e133025867de7c4e54450c2c37ff841651ea07d873",
        "voice/language_profiles.py": "86512f8c2f70dca0e2875cd9e6d17e4b33da4519f2a12b8a3378582a7bb148e0",
        "voice/device_action_worker.py": "d4d963e1be38b804656add6af562b0474300ba82310163f114eb0765a17facc7",
        "remote/device_pairing.py": "47b6da661d4a2fbe0ed9ef3b303a0e22259bcab4cb7a801c480a0a7a4dd7b647",
        "remote/scoped_device_transport.py": "65d8d5d7db4d9257040843034ce2b1dc0380021c0f43bb20eb78d9fd3545d5ad",
        "remote/voice_device_actions.py": "6f2c0943a4a109d3b4e863dada4d0bd4c22fbb1cb307033b54e8a477ef695c1d",
        "remote/device_action_admission.py": "681cff9d1e8226f68badf577da11d5b2de43bb1f3db6b810d5346bc86d4b44b1",
        "voice/brain_bridge.py": "8fa9ac5841803b718b41e18e881dc6596c771ed265bd04a1d973b4f6f87b20e6"
    },
    "41bf57048bc2ce05bcc7635a9206c5c1b31b781d": {
        "voice/livekit_worker.py": "ce883d3d3e48a497379a65c4aed34f091aa6374807fc6d29f9f16c2a035de603",
        "voice/local_drain.py": None,
        "voice/owner_session.py": None,
        "voice/owner_voice_reader.py": None,
        "voice/call_control.py": None,
        "voice/language_profiles.py": "6f3ec82042cfca7149ab63f10827611b5f086dc5330ad1a32c43f4119417de7e",
        "voice/device_action_worker.py": None,
        "remote/device_pairing.py": None,
        "remote/scoped_device_transport.py": None,
        "remote/voice_device_actions.py": None,
        "remote/device_action_admission.py": None,
        "voice/brain_bridge.py": "8fa9ac5841803b718b41e18e881dc6596c771ed265bd04a1d973b4f6f87b20e6"
    }
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def safe_path(path: str) -> None:
    if (not path or PurePosixPath(path).is_absolute() or "\\" in path
            or any(part in ("", ".", "..") for part in path.split("/"))):
        raise ValueError("unsafe archive path")


def exact_source(repo: Path, revision: str) -> dict[str, tuple[bytes, str, str]]:
    if git(repo, "rev-parse", revision).decode().strip() != revision:
        raise ValueError("source revision mismatch")
    result = {}
    raw = git(repo, "ls-tree", "-r", "-z", revision, ROOT)
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        head, full = entry.decode("utf-8").split("\t", 1)
        mode, kind, blob = head.split()
        if kind != "blob" or mode not in {"100644", "100755"} or not full.startswith(ROOT + "/"):
            raise ValueError("unsupported git object")
        path = full[len(ROOT) + 1:]
        safe_path(path)
        data = git(repo, "cat-file", "blob", blob)
        if path in result or hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != blob:
            raise ValueError("duplicate or invalid git blob")
        result[path] = (data, mode, blob)
    if not result:
        raise ValueError("empty source")
    return result


def verify_expected(source: dict, expected: dict[str, str | None]) -> None:
    actual = {path: digest(source[path][0]) if path in source else None for path in expected}
    if actual != expected:
        raise ValueError("exact source preimage mismatch")


def assert_distinct_mount_identity(worker: tuple[int, int], api: tuple[int, int]) -> None:
    """Synthetic/operator preflight: never authorize an API/worker root alias."""
    if (not isinstance(worker, tuple) or not isinstance(api, tuple)
            or len(worker) != 2 or len(api) != 2
            or any(type(n) is not int or n <= 0 for n in worker + api)
            or worker == api):
        raise ValueError("worker root isolation unverified")


def check_archive(root: Path, record: dict) -> None:
    name = record["archive"]
    safe_path(name)
    if "/" in name:
        raise ValueError("archive name must be direct child")
    archive = root / name
    if archive.is_symlink() or digest(archive.read_bytes()) != record["sha256"]:
        raise ValueError("archive digest mismatch")
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if set(names) != set(record["files"]) or len(names) != len(set(names)) or z.testzip() is not None:
            raise ValueError("archive inventory mismatch")
        for path in names:
            safe_path(path)
            info, row = z.getinfo(path), record["files"][path]
            if (info.is_dir() or stat.S_IFMT(info.external_attr >> 16) != stat.S_IFREG
                    or (info.external_attr >> 16) != int(row["git_mode"], 8)):
                raise ValueError("not regular source")
            data = z.read(path)
            if (len(data) != row["bytes"] or digest(data) != row["sha256"]
                    or hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != row["git_blob"]):
                raise ValueError("archive entry mismatch")


def pack(root: Path, name: str, source: dict, revision: str) -> dict:
    output = root / name
    rows = {}
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for path, (data, mode, blob) in sorted(source.items()):
            safe_path(path)
            info = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = int(mode, 8) << 16
            z.writestr(info, data)
            rows[path] = {"bytes": len(data), "sha256": digest(data), "git_mode": mode, "git_blob": blob}
    record = {"archive": name, "source_revision": revision, "sha256": digest(output.read_bytes()), "files": rows}
    check_archive(root, record)
    return record


def validate_isolation_manifest(plan: dict) -> None:
    if (plan["service"] != "FRIDAY-Voice"
            or plan["api_mount_write_forbidden"] is not True
            or plan["install_mode"] != "whole_immutable_separate_worker_source_mount"
            or plan["live_rollout_authorized"] is not False
            or plan["initial_authoritative_active_call_state"] != "unknown"
            or plan["requires_authorized_maintenance_or_verified_drain"] is not True
            or plan["signed_reader_enabled"] != "0"
            or plan["device_action_enabled"] != "0"
            or plan["candidate"]["source_revision"] != CANDIDATE
            or plan["rollback"]["source_revision"] != ROLLBACK
            or plan["active_preimage"]["source_revision"] != ACTIVE
            or plan["active_preimage"]["full_live_root_verified"] is not False
            or plan["api_shared_owner_session_sha256"] != API_OWNER_SESSION
            or plan["candidate"]["files"]["voice/owner_session.py"]["sha256"] == API_OWNER_SESSION):
        raise ValueError("worker release boundary or safety status invalid")
    for row, revision in ((plan["candidate"], CANDIDATE), (plan["rollback"], ROLLBACK)):
        if len(row["files"]) < len(EXPECTED[CANDIDATE]):
            raise ValueError("incomplete worker source root")
        expected = EXPECTED[revision]
        actual = {path: row["files"][path]["sha256"] if path in row["files"] else None for path in expected}
        if actual != expected:
            raise ValueError("worker manifest dependency mismatch")
    if set(plan["rollback"]["files"]) & {
        path for path, value in EXPECTED[ROLLBACK].items() if value is None
    }:
        raise ValueError("quarantine rollback retains candidate-only code")


def build(candidate_repo: Path, active_repo: Path, rollback_repo: Path, api_repo: Path, target: Path) -> dict:
    active = exact_source(active_repo, ACTIVE)
    candidate = exact_source(candidate_repo, CANDIDATE)
    rollback = exact_source(rollback_repo, ROLLBACK)
    api = exact_source(api_repo, API)
    for source, revision in ((active, ACTIVE), (candidate, CANDIDATE), (rollback, ROLLBACK)):
        verify_expected(source, EXPECTED[revision])
    if digest(api["voice/owner_session.py"][0]) != API_OWNER_SESSION:
        raise ValueError("deployed API shared module preimage mismatch")
    target.mkdir(parents=True, exist_ok=False)
    plan = {
        "schema": "friday-isolated-worker-root-review/v1",
        "service": "FRIDAY-Voice",
        "api_mount_write_forbidden": True,
        "install_mode": "whole_immutable_separate_worker_source_mount",
        "live_rollout_authorized": False,
        "initial_authoritative_active_call_state": "unknown",
        "requires_authorized_maintenance_or_verified_drain": True,
        "signed_reader_enabled": "0",
        "device_action_enabled": "0",
        "api_source_revision": API,
        "api_shared_owner_session_sha256": API_OWNER_SESSION,
        "active_preimage": {
            "source_revision": ACTIVE, "observed_actual_mount_paths": EXPECTED[ACTIVE],
            "full_live_root_verified": False,
            "expected_repository_root_sha256": {p: digest(v[0]) for p, v in sorted(active.items())},
        },
        "candidate": pack(target, "worker-candidate-root.zip", candidate, CANDIDATE),
        "rollback": pack(target, "worker-quarantine-rollback-root.zip", rollback, ROLLBACK),
        "preflight_required": [
            "Verify actual current process mount and complete source snapshot independently; do not rely on shell path.",
            "Verify worker/API source root device/inode are distinct; never extract this archive over API root.",
            "No authoritative drain on the active a1c worker; first swap requires explicitly authorized maintenance or verified admission/drain.",
            "Stage whole reviewed worker source in a separate immutable root; never overlay files or delete unknown paths.",
            "Use exact quarantine rollback root, never restore unsafe a1c worker. Preserve API source mount byte-for-byte.",
            "Runtime SDK, environment, signed voice middleware, live audio, device transport and pilot acceptance remain separate gates.",
        ],
    }
    validate_isolation_manifest(plan)
    (target / "worker-isolated-release-plan.json").write_text(json.dumps(plan, sort_keys=True, indent=2))
    for label in ("candidate", "rollback"):
        row = plan[label]
        print(label, len(row["files"]), row["sha256"])
    return plan


if __name__ == "__main__":
    if len(sys.argv) != 6:
        raise SystemExit("usage: script candidate_repo active_repo rollback_repo api_repo new_output_dir")
    build(*(Path(x) for x in sys.argv[1:]))
