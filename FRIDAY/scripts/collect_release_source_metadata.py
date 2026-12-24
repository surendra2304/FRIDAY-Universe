"""Review-only metadata collector. Never transfer source bytes or authenticate a receipt.

Run against an independently authorized local source root only. A pinned path
allowlist must be reviewed from the actual intended code-only inventory first.
This module does not contact a remote service, inspect process env/argv,
enumerate room names, read audio, open credentials, create a rollback archive
or authorize any operation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from review_live_release_evidence import (
    GateBlocked, _fresh, _hex, _id, _inventory_digest, _require, _time, _unique_object,
)
from release_worker_separation import WORKER_ONLY, digest, validate_path

SOURCE_SUFFIXES = frozenset({".py", ".js", ".html", ".css", ".md"})
IMMUTABLE_SUFFIXES = frozenset({".json", ".wav"})
MAX_FILE_BYTES = 16_000_000
MAX_TOTAL_BYTES = 80_000_000
MAX_PATHS = 3000
FLAGS_DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
FLAGS_FILE = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


def approved_paths(raw, expected_sha256):
    _require(_hex(expected_sha256) and digest(raw) == expected_sha256, "reviewed allowlist digest mismatch")
    value = json.loads(raw, object_pairs_hook=_unique_object)
    _require(isinstance(value, dict) and set(value) == {"schema", "paths"}
             and value["schema"] == "friday-reviewed-code-paths/v1", "invalid reviewed allowlist schema")
    entries = value["paths"]
    _require(isinstance(entries, dict) and 1 <= len(entries) <= MAX_PATHS, "invalid allowlist count")
    dirs = {""}
    for path, record in entries.items():
        validate_path(path)
        parts = PurePosixPath(path).parts
        _require(len(parts) <= 24 and len(path) <= 512
                 and all(not x.startswith(".") and x != "__pycache__" and re.fullmatch(r"[A-Za-z0-9_.-]+",x) for x in parts),
                 "hidden/cache path excluded")
        _require(isinstance(record, dict) and set(record) == {"kind", "git_mode", "immutable_sha256"},
                 "invalid reviewed path metadata")
        _require(record["git_mode"] in ("100644", "100755"), "unsupported reviewed code mode")
        suffix = PurePosixPath(path).suffix
        if record["kind"] == "immutable_asset":
            _require(suffix in IMMUTABLE_SUFFIXES and _hex(record["immutable_sha256"]),
                     "immutable asset must be explicitly pinned")
        else:
            _require(record["kind"] == "source" and suffix in SOURCE_SUFFIXES
                     and record["immutable_sha256"] is None, "non-code path excluded")
        dirs.update("/".join(parts[:i]) for i in range(1,len(parts)))
    return entries, dirs


def _open_root(path):
    """No symlinks in any component, including ancestors of local root."""
    path = Path(path)
    _require(path.is_absolute() and ".." not in path.parts and path != Path("/"),
             "source root must be a non-root absolute path")
    fd = os.open("/", FLAGS_DIR)
    try:
        for part in path.parts[1:]:
            nxt = os.open(part, FLAGS_DIR, dir_fd=fd)
            os.close(fd)
            fd = nxt
        return fd
    except BaseException:
        os.close(fd)
        raise


def _identity(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_nlink)


def _hash_file(parent_fd, name, entry, observed):
    # Reject special/hard-linked files before opening. O_NOFOLLOW and O_NONBLOCK
    # make replacement by symlink/FIFO fail closed during the race.
    _require(stat.S_ISREG(observed.st_mode) and observed.st_nlink == 1
             and 0 <= observed.st_size <= MAX_FILE_BYTES, "nonregular or oversized reviewed file")
    mode = {0o644:"100644", 0o755:"100755"}.get(stat.S_IMODE(observed.st_mode))
    _require(mode == entry["git_mode"], "reviewed file mode mismatch")
    fd = os.open(name, FLAGS_FILE, dir_fd=parent_fd)
    try:
        before = os.fstat(fd)
        _require(_identity(before) == _identity(observed), "reviewed file changed before hashing")
        sha = hashlib.sha256()
        git_sha = hashlib.sha1(b"blob " + str(before.st_size).encode() + b"\0")
        total = 0
        while True:
            chunk = os.read(fd, min(65536, MAX_FILE_BYTES+1-total))
            if not chunk:
                break
            total += len(chunk)
            _require(total <= MAX_FILE_BYTES, "reviewed file exceeded bound during hashing")
            sha.update(chunk)
            git_sha.update(chunk)
        after = os.fstat(fd)
        linked = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        _require(_identity(after) == _identity(linked) == _identity(before)
                 and total == before.st_size, "reviewed file changed while hashing")
        value = sha.hexdigest()
        if entry["kind"] == "immutable_asset":
            _require(value == entry["immutable_sha256"], "immutable static asset drift; do not capture")
        return {"sha256":value,"bytes":total,"git_mode":mode,"git_blob_sha1":git_sha.hexdigest()}
    finally:
        os.close(fd)


def sample(root, entries, dirs):
    fd = _open_root(root)
    records = {}
    size = 0
    count = 0
    def visit(dir_fd, prefix):
        nonlocal size,count
        # Scandir is metadata only. Never print names of unreviewed entries.
        with os.scandir(dir_fd) as listing:
            for item in listing:
                count += 1
                _require(count <= MAX_PATHS * 3, "source directory entry bound exceeded")
                name = item.name
                rel = f"{prefix}/{name}" if prefix else name
                observed = item.stat(follow_symlinks=False)
                if name == "__pycache__" and stat.S_ISDIR(observed.st_mode):
                    # Never traverse runtime-generated bytecode cache.
                    continue
                if rel in dirs:
                    _require(stat.S_ISDIR(observed.st_mode), "reviewed directory is not regular")
                    child = os.open(name, FLAGS_DIR, dir_fd=dir_fd)
                    try:
                        _require((os.fstat(child).st_dev,os.fstat(child).st_ino)==(observed.st_dev,observed.st_ino),
                                 "reviewed directory changed")
                        visit(child,rel)
                        linked=os.stat(name,dir_fd=dir_fd,follow_symlinks=False)
                        _require((linked.st_dev,linked.st_ino)==(observed.st_dev,observed.st_ino),
                                 "reviewed directory changed during traversal")
                    finally:
                        os.close(child)
                elif rel in entries:
                    size += observed.st_size
                    _require(size <= MAX_TOTAL_BYTES, "reviewed source byte bound exceeded")
                    records[rel] = _hash_file(dir_fd,name,entries[rel],observed)
                else:
                    raise GateBlocked("unexpected unreviewed path; no unreviewed content opened")
    try:
        visit(fd,"")
    finally:
        os.close(fd)
    _require(set(records) == set(entries), "reviewed source inventory missing paths")
    api={path:row for path,row in records.items() if path not in WORKER_ONLY}
    worker={path:row for path,row in records.items() if path in WORKER_ONLY}
    _require(bool(api) and bool(worker), "API or worker source inventory missing")
    return {"api":api,"worker":worker}


def collect_metadata(root, raw_allowlist, allowlist_digest):
    entries, dirs = approved_paths(raw_allowlist, allowlist_digest)
    first = sample(root, entries, dirs)
    second = sample(root, entries, dirs)
    _require(first == second, "source changed between independent samples")
    inventory_hash = _inventory_digest(second["api"],second["worker"])
    return {
        "schema":"friday-code-metadata-sample/v1", "observed_at":datetime.now(timezone.utc).isoformat(),
        "reviewed_allowlist_sha256":allowlist_digest, "inventory":second,
        "repeat_inventory_sha256":inventory_hash, "complete_inventory":True,
        "code_only_reviewed_allowlist":True,
        # A digest is not a content safety audit or running-process identity.
        "secret_exclusion_reviewed":False, "raw_contents_in_receipt":False,
        "running_process_import_identity_verified":False, "rollback_artifact_created":False,
        "operation_authorized":False,
    }


def normalize_room_metadata(aggregate, maintenance, *, now=None):
    """Format a trusted operator's aggregate counts, never manufacture or fetch zero.

    Existing /api/voice/diagnostics, heartbeat, process or log counts must not
    be substituted. Authority, scope and receipt authenticity require external
    human verification; this adapter only enforces the metadata boundary.
    """
    now = datetime.now(timezone.utc) if now is None else _time(now.isoformat())
    expected = {"schema","receipt_id","observer","observed_at","source","scope",
                "worker_pid","worker_started_at","active_rooms","complete_scope","audio_accessed"}
    _require(isinstance(aggregate,dict) and set(aggregate)==expected
             and aggregate["schema"]=="operator-room-count/v1"
             and aggregate["source"]=="authoritative_room_service_aggregate"
             and aggregate["scope"]=="all_friday_voice_rooms",
             "authoritative aggregate room metadata not supplied")
    _require(isinstance(maintenance,dict) and maintenance.get("basis") in
             ("verified_local_sdk_drain","independent_external_admission_maintenance")
             and maintenance.get("admission_closed") is True and maintenance.get("uncertain") is False
             and all(type(maintenance.get(k)) is int and maintenance[k]==0 for k in ("pending_jobs","active_jobs")),
             "independently closed admission with no pending/active jobs not established")
    stopped=_fresh(maintenance.get("observed_at"),now,15)
    seen=_fresh(aggregate["observed_at"],now,15)
    _require(stopped<=seen and type(aggregate["worker_pid"]) is int
             and type(maintenance.get("worker_pid")) is int and aggregate["worker_pid"]>0
             and aggregate["worker_pid"]==maintenance["worker_pid"]
             and _time(aggregate["worker_started_at"])==_time(maintenance.get("worker_started_at"))<=now,
             "room observation not bound to current worker generation after admission closure")
    _require(_id(aggregate["observer"]) and _id(maintenance.get("observer")) and aggregate["observer"]!=maintenance["observer"]
             and _id(aggregate["receipt_id"]) and _id(maintenance.get("receipt_id"))
             and aggregate["receipt_id"]!=maintenance["receipt_id"]
             and type(aggregate["active_rooms"]) is int and aggregate["active_rooms"]>=0
             and aggregate["complete_scope"] is True and aggregate["audio_accessed"] is False,
             "independent complete room-count-only receipt unavailable")
    return {"receipt_id":aggregate["receipt_id"],"observer":aggregate["observer"],"observed_at":seen.isoformat(),
            "basis":"independent_authoritative_room_metadata","worker_pid":aggregate["worker_pid"],
            "worker_started_at":_time(aggregate["worker_started_at"]).isoformat(),
            "admission_closed":True,"active_rooms":aggregate["active_rooms"],
            "complete_scope":True,"audio_accessed":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_root",type=Path)
    p.add_argument("reviewed_allowlist",type=Path)
    p.add_argument("--allowlist-sha256",required=True)
    args=p.parse_args()
    try:
        # The allowlist itself is an independently reviewed metadata file,
        # bounded and regular. No arbitrary content from the inspected root.
        path=args.reviewed_allowlist
        _require(path.is_file() and not path.is_symlink() and path.stat().st_size<=2_000_000,
                 "reviewed allowlist must be a bounded regular local file")
        result=collect_metadata(args.source_root,path.read_bytes(),args.allowlist_sha256)
    except GateBlocked as exc:
        print(json.dumps({"status":"blocked","reason":str(exc),"operation_authorized":False}))
        return 1
    except (ValueError,TypeError,OSError,KeyError,UnicodeError):
        print(json.dumps({"status":"blocked","reason":"source metadata read failed","operation_authorized":False}))
        return 1
    print(json.dumps(result,sort_keys=True))
    return 0


if __name__=="__main__":
    sys.exit(main())
