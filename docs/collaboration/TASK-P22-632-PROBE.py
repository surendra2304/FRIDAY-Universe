#!/usr/bin/env python3
"""TASK-P22-632 IntelX fast-lane live proof run 3 — read-only live probe.
Run on the target server via bridge run_shell. Prints labelled facts + JSON.
No config changed, no restart, no key read or used, no alert fired.
Usage: python3 /tmp/tp1_p22_632_probe.py <producer|consumer>
  producer = IntelX-Server (server 6); consumer = friday-server (server 3).
"""
import json, os, subprocess, sys, hashlib, datetime

ROLE = sys.argv[1] if len(sys.argv) > 1 else "producer"
out = {}
def sh(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return (r.stdout + r.stderr).strip()
    except Exception as e:
        return f"ERROR: {e}"
def jload(path):
    with open(path) as f:
        return json.load(f)

print(f"ROLE={ROLE}")
print("HOST=" + sh("hostname"))
print("DATE_UTC=" + sh("date -u +%Y-%m-%dT%H:%M:%SZ"))
print("DATE_IST=" + sh("TZ=Asia/Kolkata date +%Y-%m-%dT%H:%M:%S%z"))

if ROLE == "producer":
    print("--- IntelX.service ---")
    print(sh("systemctl show IntelX.service --property=ActiveState,SubState,MainPID,NRestarts,UnitFileState 2>&1"))
    print("SINCE=" + sh("systemctl show IntelX.service --property=ActiveEnterTimestamp 2>&1"))
    print("LISTEN8005=" + sh("ss -ltnp 2>/dev/null | grep -w 8005 || netstat -ltnp 2>/dev/null | grep -w 8005 || echo NO_LISTENER_FOUND"))
    print("HEALTHZ=" + sh("curl -s -o /dev/null -w 'code=%{http_code} time=%{time_total}s' --max-time 10 http://127.0.0.1:8005/healthz 2>&1"))
    h = sh("curl -s --max-time 10 http://127.0.0.1:8005/health 2>&1")
    print("HEALTH_BODY=" + h[:600])
    ob = "/opt/friday_universe/IntelX/data/watches/outbox.jsonl"
    print("OUTBOX_STAT=" + sh(f"stat -c 'lines_n/a size=%s mtime=%y' {ob} 2>&1; wc -l < {ob} 2>&1"))
    print("OUTBOX_MD5=" + sh(f"md5sum {ob} 2>&1"))
    try:
        lines = [json.loads(l) for l in open(ob) if l.strip()]
        scores = [e.get("score") for e in lines]
        print(f"OUTBOX_LINES={len(lines)} SCORES={scores} MAX={max(scores) if scores else None}")
        out["outbox_lines"] = len(lines); out["outbox_scores"] = scores
        out["outbox_md5"] = sh(f"md5sum {ob}").split()[0]
        newest = lines[-1] if lines else None
        print("OUTBOX_NEWEST=" + json.dumps(newest)[:400])
    except Exception as e:
        print(f"OUTBOX_PARSE_ERROR: {e}")
    ib = "/opt/friday_universe/IntelX/data/watches/instant_outbox.jsonl"
    print("INSTANT_OUTBOX_EXISTS=" + str(os.path.exists(ib)))
    sj = "/opt/friday_universe/IntelX/data/watches/state.json"
    print("STATE_JSON=" + sh(f"stat -c 'size=%s mtime=%y' {sj} 2>&1"))
    out["state_json_stat"] = sh(f"stat -c 'size=%s mtime=%y' {sj} 2>&1")

if ROLE == "consumer":
    print("--- FRIDAY.service ---")
    print(sh("systemctl show FRIDAY.service --property=ActiveState,SubState,MainPID,NRestarts,UnitFileState 2>&1"))
    print("SINCE=" + sh("systemctl show FRIDAY.service --property=ActiveEnterTimestamp 2>&1"))
    pid = sh("systemctl show FRIDAY.service --property=MainPID 2>&1").split("=", 1)[-1].strip()
    print("MAINPID=" + pid)
    print("HEALTH10000=" + sh("curl -s -o /dev/null -w 'code=%{http_code} time=%{time_total}s' --max-time 15 http://127.0.0.1:10000/health 2>&1"))
    env = {}
    try:
        raw = open(f"/proc/{pid}/environ", "rb").read().decode("utf-8", "replace")
        for kv in raw.split("\0"):
            if "=" in kv:
                k, v = kv.split("=", 1); env[k] = v
        print("ENV_READ_OK=true")
    except Exception as e:
        print(f"ENV_READ_OK=false ERROR={e}")
    for name in ["FRIDAY_PROACTIVE_INTELX_WATCH", "FRIDAY_PROACTIVE_WATCHER_ENABLED"]:
        print(f"{name}={env.get(name, '<ABSENT>')}")
    names = ["INTELX_URL", "INTELX_API_KEY", "FRIDAY_INTELX_URL", "FRIDAY_INTELX_API_KEY",
             "INTELX_WATCH_OUTBOX_URL", "INTELX_WATCH_API_KEY",
             "FRIDAY_DISPATCH_INTELX_AUTH_HEADER", "FRIDAY_DISPATCH_INTELX_API_KEY"]
    present = [n for n in names if n in env]
    print(f"INT060_NAMES_PRESENT={len(present)}/{len(names)} {present}")
    print(f"INT060_NAMES_MISSING={[n for n in names if n not in env]}")
    ds = "/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json"
    print("DRAINER_STAT=" + sh(f"stat -c 'size=%s mtime=%y' {ds} 2>&1"))
    try:
        d = jload(ds)
        print("DRAINER baseline_done=" + str(d.get("baseline_done")) + " offset=" + str(d.get("offset"))
              + " instant_baseline_done=" + str(d.get("instant_baseline_done"))
              + " instant_offset=" + str(d.get("instant_offset")))
        dk = d.get("delivered_keys", [])
        print(f"DRAINER delivered_keys={len(dk)} tail={[k[-12:] for k in dk[-3:]]}")
        print("DRAINER held=" + json.dumps(d.get("held"))[:300])
        print("DRAINER malformed_total=" + str(d.get("malformed_total")))
        al = d.get("alert_log", [])
        print(f"DRAINER alert_log_entries={len(al)}")
        for e in al[-4:]:
            print("DRAINER_ALERT_TAIL=" + json.dumps(e)[:300])
        out["drainer"] = {"baseline_done": d.get("baseline_done"), "offset": d.get("offset"),
                          "instant_offset": d.get("instant_offset"), "delivered": len(dk),
                          "held": d.get("held"), "malformed_total": d.get("malformed_total"),
                          "alert_log": len(al)}
    except Exception as e:
        print(f"DRAINER_READ_ERROR: {e}")

print("PROBE_DONE role=" + ROLE)
print("JSON=" + json.dumps(out))
