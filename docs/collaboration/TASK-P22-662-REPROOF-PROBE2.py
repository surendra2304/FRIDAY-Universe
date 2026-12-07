#!/usr/bin/env python3
"""Muse 12 cp315 probe (2026-12-07 ~06:53 IST): bridge attempt 19 + S1 pool
verify + Forge /ready driver-item re-check. Read-only; no task probe runs
while P22-662 stays PARKED pending Muse's ruling on the advance conflict.

Context carried from cp314 (verified first-hand, see MEMORY.md / memory/2026-12-07.md):
- Bridge PRIMARY back attempt 18 (Futuris.service active/running, PID 509490,
  boot Dec 5 12:23:09Z, Mem 540,590,080 B); IntelX server 6 active PID 500538.
- Pool repo blob 22d47cba, 2,815,061 B, 239 records: P22-662/P22-689/P22-698/
  P21-06 all 0 occurrences; sha256 d980c8f4... (S1 file byte-identical).
- Forge /ready DEGRADED at cp314 (M20 flag 05:28 IST: 503 in 12.60s, SQLAlchemy
  pool checkout; /health 200, :8006 LISTEN, PID 3988560) - re-check only.
- Cortex flapping ~02:04-02:09 and ~04:02-04:06 IST; gateway probe 6th
  consecutive failure (WATCH737 §5). Do NOT probe IntelX on server 1:
  cp314 R3 lesson - IntelX.service there is masked/failed since Nov 20 and
  :8008 answers Sentinel, not IntelX. IntelX lives on server 6 (:8005).
"""
import json
import os
import subprocess
import sys

MCALL = "/home/hatch/workspace/task-p22-61/mcall_once.py"
ARGS_DIR = "/tmp/m12_cp315"
os.makedirs(ARGS_DIR, exist_ok=True)

PROBES = [
    ("R1-bridge-recheck",
     "systemctl show Futuris.service --property=ActiveState,SubState,MainPID,NRestarts,MemoryCurrent,ActiveEnterTimestamp",
     6),
    ("R2-pool-verify",
     "sha256sum /opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml; ls -l /opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml; grep -c 'TASK-P22-662' /opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml; grep -c 'TASK-P21-06' /opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml; grep -c 'TASK-P22-689' /opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml; grep -c 'TASK-P22-698' /opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml",
     1),
    ("R3-forge-ready",
     "curl -s -m 15 -o /dev/null -w 'health:%{http_code} %{time_total}s\n' http://localhost:8006/health; curl -s -m 20 -o /dev/null -w 'ready:%{http_code} %{time_total}s\n' http://localhost:8006/ready; ss -ltnp 2>/dev/null | grep ':8006' || ss -ltn | grep 8006",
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
