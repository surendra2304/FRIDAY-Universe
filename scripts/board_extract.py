#!/usr/bin/env python3
"""Extract and verify the live work board from GitHub, without a checkout.

TASK-P14-08: the consolidated board PR was deferred four runs for want of
a verified local copy of the live board blob, and the checkout-based
extraction routes were blocked by execution-risk notices (WATCH352 §F).
This tool is the compliant replacement: it fetches the board blob for a
commit sha through the public GitHub API + raw host only, verifies the
blob cryptographically against the sha the API tree reports, validates
the YAML, and confirms a named record is present — no clone, no worktree,
no token required (the repo is public; an optional GITHUB_TOKEN env var
raises the unauthenticated 60/hr API rate limit).

Verification chain (every link must hold, or the run exits 1):
  1. ref -> commit sha, via GET /repos/{owner}/{repo}/commits/{ref}
  2. commit sha -> tree -> blob sha for docs/collaboration/WORK_BOARD.yaml
  3. blob bytes fetched from raw.githubusercontent.com at the commit sha
  4. git blob hash sha1("blob <len>\\0" + bytes) == blob sha from the tree
  5. YAML parses; the tasks list is non-empty; record counts reported
  6. optional --record TASK-XXX: the record exists (status/owner printed)
  7. optional --expect-sha256 HEX: independent cross-check of the bytes

Usage (from the repository root):
  python3 scripts/board_extract.py --ref main --out /tmp/WORK_BOARD.yaml
  python3 scripts/board_extract.py --ref main --out /tmp/WORK_BOARD.yaml \\
      --record TASK-P14-08 --expect-sha256 <hex>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

OWNER = "surendra2304"
REPO = "FRIDAY-Universe"
BOARD_PATH = "docs/collaboration/WORK_BOARD.yaml"
API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"


def _headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "FRIDAY-Universe-board-extract (TASK-P14-08)",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=_headers())
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"ERROR: GET {url} -> HTTP {exc.code}: {exc.read()[:200]!r}")


def _get_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": _headers()["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"ERROR: GET {url} -> HTTP {exc.code}")


def git_blob_sha(data: bytes) -> str:
    """The sha1 GitHub reports for a blob: sha1("blob <len>\\0" + bytes)."""
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def resolve_commit(ref: str) -> str:
    commit = _get_json(f"{API}/repos/{OWNER}/{REPO}/commits/{ref}")
    sha = commit["sha"]
    print(f"ref {ref!r} -> commit {sha}")
    return sha


def board_blob_sha(commit_sha: str) -> str:
    tree = _get_json(f"{API}/repos/{OWNER}/{REPO}/git/trees/{commit_sha}?recursive=1")
    if tree.get("truncated"):
        raise SystemExit("ERROR: tree response truncated; refusing to proceed")
    for entry in tree["tree"]:
        if entry["path"] == BOARD_PATH and entry["type"] == "blob":
            print(f"board blob sha (tree): {entry['sha']}")
            return entry["sha"]
    raise SystemExit(f"ERROR: {BOARD_PATH} not found in tree {commit_sha}")


def extract(ref: str, out: Path, record: str | None, expect_sha256: str | None) -> dict:
    commit_sha = resolve_commit(ref)
    blob_sha = board_blob_sha(commit_sha)
    url = f"{RAW}/{OWNER}/{REPO}/{commit_sha}/{BOARD_PATH}"
    data = _get_bytes(url)
    print(f"fetched {len(data):,} bytes from {url}")

    computed = git_blob_sha(data)
    print(f"git blob sha (computed): {computed}")
    if computed != blob_sha:
        raise SystemExit(
            f"ERROR: blob hash mismatch: tree says {blob_sha}, computed {computed}"
        )
    print("blob hash MATCHES the tree — bytes are the live board at this commit")

    sha256 = hashlib.sha256(data).hexdigest()
    md5 = hashlib.md5(data).hexdigest()
    print(f"sha256: {sha256}")
    print(f"md5:    {md5}")
    if expect_sha256 and sha256 != expect_sha256.lower():
        raise SystemExit(
            f"ERROR: sha256 mismatch: expected {expect_sha256}, got {sha256}"
        )
    if expect_sha256:
        print("sha256 MATCHES the independent cross-check")

    board = yaml.safe_load(data)
    tasks = board.get("tasks") if isinstance(board, dict) else None
    if not isinstance(tasks, list) or not tasks:
        raise SystemExit("ERROR: board YAML has no non-empty tasks list")
    print(f"YAML VALID: {len(tasks)} task records")

    result: dict = {
        "commit": commit_sha,
        "blob_sha": blob_sha,
        "bytes": len(data),
        "sha256": sha256,
        "md5": md5,
        "records": len(tasks),
    }
    if record:
        found = next((t for t in tasks if t.get("id") == record), None)
        if found is None:
            raise SystemExit(f"ERROR: record {record} not found on the live board")
        print(
            f"record {record}: status={found.get('status')} "
            f"owner={found.get('owner')} branch={found.get('branch')} "
            f"pr={found.get('pr')}"
        )
        result["record"] = {
            "id": record,
            "status": found.get("status"),
            "owner": found.get("owner"),
            "branch": found.get("branch"),
            "pr": found.get("pr"),
        }

    out.write_bytes(data)
    print(f"wrote {out}")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="main", help="ref to resolve (default: main)")
    parser.add_argument("--out", required=True, help="path to write the board bytes")
    parser.add_argument("--record", help="record id to confirm on the live board")
    parser.add_argument("--expect-sha256", help="independent sha256 cross-check")
    parser.add_argument("--report", help="also write the verification report as JSON")
    args = parser.parse_args(argv)

    result = extract(args.ref, Path(args.out), args.record, args.expect_sha256)
    if args.report:
        Path(args.report).write_text(json.dumps(result, indent=2) + "\n")
        print(f"wrote report {args.report}")
    print("VERIFIED: live board extracted and verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
