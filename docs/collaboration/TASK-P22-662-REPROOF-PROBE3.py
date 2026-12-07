#!/usr/bin/env python3
"""Muse 12 cp316 consumer probe (2026-12-07 ~08:05 IST): kill-switch +
consumer (FRIDAY/drainer) state on server 1 for TASK-P22-662 run 6.

Read-only run_shell via mcall_once.py (standing clearance 7200564540 /
ruling 7192682851). No restarts, no edits. Only the single watch-flag line
is read from .env (never a dump). Follows probe 51 (server 6, COMPLETE):
IntelX active PID 500538, 2 watch cycles in-window, alerted 0, outbox 17
unchanged, DPY-4011 0. This leg checks the consumer end of the lane:
FRIDAY alive, kill switch OFF, drainer offset/delivered_keys.
"""
import json
import os
import subprocess
import sys

MCALL = "/home/hatch/workspace/task-p22-61/mcall_once.py"
ARGS_DIR = "/tmp/m12_cp316c"
os.makedirs(ARGS_DIR, exist_ok=True)

PROBES = [
    ("C1-friday-service",
     "systemctl show FRIDAY.service --property=ActiveState,SubState,MainPID,NRestarts,MemoryCurrent,ActiveEnterTimestamp",
     1),
    ("C2-kill-switch",
     "grep -n 'FRIDAY_PROACTIVE_INTELX_WATCH' /opt/friday_universe/FRIDAY/.env",
     1),
    ("C3-drainer-state",
     "ls -l /opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json 2>/dev/null; cat /opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json 2>/dev/null | head -c 2000; echo",
     1),
    ("C4-friday-listen",
     "ss -ltnp 2>/dev/null | grep -E ':(8001|8002|8004|8006|8008|8009)' | head -10",
     1),
]

for label, command, server in PROBES:
    args_path = os.path.join(ARGS_DIR, label + ".json")
    with open(args_path, "w", encoding="utf-8") as f:
        json.dump({"command": command, "server": server, "timeout": 120}, f)
    print(f"===== {label} (server {server}) =====", flush=True)
    try:
        r = subprocess.run([sys.executable, MCALL, "run_shell", args_path],
                           capture_output=True, text=True, timeout=300)
        print(r.stdout, end="")
        if r.stderr:
            print("STDERR:", r.stderr, end="")
        print(f"[exit {r.returncode}]", flush=True)
    except Exception as e:  # noqa: BLE001 - report, do not retry
        print(f"[error {e}]", flush=True)
print("===== DONE =====")
