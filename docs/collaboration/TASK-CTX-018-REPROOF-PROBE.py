import json, subprocess, base64
S1 = r'''
import subprocess, re, json
from datetime import datetime, timezone
def jc(args):
    r = subprocess.run(["journalctl","-u","Cortex.service","-o","short-unix"]+args, capture_output=True, text=True, timeout=180)
    return r.stdout
SINCE="2026-12-05 19:54:00"; UNTIL="2026-12-07 19:54:00"
out = jc(["--since",SINCE,"--until",UNTIL])
lines = [l for l in out.splitlines() if l.strip()]
print("WINDOW", SINCE, "->", UNTIL, "lines:", len(lines))
if lines:
    print("first:", lines[0][:100]); print("last:", lines[-1][:100])
ready = [l for l in lines if "/ready" in l and "10.0.0.121:8001" in l]
ok = [l for l in ready if "200 OK" in l]
non200 = [l for l in ready if "200 OK" not in l]
print("ready probes:", len(ready), "200:", len(ok), "non-200:", len(non200))
for l in non200[:10]: print("  NON200:", l[:200])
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
keys = ["escalat","self-healing","delivered","suppressed","breach","notifier","ratio-check","deterministic fallback","pool-dispose","pool dispose"]
for k in keys:
    print(f"match {k}:", sum(1 for l in lines if k in l.lower()))
print("health lines:", sum(1 for l in lines if "/health" in l))
print("self_healing endpoint lines:", sum(1 for l in lines if "self_healing" in l))
print("risk/report lines:", sum(1 for l in lines if "risk/report" in l))
print("risk/report non-200:", sum(1 for l in lines if "risk/report" in l and "200 OK" not in l))
print("ERROR lines:", sum(1 for l in lines if "ERROR" in l))
print("WARN lines:", sum(1 for l in lines if "WARN" in l))
pids = sorted(set(re.search(r"python\[(\d+)\]", l).group(1) for l in lines if re.search(r"python\[(\d+)\]", l)))
print("PIDs in window:", pids)
for pat in ["Stopped Cortex", "Started Cortex", "Main process exited", "Failed with result", "Reached target", "Stopping Cortex"]:
    hits = [l for l in lines if pat in l]
    print(f"lifecycle '{pat}':", len(hits))
    for l in hits[:6]: print("   ", l[:200])
# crash bound: last line before 17:19:58 Dec 7 + first lines after
out2 = jc(["--since","2026-12-07 17:00:00","--until","2026-12-07 17:40:00"])
l2 = [l for l in out2.splitlines() if l.strip()]
print("journal 17:00-17:40 Dec 7 lines:", len(l2))
for l in l2[-8:]: print("  CRASH-WINDOW:", l[:200])
out3 = jc(["--since","2026-12-07 19:53:00"])
l3 = [l for l in out3.splitlines() if l.strip()]
print("lines since reboot 19:53:", len(l3))
for l in l3[:6]: print("  POST-REBOOT:", l[:200])
'''
b64 = base64.b64encode(S1.encode()).decode()
cmd = (
"echo '" + b64 + "' | base64 -d > /tmp/ctx018_reproof.py; python3 /tmp/ctx018_reproof.py; "
"echo '=== service state ==='; systemctl is-active Cortex.service; systemctl show Cortex.service -p MainPID,ActiveState,SubState,NRestarts 2>/dev/null | head -5; "
"echo '=== health x3 ==='; for i in 1 2 3; do curl -s -m 15 -o /dev/null -w 'health %{http_code} %{time_total}s\\n' http://127.0.0.1:8009/health; sleep 2; done; "
"curl -s -m 15 -o /dev/null -w 'ready %{http_code} %{time_total}s\\n' http://127.0.0.1:8009/ready; "
"echo '=== fix present ==='; grep -c dedupe_window_seconds /opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py; grep -n 'class EscalationNotifier' /opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py | head -2; "
"echo '=== endpoint snapshot (key read inside shell only, never printed) ==='; "
"ENVF=$(systemctl show Cortex.service -p EnvironmentFile --value 2>/dev/null | head -1); echo \"envfile: $ENVF\"; "
"KEY=$(grep -h -m1 '^X_FRIDAY_API_KEY=' $ENVF 2>/dev/null | cut -d= -f2-); "
"if [ -z \"$KEY\" ]; then KEY=$(grep -h -m1 'FRIDAY_API_KEY' $ENVF 2>/dev/null | cut -d= -f2-); fi; "
"if [ -n \"$KEY\" ]; then curl -s -m 20 -H \"X-Friday-Api-Key: $KEY\" http://127.0.0.1:8009/v1/friday/self_healing | head -c 3000; echo; else echo 'ENDPOINT-SKIPPED: no key found in service env'; fi; "
"echo '=== load ==='; cat /proc/loadavg; uptime"
)
def call(tool, args):
    with open('/tmp/ctx018_args.json','w') as f: json.dump(args, f)
    r = subprocess.run(['python3','/home/hatch/workspace/custom-connectors/custom.friday-bridge/bin/bridge.py','call',tool,'/tmp/ctx018_args.json'], capture_output=True, text=True, timeout=300)
    return r.stdout + r.stderr
print(call('run_shell', {"server": 1, "command": cmd, "timeout": 240}))
