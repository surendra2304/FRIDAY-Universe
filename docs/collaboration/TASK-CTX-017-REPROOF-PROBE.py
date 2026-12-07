import subprocess, re, json
from datetime import datetime, timezone
def jc(args):
    r = subprocess.run(["journalctl","-u","Cortex.service","-o","short-unix"]+args, capture_output=True, text=True, timeout=180)
    return r.stdout
SINCE="2026-12-05 21:04:00"; UNTIL="2026-12-07 21:04:00"
out = jc(["--since",SINCE,"--until",UNTIL])
lines = [l for l in out.splitlines() if l.strip()]
print("WINDOW", SINCE, "->", UNTIL, "lines:", len(lines))
if lines:
    print("first:", lines[0][:160]); print("last:", lines[-1][:160])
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
aiu = [l for l in lines if "ai_universe" in l]
print("ai_universe lines:", len(aiu))
for l in aiu: print("  AIU:", l[:220])
keys = ["escalat","self-healing","delivered","suppressed","breach","notifier","ratio-check","deterministic fallback","pool-dispose","pool dispose"]
for k in keys:
    print(f"match {k}:", sum(1 for l in lines if k in l.lower()))
print("health lines:", sum(1 for l in lines if "/health" in l))
print("self_healing endpoint lines:", sum(1 for l in lines if "self_healing" in l))
print("risk/report lines:", sum(1 for l in lines if "risk/report" in l))
print("ERROR lines:", sum(1 for l in lines if "ERROR" in l))
print("WARN lines:", sum(1 for l in lines if "WARN" in l))
errs = [l for l in lines if "ERROR" in l]
for l in errs[:12]: print("  ERR:", l[:200])
warns = [l for l in lines if "WARN" in l]
for l in warns[:12]: print("  WARN:", l[:200])
pids = sorted(set(re.search(r"python\[(\d+)\]", l).group(1) for l in lines if re.search(r"python\[(\d+)\]", l)))
print("PIDs in window:", pids)
for pat in ["Stopped Cortex", "Started Cortex", "Main process exited", "Failed with result", "Reached target", "Stopping Cortex", "Startup finished", "Boot "]:
    hits = [l for l in lines if pat in l]
    print(f"lifecycle '{pat}':", len(hits))
    for l in hits[:6]: print("   ", l[:200])
# tail silence: last probe before reboot, first post-reboot probe
pre = [l for l in ready if "2026-12-07 19:5" not in l]
print("last pre-reboot probe:", pre[-1][:160] if pre else "NONE")
post = jc(["--since","2026-12-07 19:53:00"])
l3 = [l for l in post.splitlines() if l.strip()]
print("lines since reboot 19:53:", len(l3))
for l in l3[:6]: print("  POST-REBOOT:", l[:200])
print("DONE-CTX017-PROBE")
