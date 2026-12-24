"""Offline review gate for independently collected code-only release evidence.

No collection from a running server, command execution, admission control, secret
reading, restart, health probe or deployment. The caller must authenticate and
pin the evidence and release plan digests out of band. Passing is only a
structural review result; the operator must still verify current authority.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from release_worker_separation import WORKER_ONLY, checked_archive, digest, validate_path, verify_separation

HEX = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[A-Za-z0-9_.:-]{1,96}")
FIELDS = {"sha256", "bytes", "git_mode", "git_blob_sha1"}
ROOT = "FRIDAY/src/friday"


class GateBlocked(ValueError):
    pass


def _require(condition, reason):
    if not condition:
        raise GateBlocked(reason)


def _exact(row, keys, reason):
    _require(isinstance(row, dict) and set(row) == set(keys), reason)


def _id(value):
    return isinstance(value, str) and bool(ID.fullmatch(value))


def _hex(value):
    return isinstance(value, str) and bool(HEX.fullmatch(value))


def _time(value):
    _require(isinstance(value, str), "missing UTC-aware receipt time")
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError, OverflowError):
        raise GateBlocked("invalid receipt time") from None
    _require(stamp.tzinfo is not None and stamp.utcoffset() is not None, "receipt timezone unspecified")
    return stamp.astimezone(timezone.utc)


def _fresh(value, now, max_seconds):
    stamp = _time(value)
    _require(0 <= (now - stamp).total_seconds() <= max_seconds, "stale or future receipt")
    return stamp


def _inventory_digest(api, worker):
    return digest(json.dumps({"api": api, "worker": worker}, sort_keys=True, separators=(",", ":")).encode())


def _inventory(plan, live, *, label):
    _exact(live, {"api", "worker"}, "unexpected source inventory scope")
    for family in ("api", "worker"):
        observed = live[family]
        expected = plan[family][label]["files"]
        _require(isinstance(observed, dict) and set(observed) == set(expected),
                 f"{family} inventory missing/extra paths; exact code-only preimage not established")
        _require(bool(observed), f"{family} inventory empty")
        for path, entry in observed.items():
            validate_path(path)
            _require((path in WORKER_ONLY) == (family == "worker"), "worker/API inventory overlap")
            # Exact reviewed tracked allowlist: no new files, credentials, dumps,
            # caches or recordings. Reviewed static assets are hash-only records.
            _exact(entry, FIELDS, "non-metadata inventory record")
            _require(type(entry["bytes"]) is int and entry["bytes"] >= 0
                     and entry["git_mode"] in ("100644", "100755")
                     and _hex(entry["sha256"])
                     and isinstance(entry["git_blob_sha1"], str)
                     and bool(re.fullmatch(r"[0-9a-f]{40}", entry["git_blob_sha1"])),
                     "invalid code inventory record")
            _require(entry == expected[path], f"{family} exact {label} bytes/mode mismatch")
    return _inventory_digest(live["api"], live["worker"])


def _process(row, now):
    _exact(row, {"pid", "started_at", "unit", "source_root", "entrypoint_verified"}, "invalid process metadata")
    _require(type(row["pid"]) is int and row["pid"] > 0 and _time(row["started_at"]) <= now,
             "process generation not established")
    _require(row["source_root"] == ROOT and row["entrypoint_verified"] is True,
             "actual process import root/entrypoint not independently verified")


def evaluate(plan, evidence, *, plan_digest, expected_evidence_digest, evidence_digest, now=None):
    """Return a review result, never authority to operate the service."""
    now = datetime.now(timezone.utc) if now is None else _time(now.isoformat())
    _require(_hex(plan_digest) and _hex(expected_evidence_digest) and expected_evidence_digest == evidence_digest,
             "independently pinned evidence digest missing or mismatched")
    _require(plan.get("schema") == "friday-worker-separated-release-review/v1"
             and plan.get("signed_voice_issuance_required_value") == "0"
             and plan.get("signed_reader_activation_authorized") is False
             and plan.get("worker_install_requires_independently_verified_maintenance_or_drain") is True,
             "release safety flags missing")
    _exact(evidence, {"schema", "phase", "plan_sha256", "snapshot", "approval", "maintenance",
                      "room_observation", "health"}, "unexpected evidence schema or private fields")
    _require(evidence["schema"] == "friday-live-release-evidence/v1" and evidence["plan_sha256"] == plan_digest,
             "evidence is not bound to the sealed release")
    phase = evidence["phase"]
    _require(phase in ("pre", "post"), "unknown review phase")
    snapshot = evidence["snapshot"]
    _exact(snapshot, {"observed_at", "observer", "inventory", "repeat_inventory_sha256", "complete_inventory",
                      "code_only_reviewed_allowlist", "secret_exclusion_reviewed", "raw_contents_in_receipt",
                      "api_process", "worker_process", "ui_action", "ui_before_sha256", "ui_current_sha256"},
           "invalid code-only snapshot metadata")
    sampled = _fresh(snapshot["observed_at"], now, 120)
    _require(_id(snapshot["observer"]) and snapshot["complete_inventory"] is True
             and snapshot["code_only_reviewed_allowlist"] is True and snapshot["secret_exclusion_reviewed"] is True
             and snapshot["raw_contents_in_receipt"] is False, "code-only inventory/secret exclusion unverified")
    # A different reviewed UI deployment requires a separate plan and rollback.
    _require(snapshot["ui_action"] == "preserve" and _hex(snapshot["ui_before_sha256"])
             and snapshot["ui_current_sha256"] == snapshot["ui_before_sha256"], "UI not proven preserved")
    for unit, name in (("api_process", "FRIDAY.service"), ("worker_process", "FRIDAY-Voice.service")):
        _process(snapshot[unit], now)
        _require(snapshot[unit]["unit"] == name, "service unit identity mismatch")
    _require(snapshot["api_process"]["pid"] != snapshot["worker_process"]["pid"], "service identities overlap")
    inventory = _inventory(plan, snapshot["inventory"], label="rollback" if phase == "pre" else "candidate")
    _require(snapshot["repeat_inventory_sha256"] == inventory, "repeat inventory changed")

    approval = evidence["approval"]
    _exact(approval, {"receipt_id", "approved", "authority", "scope", "plan_sha256", "window_start", "window_end"},
           "maintenance approval metadata absent")
    start, end = _time(approval["window_start"]), _time(approval["window_end"])
    _require(_id(approval["receipt_id"]) and _id(approval["authority"]) and approval["approved"] is True
             and approval["scope"] == "voice_release_maintenance" and approval["plan_sha256"] == plan_digest
             and start <= sampled <= now <= end and start < end, "approved release maintenance window unavailable")

    maintenance = evidence["maintenance"]
    _exact(maintenance, {"receipt_id", "observer", "observed_at", "basis", "worker_pid", "worker_started_at",
                         "admission_closed", "pending_jobs", "active_jobs", "uncertain"},
           "maintenance drain receipt metadata absent")
    stopped = _fresh(maintenance["observed_at"], now, 15)
    worker = snapshot["worker_process"]
    _require(_id(maintenance["receipt_id"]) and _id(maintenance["observer"])
             and maintenance["basis"] in ("verified_local_sdk_drain", "independent_external_admission_maintenance")
             and type(maintenance["worker_pid"]) is int and maintenance["worker_pid"] == worker["pid"]
             and _time(maintenance["worker_started_at"]) == _time(worker["started_at"])
             and maintenance["admission_closed"] is True and maintenance["uncertain"] is False
             and all(type(maintenance[k]) is int and maintenance[k] == 0 for k in ("pending_jobs", "active_jobs"))
             and start <= stopped, "current worker admission/drain not independently established")

    room = evidence["room_observation"]
    _exact(room, {"receipt_id", "observer", "observed_at", "basis", "worker_pid", "worker_started_at",
                  "admission_closed", "active_rooms", "complete_scope", "audio_accessed"},
           "independent room observation metadata absent")
    seen = _fresh(room["observed_at"], now, 15)
    _require(_id(room["receipt_id"]) and _id(room["observer"])
             and room["observer"] != maintenance["observer"]
             and len({approval["receipt_id"], maintenance["receipt_id"], room["receipt_id"]}) == 3
             and room["basis"] == "independent_authoritative_room_metadata"
             and type(room["worker_pid"]) is int and room["worker_pid"] == worker["pid"]
             and _time(room["worker_started_at"]) == _time(worker["started_at"])
             and room["admission_closed"] is True and room["complete_scope"] is True
             and type(room["active_rooms"]) is int and room["active_rooms"] == 0
             and room["audio_accessed"] is False and stopped <= seen,
             "fresh independently observed zero-room condition not established")

    health = evidence["health"]
    if phase == "pre":
        _require(health is None, "post-health cannot stand in for preflight")
    else:
        _exact(health, {"observed_at", "basis", "api_pid", "worker_pid", "api_liveness", "worker_liveness",
                        "signed_voice_issuance_enabled", "provider_or_db_probe", "private_audio_accessed"},
               "post-release liveness metadata missing")
        checked = _fresh(health["observed_at"], now, 15)
        _require(checked >= sampled and health["basis"] == "local_metadata_liveness"
                 and type(health["api_pid"]) is int and health["api_pid"] == snapshot["api_process"]["pid"]
                 and type(health["worker_pid"]) is int and health["worker_pid"] == worker["pid"]
                 and health["api_liveness"] == health["worker_liveness"] == "ok"
                 and health["signed_voice_issuance_enabled"] is False
                 and health["provider_or_db_probe"] is False and health["private_audio_accessed"] is False,
                 "post-release liveness or signed-issuance-off evidence invalid")
    return {"status": "structural_checks_passed_human_review_required", "phase": phase,
            "inventory_sha256": inventory, "operation_authorized": False, "functional_acceptance": False}


def check_archives(root, plan):
    checked = {}
    for family in ("api", "worker"):
        for label in ("candidate", "rollback"):
            record = plan[family][label]
            validate_path(record["archive"])
            _require("/" not in record["archive"], "archive must be a direct child")
            archive = root / record["archive"]
            _require(archive.is_file() and not archive.is_symlink(), "archive must be a regular local file")
            checked[family, label] = checked_archive(root, record)
            with zipfile.ZipFile(archive) as z:
                for path, row in record["files"].items():
                    _require(z.getinfo(path).external_attr >> 16 == int(row["git_mode"], 8),
                             "archive mode differs from sealed inventory")
    for api_label in ("candidate", "rollback"):
        for worker_label in ("candidate", "rollback"):
            expected_worker = {path: row["sha256"] for path, row in plan["worker"][worker_label]["files"].items()}
            verify_separation(checked["api", api_label], checked["worker", worker_label], expected_worker)


def _unique_object(pairs):
    obj = {}
    for k, v in pairs:
        _require(k not in obj, "duplicate metadata key")
        obj[k] = v
    return obj


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("artifact_directory", type=Path)
    p.add_argument("evidence_json", type=Path)
    p.add_argument("--plan-sha256", required=True)
    p.add_argument("--evidence-sha256", required=True)
    args = p.parse_args()
    try:
        root = args.artifact_directory
        plan_file = root / "release-plan.json"
        _require(all(p.is_file() and not p.is_symlink() and p.stat().st_size <= 16_000_000
                     for p in (plan_file, args.evidence_json)), "metadata must be bounded regular local files")
        plan_raw, evidence_raw = plan_file.read_bytes(), args.evidence_json.read_bytes()
        _require(digest(plan_raw) == args.plan_sha256, "sealed plan digest mismatch")
        _require(digest(evidence_raw) == args.evidence_sha256, "independent evidence digest mismatch")
        plan, evidence = (json.loads(raw, object_pairs_hook=_unique_object) for raw in (plan_raw, evidence_raw))
        check_archives(root, plan)
        result = evaluate(plan, evidence, plan_digest=args.plan_sha256,
                          expected_evidence_digest=args.evidence_sha256, evidence_digest=digest(evidence_raw))
    except GateBlocked as exc:
        print(json.dumps({"status":"blocked", "operation_authorized":False, "reason":str(exc)}))
        return 1
    except (ValueError, TypeError, KeyError, OSError, zipfile.BadZipFile):
        # Never echo supplied fields, arbitrary paths, or raw document contents.
        print(json.dumps({"status":"blocked", "operation_authorized":False, "reason":"evidence or sealed archive contract failed"}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
