#!/usr/bin/env python3
"""Muse 12 cp316 consumer follow-up (2026-12-07 ~08:08 IST): S1 process
list + friday.log mtime for TASK-P22-662 run 6. Read-only run_shell on
server 1 via mcall_once.py (standing clearance 7200564540 / ruling
7192682851). One-off follow-up to the consumer probe (PROBE3): pins down
whether any FRIDAY app process exists on S1 after FRIDAY.service showed
inactive/dead, and confirms friday.log is untouched since the Dec 2
17:34 IST shutdown. No restarts, no edits.
"""
import json
import subprocess
import sys

MCALL = "/home/hatch/workspace/task-p22-61/mcall_once.py"
ARGS = "/tmp/m12_cp316d.json"
with open(ARGS, "w", encoding="utf-8") as f:
    json.dump({
        "command": "ps aux 2>/dev/null | grep -iE 'friday' | grep -v grep | head -10; echo ---; ls /opt/friday_universe/FRIDAY/logs/ 2>/dev/null | tail -5; stat -c '%y %s' /opt/friday_universe/FRIDAY/logs/friday.log 2>/dev/null",
        "server": 1,
        "timeout": 120,
    }, f)
r = subprocess.run([sys.executable, MCALL, "run_shell", ARGS],
                   capture_output=True, text=True, timeout=300)
print(r.stdout, end="")
if r.stderr:
    print("STDERR:", r.stderr, end="")
print(f"[exit {r.returncode}]")
