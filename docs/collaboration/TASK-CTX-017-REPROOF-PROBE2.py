import subprocess, re
from datetime import datetime, timezone
def jc(args):
    r = subprocess.run(["journalctl","-u","Cortex.service","-o","short-unix"]+args, capture_output=True, text=True, timeout=180)
    return r.stdout
SINCE="2026-12-05 21:04:00"; UNTIL="2026-12-07 21:04:00"
out = jc(["--since",SINCE,"--until",UNTIL])
lines = [l for l in out.splitlines() if l.strip()]
print("WINDOW", SINCE, "->", UNTIL, "lines:", len(lines))
errs = [l for l in lines if "ERROR" in l]
print("ERROR total:", len(errs))
for l in errs: print("  ERR:", l[:220])
warns = [l for l in lines if "WARN" in l]
print("WARN total:", len(warns))
print("WARN missing-key:", sum(1 for l in warns if "missing API key" in l))
print("WARN invalid-key:", sum(1 for l in warns if "invalid API key" in l))
print("WARN circuit ai_universe:", sum(1 for l in warns if "ai_universe" in l))
other = [l for l in warns if "missing API key" not in l and "invalid API key" not in l and "ai_universe" not in l]
print("WARN other:", len(other))
for l in other: print("  WARN-OTHER:", l[:220])
sh = [l for l in lines if "self-healing" in l]
print("self-healing total:", len(sh))
for l in sh: print("  SH:", l[:220])
fb = [l for l in lines if "deterministic fallback" in l.lower()]
print("deterministic fallback total:", len(fb))
for l in fb: print("  FB:", l[:220])
# tail silence, epoch-based: last probe before reboot marker, first probe after
ready = [l for l in lines if "/ready" in l and "10.0.0.121:8001" in l]
def ts(l):
    m = re.match(r"^(\d+)\.", l)
    return int(m.group(1)) if m else None
# reboot boot marker epoch: find the boot line c7a205adeb82409c95840b911bc7430b
boots = [l for l in lines if "c7a205adeb82409c95840b911bc7430b" in l]
print("reboot boot marker lines:", len(boots))
for l in boots: print("  BOOT:", l[:160])
# first probe with epoch >= 1796653479 (19:54:39 IST post-reboot start) is post-reboot; use 19:53:00 IST epoch 1796653380
cut = 1796653380
pre = [l for l in ready if ts(l) is not None and ts(l) < cut]
post = [l for l in ready if ts(l) is not None and ts(l) >= cut]
print("last pre-reboot probe:", pre[-1][:200] if pre else "NONE")
print("first post-reboot probe:", post[0][:200] if post else "NONE")
if pre and post:
    gap = ts(post[0]) - ts(pre[-1])
    print("tail silence seconds:", gap, "=", round(gap/3600, 2), "h")
print("DONE-CTX017-PROBE2")
