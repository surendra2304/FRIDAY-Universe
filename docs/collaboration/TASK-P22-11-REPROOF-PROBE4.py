#!/usr/bin/env python3
"""TASK-P22-11 re-proof probe 4 (Muse TP1, 2026-12-07).
Follow-up to probe 3: exact self-healing / deterministic-fallback lines in the
48h window, first line of PID 4026776, first/last /ready probe in-window,
and line counts for the three suspect spans (window tail 09:56->11:24 Dec 7,
post-window 11:24->17:19 Dec 7, max-gap span 18:35->19:20 Dec 6).
Read-only live reads on Oracle Server 1 via the bridge (run_shell).
"""
import json, subprocess, base64

S1 = r'''
import subprocess
def jc(args):
    r = subprocess.run(["journalctl","-u","Cortex.service","-o","short-unix"]+args, capture_output=True, text=True, timeout=120)
    return r.stdout
SINCE="2026-12-05 11:39:00"; UNTIL="2026-12-07 11:39:00"
out = jc(["--since",SINCE,"--until",UNTIL])
lines = [l for l in out.splitlines() if l.strip()]
print("== self-healing lines ==")
for l in lines:
    if "self-healing" in l.lower(): print("  ", l[:230])
print("== deterministic fallback lines ==")
for l in lines:
    if "deterministic fallback" in l: print("  ", l[:230])
print("== first 4026776 line ==")
for l in lines:
    if "python[4026776]" in l:
        print("  ", l[:230]); break
print("== last ready probe in window ==")
ready=[l for l in lines if "/ready" in l and "10.0.0.121:8001" in l]
print("  ", ready[-1][:200] if ready else "none")
print("== first ready probe in window ==")
print("  ", ready[0][:200] if ready else "none")
print("== sends detail (status codes) ==")
for l in lines:
    if "sendMessage" in l: print("  ", l[:230])
for label, since, until in [
  ("11:24->17:19 Dec7 (post-window silence)", "2026-12-07 11:24:00", "2026-12-07 17:19:58"),
  ("09:56->11:24 Dec7 (window tail)", "2026-12-07 09:56:25", "2026-12-07 11:24:00"),
  ("18:35->19:20 Dec6 (max-gap span)", "2026-12-06 18:30:00", "2026-12-06 19:25:00"),
]:
    out2 = jc(["--since",since,"--until",until])
    ls=[l for l in out2.splitlines() if l.strip()]
    print(label, "lines:", len(ls))
    for l in ls[:4]: print("   ", l[:210])
    for l in ls[-2:]: print("   ", l[:210])
'''

b64 = base64.b64encode(S1.encode()).decode()
cmd = "echo '" + b64 + "' | base64 -d > /tmp/p2211_reproof4.py; python3 /tmp/p2211_reproof4.py"

def call(tool, args):
    with open('/tmp/p2211_args.json', 'w') as f:
        json.dump(args, f)
    r = subprocess.run(['python3', '/home/hatch/workspace/custom-connectors/custom.friday-bridge/bin/bridge.py',
                        'call', tool, '/tmp/p2211_args.json'],
                       capture_output=True, text=True, timeout=240)
    return r.stdout + r.stderr

print(call('run_shell', {"server": 1, "command": cmd, "timeout": 180}))
