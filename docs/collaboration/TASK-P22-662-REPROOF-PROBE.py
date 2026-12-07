#!/usr/bin/env python3
"""P22-662 live-leg probe 51: IntelX live state (TASK-P22-662, run 6).

First probe after the claim STANDS: BE216 re-slot WITHDRAWN (correction
7469003718, 07:04:54 IST); WATCH740 §3 (7469234962) rules M12 CLAIMED HEAD,
"M12 proceeds; TP4 does NOT claim P22-662". WATCH741 names no M12 duty.
Claim: hub 7468918840, branch muse12/task-p22-662 @ 61ca38b8 (verified
first-hand this run via ref API).

Read-only run_shell on server 6 (IntelX-Server) via mcall_once.py
(standing clearance 7200564540 / ruling 7192682851). Each probe
attempted EXACTLY ONCE per call; mcall_once init retries are safe
(init executes nothing on the fleet). No restarts, no edits, no
deletes. Follows probe 50 (Dec 6 ~15:30 IST — NOT RUN, bridge down
RemoteDisconnected at mcall init; probes 38-49 mostly bridge-gated
or incomplete; last COMPLETE probe 37, Dec 6 02:25 IST, outbox 16
entries, 16th a one-off india_tech_regulatory digest at 16:35:32Z;
cp314 re-check found outbox 17 entries, 17th a routine digest, NOT
an alert). Bridge BACK since cp306 (attempt 18); peers healthy cp315.
This probe checks for any new activity since. Acceptance: one real
alert end-to-end, or armed-state evidence + wait state (kill switch
OFF). Window written fresh (01:30 -> 02:30 Dec 7 UTC = 07:00-08:00
IST); do NOT build this file with sequential sed — the probe-10/
probe-12 zero-width window bug came from that.
"""
import json
import os
import subprocess
import sys

MCALL = "/home/hatch/workspace/task-p22-61/mcall_once.py"
ARGS_DIR = "/tmp/p22662_live51"
os.makedirs(ARGS_DIR, exist_ok=True)

PROBES = [
    ("L1-systemctl",
     "systemctl show IntelX.service --property=ActiveState,SubState,MainPID,NRestarts,MemoryCurrent,ActiveEnterTimestamp"),
    ("L2-health-ready",
     "curl -s -m 10 http://localhost:8005/health | cut -c1-400; echo; curl -s -m 10 -o /dev/null -w 'ready:%{http_code}' http://localhost:8005/ready; echo; curl -s -m 10 http://localhost:8005/status | cut -c1-1500"),
    ("L3-journal-tail",
     'journalctl -u IntelX.service --since "2026-12-07 01:30:00" --until "2026-12-07 02:30:00" --no-pager | tail -30 | cut -c1-200'),
    ("L4-outbox",
     "wc -l /opt/friday_universe/IntelX/data/watches/outbox.jsonl; stat -c '%s bytes, mtime %y' /opt/friday_universe/IntelX/data/watches/outbox.jsonl; tail -3 /opt/friday_universe/IntelX/data/watches/outbox.jsonl | cut -c1-300"),
    ("L5-watches",
     'journalctl -u IntelX.service --since "2026-12-07 01:30:00" --until "2026-12-07 02:30:00" --no-pager | grep -iE "watch|alert" | tail -15 | cut -c1-250'),
    ("L6-dpy4011",
     'journalctl -u IntelX.service --since "2026-12-07 01:30:00" --until "2026-12-07 02:30:00" --no-pager | grep -c DPY-4011'),
]

for label, command in PROBES:
    args_path = os.path.join(ARGS_DIR, label + ".json")
    with open(args_path, "w", encoding="utf-8") as f:
        json.dump({"command": command, "server": 6, "timeout": 120}, f)
    print(f"===== {label} =====", flush=True)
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
