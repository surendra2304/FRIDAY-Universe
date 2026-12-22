"""UTP-103: read-only writer audit for frozen synthetic demo exports.

CLI consumes a dedicated manifest naming synthetic fixtures, never a default
ledger or environment path. It reports lineage, not active service ownership
or verified trading results. No ledger changes, venue calls or orders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "stratex.synthetic_demo_writer_audit.v1"
MAX_FILE = 16 * 1024 * 1024
IDENT = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")
FILE = re.compile(r"[A-Za-z0-9_-]+\.jsonl\Z")


def identity(value):
    return isinstance(value, str) and bool(IDENT.fullmatch(value))


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp required")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)


def read_frozen(path, limit):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError("unsafe fixture path")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("fixture exceeds size limit")
    return data


def audit(manifest_path):
    # Explicit fixture only; don't accept a deployed checkout or symlink.
    if manifest_path.is_symlink():
        raise ValueError("symlink manifest")
    path = manifest_path.resolve(strict=True)
    if "friday_universe" in path.parts:
        raise ValueError("production tree is outside this fixture command")
    manifest = json.loads(read_frozen(path, 65536))
    if (not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA
            or manifest.get("synthetic_fixture") is not True
            or manifest.get("mode") != "DEMO"
            or not identity(manifest.get("expected_writer"))):
        raise ValueError("explicit synthetic demo manifest required")
    writer = manifest["expected_writer"]
    start, end = timestamp(manifest["handoff_at"]), timestamp(manifest["end_at"])
    if start >= end:
        raise ValueError("invalid half-open observation window")
    sources = manifest.get("exports")
    if not isinstance(sources, list) or not 1 <= len(sources) <= 8:
        raise ValueError("explicit export roster required")
    names = set()
    receipts = []
    grouped = {}
    unknown = []
    outside = 0
    for source in sources:
        if not isinstance(source, dict):
            raise ValueError("invalid source")
        name, source_writer, digest = source.get("file"), source.get("writer_id"), source.get("sha256")
        if (not isinstance(name, str) or not FILE.fullmatch(name) or name in names
                or not identity(source_writer) or not isinstance(digest, str)
                or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise ValueError("invalid or duplicate source metadata")
        names.add(name)
        frozen = read_frozen(path.parent / name, MAX_FILE)
        if hashlib.sha256(frozen).hexdigest() != digest:
            raise ValueError("source digest mismatch")
        receipts.append({"file": name, "sha256": digest, "writer_id": source_writer})
        for number, line in enumerate(frozen.splitlines(), 1):
            if not line.strip():
                continue
            locator = {"file": name, "line": number}
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError("row is not an object")
                # A live-labelled or unspecified mode is never accepted.
                if row.get("mode") != "DEMO" or row.get("synthetic_fixture") is not True:
                    raise ValueError("row is not synthetic demo")
                when = timestamp(row["recorded_at"])
            except (ValueError, KeyError, TypeError, UnicodeError, OverflowError):
                unknown.append({**locator, "reason": "invalid_demo_row_or_time"})
                continue
            if not start <= when < end:
                outside += 1
                continue
            event, observed_writer = row.get("event_id"), row.get("writer_id")
            if not identity(event):
                unknown.append({**locator, "reason": "unknown_event_identity"})
                continue
            # Group unknown writer events too, so their valid duplicate cannot
            # appear verified. Do not include arbitrary row payloads.
            observed = observed_writer if identity(observed_writer) else None
            grouped.setdefault(event, []).append({
                **locator, "source_writer": source_writer, "writer_id": observed,
                "row_sha256": hashlib.sha256(json.dumps(row, sort_keys=True,
                    separators=(",", ":")).encode()).hexdigest(),
            })
    conflicts, accepted, replays = [], [], []
    for event, group in sorted(grouped.items()):
        writers = {x["writer_id"] for x in group}
        if None in writers:
            unknown.append({"event_id": event, "reason": "unknown_writer",
                            "observations": group})
        if any(x["writer_id"] is not None and
               (x["writer_id"] != writer or x["writer_id"] != x["source_writer"])
               for x in group) or any(x["source_writer"] != writer for x in group):
            conflicts.append({"event_id": event, "reason": "unexpected_or_conflicting_writer",
                              "observations": group})
        elif None not in writers and len({x["row_sha256"] for x in group}) != 1:
            conflicts.append({"event_id": event, "reason": "conflicting_event_content",
                              "observations": group})
        elif None not in writers:
            accepted.append(event)
            if len(group) > 1:
                replays.append({"event_id": event, "copies": len(group)})
    # An empty window proves no writer only, not ownership continuity.
    status = ("CONFLICT" if conflicts else "UNVERIFIED" if unknown or not accepted
              else "VERIFIED_FIXTURE")
    return {"schema": SCHEMA, "status": status, "synthetic_fixture": True,
            "expected_writer": writer, "handoff_at": start.isoformat(), "end_at": end.isoformat(),
            "source_receipts": sorted(receipts, key=lambda r: r["file"]),
            "outside_window_rows": outside, "unique_verified_events": accepted,
            "replays": replays, "conflicts": conflicts, "unverified": unknown,
            "live_ownership_verified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)
    try:
        result = audit(args.manifest)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, OverflowError):
        print(json.dumps({"status": "REJECTED_FIXTURE", "live_ownership_verified": False}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "VERIFIED_FIXTURE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
