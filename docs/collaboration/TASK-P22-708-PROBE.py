#!/usr/bin/env python3
# TASK-P22-708 Cortex escalation-ratio run 36 probe (Muse 9, fresh script, run-25 method).
# Read-only. Key read server-side into memory only; value never printed.
import subprocess, json, os, hashlib, sqlite3, time, urllib.request

def sh(cmd, timeout=120):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip(), r.returncode

out = {}
pid_s, _ = sh("systemctl show Cortex.service -p MainPID --value")
pid = int(pid_s or 0)
out["pid"] = pid
out["nrestarts"], _ = sh("systemctl show Cortex.service -p NRestarts --value")
out["etimes_s"], _ = sh(f"ps -o etimes= -p {pid}")
out["start_time"], _ = sh(f"ps -o lstart= -p {pid}")
wd, _ = sh("systemctl show Cortex.service -p WorkingDirectory --value")
out["workdir"] = wd
out["listen8009"], _ = sh("ss -tln | grep ':8009' | head -1")
out["loadavg"] = open("/proc/loadavg").read().split()[:3]
for ln in open("/proc/meminfo"):
    if ln.startswith("MemAvailable"):
        out["mem_available"] = ln.split()[1] + " kB"; break
head, _ = sh("git -C /opt/friday_universe rev-parse HEAD 2>/dev/null || git -C " + (wd or "/") + " rev-parse HEAD 2>/dev/null")
out["s1_head"] = head[:40]

# key from process environ (memory only)
key = ""
try:
    env = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
    for kv in env:
        if kv.startswith(b"FRIDAY_API_KEY="):
            key = kv.split(b"=", 1)[1].decode(); break
        if kv.startswith(b"FRIDAY_UNIVERSE_API_KEY=") and not key:
            key = kv.split(b"=", 1)[1].decode()
except Exception as e:
    out["environ_error"] = type(e).__name__
if not key:
    for cand in [os.path.join(wd or "", ".env"), "/opt/friday_universe/Cortex/.env", "/opt/friday_universe/.env"]:
        try:
            for ln in open(cand):
                ln = ln.strip()
                if ln.startswith("FRIDAY_API_KEY="):
                    key = ln.split("=", 1)[1].strip().strip('"').strip("'"); break
        except Exception:
            pass
        if key: break
out["key_len"] = len(key)

def get(path, keyed=False, timeout=90):
    req = urllib.request.Request("http://127.0.0.1:8009" + path)
    if keyed and key:
        req.add_header("X-Friday-Api-Key", key)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, round(time.time() - t0, 1), r.read().decode()
    except Exception as e:
        return f"ERR {type(e).__name__}", round(time.time() - t0, 1), ""

st, el, body = get("/v1/health")
out["health"] = {"status": st, "elapsed_s": el, "body": body[:300]}
st, el, body = get("/v1/friday/self_healing", keyed=True)
out["self_healing_status"] = st
out["self_healing_elapsed_s"] = el
snap = {}
try:
    snap = json.loads(body)
    open("/tmp/m9_p22_708_snapshot.json", "w").write(body)
    out["snapshot_bytes"] = len(body)
    out["snapshot_sha256"] = hashlib.sha256(body.encode()).hexdigest()
except Exception as e:
    out["snapshot_parse_error"] = type(e).__name__
    out["snapshot_raw_head"] = body[:500]
if snap:
    out["observed_at"] = snap.get("observed_at")
    out["escalations"] = snap.get("escalations")
    out["escalation_delivery"] = snap.get("escalation_delivery")
    out["ratio_check"] = snap.get("ratio_check")
    bg = snap.get("background") or {}
    out["background"] = {k: bg.get(k) for k in ("running", "cycles", "errors", "skipped_while_disabled", "last_error", "last_checked_at", "last_unhealthy", "last_unconfigured", "last_repairs")}
    out["last_probes"] = {k: {"healthy": (v or {}).get("healthy"), "result": (v or {}).get("result"), "checked_at": (v or {}).get("checked_at")} for k, v in (snap.get("last_probes") or {}).items()}
    out["degraded"] = snap.get("degraded")
    out["self_healing_enabled"] = snap.get("self_healing_enabled")

# journal 48h counts only
c1, _ = sh('journalctl -u Cortex.service --since "48 hours ago" --no-pager 2>/dev/null | wc -l')
c2, _ = sh('journalctl -u Cortex.service --since "48 hours ago" --no-pager 2>/dev/null | grep -ci escalat')
out["journal_48h_lines"] = c1
out["journal_48h_escalat_lines"] = c2

# db read-only
db = None
for cand in [os.path.join(wd or "", "data/cortex.db"), "/opt/friday_universe/Cortex/data/cortex.db"]:
    if os.path.exists(cand):
        db = cand; break
out["db_path"] = db
if db:
    out["db_bytes"] = os.path.getsize(db)
    out["db_mtime"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(db)))
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        out["db_tables"] = {t: con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables}
        con.close()
    except Exception as e:
        out["db_error"] = type(e).__name__

# resilience.py sha256
rp = None
for cand in [os.path.join(wd or "", "packages/core/src/cortex_core/resilience.py"),
             "/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py"]:
    if os.path.exists(cand):
        rp = cand; break
out["resilience_path"] = rp
if rp:
    out["resilience_sha256"] = hashlib.sha256(open(rp, "rb").read()).hexdigest()

print(json.dumps(out, indent=1))
