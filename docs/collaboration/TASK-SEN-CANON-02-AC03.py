#!/usr/bin/env python3
"""TASK-SEN-CANON-02 AC-03: invalid/missing backup-manifest fixture handling.

Uses the REAL verifier: scripts/backup_fleet_databases.py --verify (the
TASK-INF-003/SEN-009/SEN-022 CLI). Cases, all in /tmp on Server 1 only:
  1. CONTROL: --verify on the genuine newest backup (expect exit 0, complete).
  2. INVALID: fixture manifest with a wrong sha256 + a missing table file +
     a missing config path (expect exit 1, [VERIFY-FAIL] lines, INCOMPLETE).
  3. MISSING: --from an empty dir with no manifest (expect VERIFY-ABORT, exit 2).
  4. MALFORMED: manifest.json that is not JSON (expect failure, non-zero exit).
Then removes every fixture and verifies they are gone. No production paths
touched; no repo files touched.
"""
import json
import os
import shutil
import subprocess
import sys

SCRIPT = "/opt/friday_universe/scripts/backup_fleet_databases.py"
BASE = "/tmp/sencanon_ac03"
INVALID = os.path.join(BASE, "invalid")
EMPTY = os.path.join(BASE, "empty")
BADJSON = os.path.join(BASE, "badjson")


def run_verify(args, label):
    cmd = ["python3", SCRIPT] + args
    if label == "CONTROL":
        cmd = ["sudo", "-n"] + cmd
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    print(f"--- {label} ---")
    print(f"cmd: {' '.join(cmd)}")
    print(f"exit: {p.returncode}")
    out = (p.stdout + p.stderr).strip()
    print(out[:3000] if out else "(no output)")
    return p.returncode


def main():
    shutil.rmtree(BASE, ignore_errors=True)
    os.makedirs(os.path.join(INVALID, "SENTINEL"), exist_ok=True)
    os.makedirs(EMPTY, exist_ok=True)
    os.makedirs(BADJSON, exist_ok=True)

    # INVALID fixture: one present file with a WRONG sha256, one absent file.
    good_path = os.path.join(INVALID, "SENTINEL", "GOOD_TABLE.jsonl.gz")
    with open(good_path, "wb") as f:
        f.write(b'{"sentinel": "sencanon-02 disposable fixture row"}\n')
    manifest = {
        "task": "TASK-SEN-CANON-02-AC03-FIXTURE",
        "created_at": "2026-12-03T17:30:00Z",
        "root": INVALID,
        "requested_agents": ["SENTINEL"],
        "agents": [
            {
                "agent": "SENTINEL",
                "schema": "SENTINEL",
                "dumped_at": "2026-12-03T17:30:00Z",
                "tables": [
                    {"table": "GOOD_TABLE", "columns": 1, "row_count": 1,
                     "sha256": "0" * 64,  # deliberately wrong
                     "file": "SENTINEL/GOOD_TABLE.jsonl.gz"},
                    {"table": "ABSENT_TABLE", "columns": 1, "row_count": 0,
                     "sha256": "1" * 64,
                     "file": "SENTINEL/ABSENT_TABLE.jsonl.gz"},  # never created
                ],
            }
        ],
        "configs": ["/tmp/sencanon_ac03/does-not-exist.conf"],
        "agent_envs": [],
        "failed_agents": [],
        "verify": {"ok": 0, "failed": 0, "verified_at": "2026-12-03T17:30:00Z"},
        "complete": True,
    }
    with open(os.path.join(INVALID, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    with open(os.path.join(BADJSON, "manifest.json"), "w") as f:
        f.write("{not valid json\n")

    rc_control = run_verify(["--verify"], "CONTROL")
    rc_invalid = run_verify(["--verify", "--from", INVALID], "INVALID")
    rc_missing = run_verify(["--verify", "--from", EMPTY], "MISSING")
    rc_badjson = run_verify(["--verify", "--from", BADJSON], "MALFORMED")

    # Cleanup + verify gone.
    shutil.rmtree(BASE, ignore_errors=True)
    for p in (INVALID, EMPTY, BADJSON):
        print(f"fixture gone {p}: {not os.path.exists(p)}")
    print(f"fixture base gone {BASE}: {not os.path.exists(BASE)}")

    ok = (
        rc_control == 0
        and rc_invalid == 1
        and rc_missing == 2
        and rc_badjson != 0
    )
    print(f"AC-03 EXPECTATIONS: control=0 got {rc_control}; invalid=1 got {rc_invalid}; "
          f"missing=2 got {rc_missing}; malformed!=0 got {rc_badjson}")
    print("AC-03:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
