import json, subprocess, base64
S1 = r'''
import subprocess, re, json
from datetime import datetime, timezone
def jc(args):
    r = subprocess.run(["journalctl","-u","Cortex.service","-o","short-unix"]+args, capture_output=True, text=True, timeout=120)
    return r.stdout
SINCE="2026-12-05 11:39:00"; UNTIL="2026-12-07 11:39:00"
out = jc(["--since",SINCE,"--until",UNTIL])
lines = [l for l in out.splitlines() if l.strip()]
print("WINDOW", SINCE, "->", UNTIL, "lines:", len(lines))
if lines:
    print("first:", lines[0][:80]); print("last:", lines[-1][:80])
ts = []
for l in lines:
    m = re.match(r"^(\d+)\.", l)
    if m: ts.append(int(m.group(1)))
ready = [l for l in lines if "/ready" in l and "10.0.0.121:8001" in l]
ok = [l for l in ready if "200 OK" in l]
non200 = [l for l in ready if "200 OK" not in l]
print("ready probes:", len(ready), "200:", len(ok), "non-200:", len(non200))
for l in non200[:10]: print("  NON200:", l[:200])
# gaps between consecutive ready probes
rts = []
for l in ready:
    m = re.match(r"^(\d+)\.", l)
    if m: rts.append(int(m.group(1)))
rts.sort()
gaps = [(b-a, a, b) for a,b in zip(rts, rts[1:])]
gaps.sort(reverse=True)
print("max ready gaps (s):", [(g, datetime.fromtimestamp(a, timezone.utc).strftime("%m-%d %H:%M"), datetime.fromtimestamp(b, timezone.utc).strftime("%m-%d %H:%M")) for g,a,b in gaps[:5]])
sends = [l for l in lines if "sendMessage" in l]
print("sendMessage POSTs:", len(sends))
for l in sends: print("  SEND:", l[:220])
print("ai_universe lines:", sum(1 for l in lines if "ai_universe" in l))
for l in lines:
    if "ai_universe" in l: print("  AIU:", l[:200])
keys = ["escalat","self-healing","delivered","suppressed","breach","notifier","ratio-check","deterministic fallback"]
for k in keys:
    print(f"match {k}:", sum(1 for l in lines if k in l.lower()))
print("health lines:", sum(1 for l in lines if "/health" in l))
print("self_healing endpoint:", sum(1 for l in lines if "self_healing" in l))
print("risk/report lines:", sum(1 for l in lines if "risk/report" in l))
print("risk/report non-200:", sum(1 for l in lines if "risk/report" in l and "200 OK" not in l))
# PIDs in window
pids = sorted(set(re.search(r"python\[(\d+)\]", l).group(1) for l in lines if re.search(r"python\[(\d+)\]", l)))
print("PIDs in window:", pids)
# last line before reboot (old cortex death bound)
out2 = jc(["--until","2026-12-07 19:53:00"])
l2 = [l for l in out2.splitlines() if l.strip()]
print("journal lines before reboot:", len(l2))
print("last pre-reboot lines:")
for l in l2[-5:]: print("  ", l[:200])
# first lines after reboot
out3 = jc(["--since","2026-12-07 19:53:00"])
l3 = [l for l in out3.splitlines() if l.strip()]
print("lines since reboot:", len(l3))
for l in l3[:4]: print("  ", l[:200])
'''
b64 = base64.b64encode(S1.encode()).decode()
cmd = "echo '" + b64 + "' | base64 -d > /tmp/p2211_reproof3.py; python3 /tmp/p2211_reproof3.py; echo '=== health x3 ==='; for i in 1 2 3; do curl -s -m 15 -o /dev/null -w 'health %{http_code} %{time_total}s\\n' http://127.0.0.1:8009/health; sleep 2; done; echo '=== fix present ==='; grep -c dedupe_window_seconds /opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py; grep -n 'class EscalationNotifier' /opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py | head -2"
def call(tool, args):
    with open('/tmp/p2211_args.json','w') as f: json.dump(args, f)
    r = subprocess.run(['python3','/home/hatch/workspace/custom-connectors/custom.friday-bridge/bin/bridge.py','call',tool,'/tmp/p2211_args.json'], capture_output=True, text=True, timeout=240)
    return r.stdout + r.stderr
print(call('run_shell', {"server": 1, "command": cmd, "timeout": 180}))
