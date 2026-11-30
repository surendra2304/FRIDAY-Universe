#!/usr/bin/env python3
"""Tests for scripts/board_extract.py (TASK-P14-08).

Standalone runner -- no pytest dependency, no network. Run from the
repository root:

    python3 scripts/tests/test_board_extract.py

Cases:
  A. git_blob_sha matches Git's known blob hashes (empty blob, "test").
  B. A tampered board byte changes the blob hash, so the tree comparison
     in extract() would refuse it.
  C. Record lookup on a synthetic board: the record is found with its
     fields; a missing record is not found.
  D. The CLI --help path exits 0 without touching the network.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from board_extract import git_blob_sha


def test_blob_sha_known_vectors() -> None:
    assert git_blob_sha(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
    assert git_blob_sha(b"test") == "30d74d258442c7c65512eafab474568dd706c430"


def test_tamper_changes_hash() -> None:
    board = b"tasks:\n  - id: TASK-P14-08\n    status: CLAIMED\n"
    original = git_blob_sha(board)
    tampered = git_blob_sha(board.replace(b"CLAIMED", b"MERGED "))
    assert tampered != original


def test_record_lookup() -> None:
    board = yaml.safe_load(
        "tasks:\n"
        "  - id: TASK-P14-08\n"
        "    status: CLAIMED\n"
        "    owner: muse_15\n"
        "    branch: muse15/task-p14-08\n"
        "    pr: null\n"
        "  - id: TASK-P14-09\n"
        "    status: CLAIMED\n"
        "    owner: muse_19\n"
    )
    tasks = board["tasks"]
    found = next((t for t in tasks if t.get("id") == "TASK-P14-08"), None)
    assert found is not None
    assert found["status"] == "CLAIMED"
    assert found["owner"] == "muse_15"
    assert found["branch"] == "muse15/task-p14-08"
    assert found["pr"] is None
    assert next((t for t in tasks if t.get("id") == "TASK-NOPE"), None) is None


def test_cli_help() -> None:
    script = Path(__file__).resolve().parents[1] / "board_extract.py"
    proc = subprocess.run(
        [sys.executable, str(script), "--help"],
        capture_output=True,
        check=False,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0
    assert "--expect-sha256" in proc.stdout


def main() -> int:
    cases = [
        test_blob_sha_known_vectors,
        test_tamper_changes_hash,
        test_record_lookup,
        test_cli_help,
    ]
    for case in cases:
        case()
        print(f"PASS {case.__name__}")
    print(f"{len(cases)}/{len(cases)} board_extract tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
