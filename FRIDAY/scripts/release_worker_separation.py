"""Offline packaging only. No production probes, installs, restarts or credential reads."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

API_CANDIDATE = "5fc2e26a2349240c33b2cb38c0bc2eda82e3df9e"
UI_SOURCE_REVISION = "5d6f579add7d5e6f2ae33effb26406823074efbf"
API_ROLLBACK = "e4e20ca874f23afa7ecdf46cd3ec766af28e7738"
WORKER_CANDIDATE = "24b903495713736e004904753eb02ea92502ca99"
WORKER_ROLLBACK = "41bf57048bc2ce05bcc7635a9206c5c1b31b781d"
WORKER_ONLY = frozenset({
    "voice/livekit_worker.py", "voice/local_drain.py", "voice/owner_voice_reader.py",
})
SHARED_OWNER_PROOF = "voice/owner_session.py"
ROOT = "FRIDAY/src/friday"
EXPECTED_WORKER = {
    "voice/livekit_worker.py": "ce62f1717a5300e3838f864174fda62675c778303b33e229878e7d4e430a2f13",
    "voice/local_drain.py": "9902038d437ee8d183b5034d4f1858a9eb5372fc2d696db8d6af9a0605525ddb",
}
EXPECTED_QUARANTINE = {
    "voice/livekit_worker.py": "ce883d3d3e48a497379a65c4aed34f091aa6374807fc6d29f9f16c2a035de603",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def read_exact_source(repo: Path, revision: str) -> dict[str, tuple[bytes, str, str]]:
    if git(repo, "rev-parse", revision).decode().strip() != revision:
        raise ValueError("source revision mismatch")
    result = {}
    for line in git(repo, "ls-tree", "-r", revision, ROOT).decode().splitlines():
        head, path = line.split("\t", 1)
        mode, kind, blob = head.split()
        if mode not in {"100644", "100755"} or kind != "blob" or not path.startswith(ROOT + "/"):
            raise ValueError("unsupported source type")
        rel = path[len(ROOT) + 1:]
        validate_path(rel)
        data = git(repo, "cat-file", "blob", blob)
        if hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != blob or rel in result:
            raise ValueError("source blob mismatch or duplicate")
        result[rel] = (data, mode, blob)
    return result


def validate_path(name: str) -> None:
    path = PurePosixPath(name)
    if not name or path.is_absolute() or "\\" in name or any(x in {"", ".", ".."} for x in name.split("/")):
        raise ValueError("invalid archive path")


def pack(target: Path, name: str, revision: str, source: dict) -> dict:
    archive = target / (name + ".zip")
    rows = {}
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path, (data, mode, blob) in sorted(source.items()):
            validate_path(path)
            info = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = int(mode, 8) << 16
            z.writestr(info, data)
            rows[path] = {"sha256": digest(data), "bytes": len(data), "git_mode": mode, "git_blob_sha1": blob}
    record = {"archive": archive.name, "source_revision": revision,
              "archive_sha256": digest(archive.read_bytes()), "files": rows}
    checked_archive(target, record)
    return record


def checked_archive(root: Path, record: dict) -> dict[str, bytes]:
    name = record["archive"]
    validate_path(name)
    if "/" in name:
        raise ValueError("archive must be a direct child")
    archive = root / name
    if archive.is_symlink() or digest(archive.read_bytes()) != record["archive_sha256"]:
        raise ValueError("archive digest mismatch")
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(record["files"]) or z.testzip() is not None:
            raise ValueError("archive inventory mismatch")
        result = {}
        for name in names:
            validate_path(name)
            row, info = record["files"][name], z.getinfo(name)
            if info.is_dir() or ((info.external_attr >> 16) & 0o170000) != 0o100000:
                raise ValueError("archive entry not a regular file")
            if info.file_size != row["bytes"]:
                raise ValueError("archive size mismatch")
            data = z.read(name)
            if digest(data) != row["sha256"] or hashlib.sha1(
                b"blob " + str(len(data)).encode() + b"\0" + data
            ).hexdigest() != row["git_blob_sha1"]:
                raise ValueError("archive entry digest mismatch")
            result[name] = data
        return result


def verify_separation(api: dict[str, bytes], worker: dict[str, bytes], expected_worker: dict[str, str]) -> None:
    if set(api) & WORKER_ONLY or set(api) & set(worker):
        raise ValueError("API would overwrite worker-owned source")
    if set(worker) != set(expected_worker) or not set(worker) <= WORKER_ONLY:
        raise ValueError("worker inventory mismatch")
    if {name: digest(data) for name, data in worker.items()} != expected_worker:
        raise ValueError("worker preimage mismatch")


def preserve_worker_snapshot(active_worker: dict[str, bytes], desired_worker: dict[str, str]) -> None:
    """Pure preflight predicate: never treats absent, stale or extra files as a match."""
    if set(active_worker) != set(desired_worker) or {
        path: digest(data) for path, data in active_worker.items()
    } != desired_worker:
        raise ValueError("active worker identity unverified; stop API replacement")


def build(api_repo: Path, worker_repo: Path, target: Path) -> dict:
    # Reuse the sealed UI only when the complete Git tree is exactly
    # unchanged, not merely because no UI change was intended.
    ui_tree = git(api_repo, "rev-parse", API_CANDIDATE + ":FRIDAY/ui").decode().strip()
    if ui_tree != git(api_repo, "rev-parse", UI_SOURCE_REVISION + ":FRIDAY/ui").decode().strip():
        raise ValueError("UI source changed; rebuild the reviewed export")
    target.mkdir(parents=True, exist_ok=False)
    apis, workers = {}, {}
    for label, revision in (("candidate", API_CANDIDATE), ("rollback", API_ROLLBACK)):
        source = read_exact_source(api_repo, revision)
        # Never place worker-only files in either API package. The signed
        # owner_session module is shared API code, not a worker executable.
        apis[label] = pack(target, f"api-{label}", revision,
                           {p: row for p, row in source.items() if p not in WORKER_ONLY})
    for label, revision in (("candidate", WORKER_CANDIDATE), ("rollback", WORKER_ROLLBACK)):
        source = read_exact_source(worker_repo, revision)
        workers[label] = pack(target, f"worker-{label}", revision,
                              {p: row for p, row in source.items() if p in WORKER_ONLY})
    api_data = {label: checked_archive(target, record) for label, record in apis.items()}
    worker_data = {label: checked_archive(target, record) for label, record in workers.items()}
    expected_memora_client = {
        "candidate": "041cca5d54cb8e9443783eafa39b1560b6ee5565cfabdcdf960bbb4f0b286d26",
        "rollback": "4f5d89b6e5e25816983376da2aef5f718e2b3def1bbf402aa91724419e780613",
    }
    for label, expected in expected_memora_client.items():
        if digest(api_data[label]["memory/memora_client.py"]) != expected:
            raise ValueError("Memora interaction receipt source preimage mismatch")
    if SHARED_OWNER_PROOF not in api_data["candidate"] or SHARED_OWNER_PROOF in workers["candidate"]:
        raise ValueError("shared owner-proof module packaged incorrectly")
    for api_label, api in api_data.items():
        for worker_label, worker in worker_data.items():
            expected = EXPECTED_WORKER if worker_label == "candidate" else EXPECTED_QUARANTINE
            verify_separation(api, worker, expected)
            preserve_worker_snapshot(worker, expected)
    plan = {
        "schema": "friday-worker-separated-release-review/v1",
        "api": apis, "worker": workers,
        "worker_only_paths": sorted(WORKER_ONLY),
        "signed_voice_issuance_required_value": "0",
        "signed_reader_worker_included": False,
        "signed_reader_activation_authorized": False,
        "futuris_owner_read_requires_explicit_dedicated_client_credential": True,
        "futuris_live_owner_credential_provisioning_verified": False,
        "intelx_causal_omission_contract": {"consumer_accepts_partial": True, "producer_review_revision": "be4a50d2f811b073de8d777bc6095144c2626e90", "producer_live_verified": False},
        "memora_interaction_receipt_safety": {
            "candidate_client_sha256": expected_memora_client["candidate"],
            "rollback_client_sha256": expected_memora_client["rollback"],
            "ambiguous_or_denied_remote_write_not_replayed": True,
            "capture_requires_accepted_scoped_episodic_receipt": True,
            "producer_live_verified": False,
        },
        "contact_timeout_scope": {"whole_turn_contact_only": True, "action_outcome_unknown_preserved_for_composites": True, "history_persistence_live_latency_verified": False},
        "futuris_ambiguous_resolution": {"consumer_preserves_only_partial_forecast": True, "ambiguous_numeric_or_event_ground_truth_withheld": True, "producer_live_verified": False},
        "futuris_partial_resolution": {"consumer_withholds_full_confirmation": True, "stored_forecast_preserved": True, "target_rule_producer_review_revision": "43a426930c01c0d1897f19200e2543969f3742e1", "producer_live_verified": False},
        "futuris_horizon_lifecycle": {"consumer_enforced": True, "receipt_boundary_classified": True, "legacy_fallback_historical_only": True, "producer_review_revision": "3a656e92c3ba0f69d356a9a885afad1d658bab6d", "producer_live_verified": False},
        "futuris_horizon_expiry_consistency": {"consumer_enforced": True, "producer_review_revision": "0af9a8a6d6fd67ab23a127bed11f9cc82fc89f7f", "producer_live_verified": False},
        "forge_stored_summary_required": {"path": "/api/v1/tasks/stored-summary", "producer_review_revision": "bdf871675b71bfc57a8790b4486e6d8d774bdc42", "dedicated_credential": "FORGE_API_KEY", "verified_live": False, "legacy_fallback_allowed": False},
        "worker_install_requires_independently_verified_maintenance_or_drain": True,
        "worker_current_service_revision_unverified_by_this_job": True,
        "api_replacement_requires_worker_snapshot_preserved_byte_for_byte": True,
        "candidate_worker_hashes": EXPECTED_WORKER,
        "quarantine_worker_hashes": EXPECTED_QUARANTINE,
        "reviewed_ui": {"source_revision": UI_SOURCE_REVISION, "git_tree_sha1": ui_tree, "run_id": 51501430899,
                        "artifact_id": 17732214411,
                        "outer_sha256": "2e97459ec9feadc1f3d52388b98882d30c807d24cb7c590daf3e24aeb53fe48d"},
        "limitations": [
            "No production contact; active calls and exact live service roots still require independent verification.",
            "Do not extract the API archive over the live worker or use it as a complete directory replacement.",
            "Stage API separately or reconstruct the worker subset from an independently verified active snapshot; compare before and after.",
            "Worker rollback removes local_drain only if its exact candidate hash matches, and restores the quarantined worker, never e4 worker.",
            "Signed owner reads remain disabled; the quarantine/drain worker has no owner_voice_reader or current-call voice end tool.",
            "Forge metadata requires the reviewed producer endpoint and matching dedicated credential before owner acceptance; no legacy task-list fallback or live session evidence is claimed.",
            "A previously reviewed UI export is referenced by exact artifact and digest; verify download before deploying.",
        ],
    }
    (target / "release-plan.json").write_text(json.dumps(plan, indent=2, sort_keys=True))
    print("Exact API candidate/rollback file counts", {k: len(v["files"]) for k, v in apis.items()})
    print("Exact worker candidate/rollback file counts", {k: len(v["files"]) for k, v in workers.items()})
    print("Archive digests", json.dumps({k: v["archive_sha256"] for k, v in [
        ("api_candidate", apis["candidate"]), ("api_rollback", apis["rollback"]),
        ("worker_candidate", workers["candidate"]), ("worker_rollback", workers["rollback"]),
    ]}, sort_keys=True))
    return plan


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: release_worker_separation.py API_REPO WORKER_REPO NEW_ARTIFACT_DIRECTORY")
    build(*(Path(arg) for arg in sys.argv[1:]))
