"""UTP-095: isolated, synthetic-demo state snapshot/restore (no venue or prod I/O).

Only four named measurement fixtures are archived. The caller must create the
explicit synthetic marker in a disposable fixture directory. No archive paths
are extracted directly; validate the full roster and digests before staging.
This is not a production backup or a trading/recovery activation tool.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

FILES = ("equity_snapshots.jsonl", "fill_ledger.jsonl",
         "forward_scorecard.json", "position_tags.jsonl")
MARKER = ".stratex-synthetic-demo-fixture"
MARKER_BYTES = b"synthetic-demo-only-v1\n"
MAX_FILE = 16 * 1024 * 1024
MANIFEST = "manifest.json"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _safe_fixture(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("fixture directory required")
    # Reject production-like directories (even with an accidental marker).
    root = root.resolve(strict=True)
    if any(p in {"friday_universe", ".git"} for p in root.parts):
        raise ValueError("fixture directory must be outside the deployed checkout")
    marker = root / MARKER
    if marker.is_symlink() or not marker.is_file() or marker.read_bytes() != MARKER_BYTES:
        raise ValueError("synthetic demo fixture marker required")
    return root


def _json_record(data):
    obj = json.loads(data)
    if not isinstance(obj, dict):
        raise ValueError("record must be an object")
    return obj


def _latest(records):
    times = []
    for row in records:
        for k in ("recorded_at", "timestamp", "generated_at", "as_of"):
            value = row.get(k)
            if not isinstance(value, str):
                continue
            try:
                stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
                if stamp.tzinfo is not None:
                    times.append(stamp.astimezone(timezone.utc))
            except ValueError:
                pass
    return max(times).isoformat() if times else None


def _entry(name, data):
    if len(data) > MAX_FILE:
        raise ValueError("fixture file too large")
    records = ([_json_record(line) for line in data.splitlines() if line.strip()]
               if name.endswith(".jsonl") else [_json_record(data)])
    return {"name": name, "bytes": len(data), "sha256": _sha(data),
            "records": len(records), "latest_observed_at": _latest(records)}


def _read_fixture(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_FILE:
        raise ValueError("missing or unsafe fixture file: " + path.name)
    return path.read_bytes()


def create(source, archive):
    source = _safe_fixture(source)
    blobs = {name: _read_fixture(source / name) for name in FILES}
    manifest = {"schema": "stratex.synthetic_demo_snapshot.v1",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "files": [_entry(name, blobs[name]) for name in FILES]}
    # The archive must not overwrite an existing file, even on retry.
    fd, tmp = tempfile.mkstemp(dir=archive.parent, prefix=".snapshot-")
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_STORED) as z:
            for name, data in blobs.items():
                z.writestr(name, data)
            z.writestr(MANIFEST, json.dumps(manifest, sort_keys=True))
        validate(Path(tmp))
        os.link(tmp, archive)
    finally:
        os.unlink(tmp)
    return manifest


def validate(archive):
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        if len(infos) != len(FILES)+1 or {i.filename for i in infos} != set(FILES) | {MANIFEST}:
            raise ValueError("archive roster mismatch")
        for info in infos:
            mode = (info.external_attr >> 16) & 0o170000
            if info.is_dir() or mode not in (0, stat.S_IFREG) or info.flag_bits & 1:
                raise ValueError("unsafe archive member")
            if info.file_size > (65536 if info.filename == MANIFEST else MAX_FILE):
                raise ValueError("archive member too large")
        manifest = _json_record(z.read(MANIFEST))
        if set(manifest) != {"schema", "created_at", "files"} or manifest["schema"] != "stratex.synthetic_demo_snapshot.v1":
            raise ValueError("invalid manifest schema")
        stamp = datetime.fromisoformat(manifest["created_at"])
        if stamp.tzinfo is None:
            raise ValueError("invalid creation timestamp")
        blobs = {name: z.read(name) for name in FILES}
        if manifest["files"] != [_entry(name, blobs[name]) for name in FILES]:
            raise ValueError("manifest digest, roster or observation mismatch")
    return manifest, blobs


def restore(archive, destination):
    manifest, blobs = validate(archive)
    # A new directory only. No writes before full archive validation;
    # reserve the final name atomically, and only remove our own staging on failure.
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".restore-") as scratch:
        staged = Path(scratch)
        for name, data in blobs.items():
            (staged / name).write_bytes(data)
        if [_entry(name, _read_fixture(staged / name)) for name in FILES] != manifest["files"]:
            raise ValueError("staged read-back mismatch")
        (staged / MARKER).write_bytes(MARKER_BYTES)
        # Reserve final name without replacing existing content and publish
        # a complete directory with an atomic rename on this filesystem.
        destination.mkdir()
        try:
            os.replace(staged, destination)
        except BaseException:
            destination.rmdir()
            raise
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("create", "verify", "restore"):
        p = actions.add_parser(action)
        if action == "create":
            p.add_argument("source", type=Path)
        p.add_argument("archive", type=Path)
        if action == "restore":
            p.add_argument("destination", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "create":
            manifest = create(args.source, args.archive)
        elif args.action == "verify":
            manifest, _ = validate(args.archive)
        else:
            manifest = restore(args.archive, args.destination)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, zipfile.BadZipFile) as exc:
        parser.exit(2, "fixture snapshot rejected: " + type(exc).__name__ + "\n")
    print(json.dumps(manifest, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
