#!/usr/bin/env python3
"""M4 TASK-P22-504 S1 probe, server 1: single-authorship re-verification.
S1 ledger frozen + units dead (read-only; no journalctl per WATCH552 §3)."""
import hashlib
import json
import os
import subprocess

out = {}

def sh(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return {"rc": r.returncode, "out": r.stdout.strip()[:800], "err": r.stderr.strip()[:200]}
    except Exception as e:
        return {"rc": -1, "out": "", "err": str(e)[:200]}

out["daemon_unit"] = sh("systemctl show Stratex-Daemon.service --property=ActiveState,SubState,NRestarts 2>&1")
out["stratex_unit"] = sh("systemctl show Stratex.service --property=ActiveState,SubState,NRestarts 2>&1")
out["stratex_ps"] = sh("ps -eo pid,args | grep -E 'stratex|run_daemon' | grep -v grep | head; echo CHECK_DONE")
led = "/opt/friday_universe/Stratex/state/fill_ledger.jsonl"
out["ledger_rows"] = sh(f"wc -l < {led}")
out["ledger_md5"] = hashlib.md5(open(led, "rb").read()).hexdigest() if os.path.exists(led) else None
out["ledger_mtime"] = sh(f"stat -c '%y' {led}")
print(json.dumps(out, indent=2))
