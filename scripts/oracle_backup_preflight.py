#!/usr/bin/env python3
"""Offline gate for a scoped off-host copy of existing fleet logical dumps.

Reads scripts/backup_fleet_databases.py's manifest format, never opens a DB,
never uploads/deletes anything, and never includes env/config snapshots.
A verified scoped export is not a complete database restore or a cloud backup.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import re
from pathlib import Path

GB = 1_000_000_000
SAFE_HEADROOM = 0.8
MAX_REQUESTS = 50_000
MAX_USAGE_AGE_SECONDS = 3600
IDENT = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
# Operational secrets must use a separate, explicitly authorized vault recovery plan.
SENSITIVE_TABLES = frozenset({"api_keys", "credentials", "secrets", "tokens",
                              "passwords", "access_tokens", "refresh_tokens"})


def natural(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"invalid nonnegative integer: {name}")
    return value


def timestamp(value):
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("invalid usage observation timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError("usage observation must include timezone")
    return parsed.astimezone(dt.timezone.utc)


def budget(usage, *, proposed_bytes, proposed_requests, now=None):
    """Validate measured whole-tenancy usage and immutable ciphertext size.

    Conservative 80% thresholds are policy, not guaranteed unused entitlement.
    Standard objects only. Never recommend deleting data to fit an upload.
    """
    if usage.get("scope") != "whole_tenancy" or usage.get("region_verified") is not True:
        raise ValueError("whole-tenancy regional usage observation required")
    now = now or dt.datetime.now(dt.timezone.utc)
    age = (now - timestamp(usage.get("observed_at"))).total_seconds()
    if age < 0 or age > MAX_USAGE_AGE_SECONDS:
        raise ValueError("usage observation stale or from the future")
    mode = usage.get("account_mode")
    if mode not in {"always_free_only", "paid_or_trial"}:
        raise ValueError("account mode unverified")
    fields = ("standard_bytes", "infrequent_access_bytes", "archive_bytes",
              "pending_standard_bytes", "pending_infrequent_access_bytes",
              "pending_archive_bytes", "requests_this_month", "pending_requests")
    v = {name: natural(usage.get(name), name) for name in fields}
    current = v["standard_bytes"] + v["pending_standard_bytes"]
    if mode == "always_free_only":
        current += sum(v[name] for name in ("infrequent_access_bytes", "archive_bytes",
                                          "pending_infrequent_access_bytes",
                                          "pending_archive_bytes"))
        entitlement = 20 * GB
    else:
        entitlement = 10 * GB
        # A paid/trial account may already incur charges outside Standard.
        if (v["infrequent_access_bytes"] + v["pending_infrequent_access_bytes"] > 10 * GB
                or v["archive_bytes"] + v["pending_archive_bytes"] > 10 * GB):
            raise ValueError("another tier exceeds published free allowance")
    payload = natural(proposed_bytes, "proposed_bytes")
    requests = natural(proposed_requests, "proposed_requests")
    if not payload or not requests:
        raise ValueError("measured nonempty encrypted artifact and request estimate required")
    ceiling = int(entitlement * SAFE_HEADROOM)
    request_ceiling = int(MAX_REQUESTS * SAFE_HEADROOM)
    after = current + payload
    req_after = v["requests_this_month"] + v["pending_requests"] + requests
    return {"admissible": after <= ceiling and req_after <= request_ceiling,
            "projected_bytes": after, "policy_ceiling_bytes": ceiling,
            "projected_requests": req_after, "policy_ceiling_requests": request_ceiling,
            "remaining_before_candidate_bytes": max(0, ceiling - current)}


def _valid_id(value):
    return isinstance(value, str) and IDENT.fullmatch(value) is not None


def _path(root, rel):
    if not isinstance(rel, str):
        raise ValueError("invalid manifest path")
    parts = rel.split("/")
    if len(parts) != 2 or any(p in {"", ".", ".."} for p in parts):
        raise ValueError("unexpected dump path layout")
    root = Path(root)
    if root.is_symlink():
        raise ValueError("snapshot root must not be a symlink")
    p = root
    for part in parts:
        p = p / part
        if p.is_symlink():
            raise ValueError("symlink in dump path")
    if not p.is_file():
        raise ValueError("dump file missing")
    return p


def _file_facts(root, entry):
    p = _path(root, entry["file"])
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        for block in iter(lambda: fh.read(1048576), b""):
            digest.update(block)
    size = p.stat().st_size
    if digest.hexdigest() != entry["sha256"]:
        raise ValueError("dump checksum mismatch")
    if "bytes" in entry and size != entry["bytes"]:
        raise ValueError("dump size mismatch")
    try:
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            count = 0
            for line in fh:
                if not isinstance(json.loads(line), dict):
                    raise ValueError("dump row not an object")
                count += 1
    except (OSError, EOFError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid compressed logical dump") from exc
    if count != entry["row_count"]:
        raise ValueError("dump row count mismatch")
    return {**entry, "bytes": size}


def scoped_plan(root, manifest, selected_agents):
    """Select only existing, verified logical table files; no env/config payload."""
    if not isinstance(manifest, dict) or manifest.get("complete") is not True:
        raise ValueError("source manifest is not complete")
    ver = manifest.get("verify") or {}
    if natural(ver.get("failed"), "source verification failures") != 0:
        raise ValueError("source verification failed")
    if not selected_agents or any(not _valid_id(agent) for agent in selected_agents):
        raise ValueError("explicit valid agent scope required")
    if len(selected_agents) != len(set(selected_agents)):
        raise ValueError("duplicate selected agents")
    agents = {}
    for agent in manifest.get("agents") or []:
        name = agent.get("agent")
        if not _valid_id(name) or name in agents:
            raise ValueError("invalid or duplicate source agent")
        agents[name] = agent
    selected, skipped, seen = [], [], set()
    for name in sorted(selected_agents):
        if name not in agents or not agents[name].get("tables"):
            raise ValueError("selected agent missing table dumps")
        for entry in agents[name]["tables"]:
            table = entry.get("table")
            if not _valid_id(table):
                raise ValueError("invalid table identifier")
            rel = f"{name}/{table}.jsonl.gz"
            sha = entry.get("sha256")
            if entry.get("file") != rel or not isinstance(sha, str) or not SHA256.fullmatch(sha):
                raise ValueError("invalid source table manifest")
            key = rel.lower()
            if key in seen:
                raise ValueError("duplicate table dump")
            seen.add(key)
            if table.lower() in SENSITIVE_TABLES:
                skipped.append(rel)
                continue
            item = {"file": rel, "sha256": sha, "row_count": natural(entry.get("row_count"), "row_count")}
            selected.append(_file_facts(root, item))
    if not selected:
        raise ValueError("no scoped logical dumps")
    return {"format": "friday-scoped-logical-backup-v1",
            "scope": "selected_logical_tables_only", "agents": sorted(selected_agents),
            "excluded_sensitive_tables": sorted(skipped),
            "excluded_legs": ["configs", "agent_envs", "fleet_state", "unselected_agents"],
            "database_restore_verified": False,
            "files": sorted(selected, key=lambda row: row["file"]),
            "logical_dump_bytes": sum(row["bytes"] for row in selected)}


def verify_restored(root, plan):
    """Verify a scratch copy against independently preserved scoped manifest.

    Verifies files/JSON rows, not schema DDL, LOB fidelity or actual DB restore.
    """
    if plan.get("format") != "friday-scoped-logical-backup-v1":
        raise ValueError("unknown scoped manifest format")
    entries = plan.get("files")
    if not isinstance(entries, list) or not entries:
        raise ValueError("empty scoped manifest")
    seen = set()
    total = 0
    for entry in entries:
        rel = entry.get("file")
        if not isinstance(rel, str) or rel.lower() in seen:
            raise ValueError("duplicate or invalid scoped path")
        # The receipt must not become a vehicle for reading credentials.
        parts = rel.split("/")
        if (len(parts) != 2 or not _valid_id(parts[0]) or not parts[1].endswith(".jsonl.gz")
                or not _valid_id(parts[1][:-9]) or parts[1][:-9].lower() in SENSITIVE_TABLES):
            raise ValueError("out-of-scope restored file")
        seen.add(rel.lower())
        if not isinstance(entry.get("sha256"), str) or not SHA256.fullmatch(entry["sha256"]):
            raise ValueError("invalid scoped SHA256")
        natural(entry.get("row_count"), "row_count")
        natural(entry.get("bytes"), "bytes")
        total += _file_facts(root, entry)["bytes"]
    # A restored scope must contain exactly the selected data files. Keep
    # a separate copy of the manifest outside the restore root; no unlisted dump,
    # environment file, symlink, or device is allowed.
    observed = set()
    for item in Path(root).rglob("*"):
        if item.is_symlink():
            raise ValueError("symlink in restored scope")
        if item.is_dir():
            continue
        if not item.is_file():
            raise ValueError("non-regular restored path")
        observed.add(item.relative_to(root).as_posix().lower())
    if observed != seen:
        raise ValueError("unexpected or missing restored scope path")
    if total != natural(plan.get("logical_dump_bytes"), "logical_dump_bytes"):
        raise ValueError("logical dump total mismatch")
    return {"files_verified": len(seen), "bytes_verified": total,
            "logical_file_readback_verified": True, "database_restore_verified": False}


def retention_candidates(generations, retain_count):
    """List old verified generations only. The newest successful restore is protected.

    Never executes deletions. An incomplete/unverified set is never last-known-good.
    """
    natural(retain_count, "retain_count")
    if retain_count < 2:
        raise ValueError("retain at least two verified generations")
    ids = [g.get("id") for g in generations]
    if any(not isinstance(i, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", i) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("invalid generation IDs")
    good = [g for g in generations if g.get("readback_verified") is True
            and g.get("database_restore_verified") is True]
    good.sort(key=lambda g: timestamp(g["created_at"]), reverse=True)
    return [g["id"] for g in good[retain_count:]]


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("snapshot", type=Path)
    p.add_argument("--agent", action="append", required=True)
    p = sub.add_parser("readback")
    p.add_argument("snapshot", type=Path)
    p.add_argument("scoped_manifest", type=Path)
    p = sub.add_parser("budget")
    p.add_argument("usage", type=Path)
    p.add_argument("--proposed-bytes", type=int, required=True)
    p.add_argument("--proposed-requests", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.command == "plan":
            result = scoped_plan(args.snapshot, load_json(args.snapshot / "manifest.json"), args.agent)
        elif args.command == "readback":
            result = verify_restored(args.snapshot, load_json(args.scoped_manifest))
        else:
            result = budget(load_json(args.usage), proposed_bytes=args.proposed_bytes,
                            proposed_requests=args.proposed_requests)
        print(json.dumps(result, sort_keys=True, indent=2))
        return 0 if result.get("admissible") is not False else 2
    except (ValueError, OSError, KeyError, TypeError) as exc:
        # Never print row contents, credentials, exception details from JSON parsing.
        print(json.dumps({"ok": False, "reason": "preflight validation failed",
                          "error_type": type(exc).__name__}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
