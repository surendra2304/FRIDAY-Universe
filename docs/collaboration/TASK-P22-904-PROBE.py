#!/usr/bin/env python3
"""TASK-P22-904 (Stratex run 45) LIVE PROBE — run on Stratex-Server (server 4).
Read-only trial-counter + fresh-fill probe, same contract as run 42
(TASK-P22-884, TP8, PR #3918) and run 29 (TASK-P22-865, X1, PR #3920):
daemon, :8003 /health, heartbeat, trial counter, experiments log,
fill ledger (rows/md5/mtime + last rows in full), decl_0044 mentions.
No order placed, cancelled or modified; no daemon state changed.
Values are recorded as observed — the script FAILS CLOSED (exit 1) only
on unreadable state, never on a changed value (a change is a finding).
Writes /tmp/p22904_probe.json + prints a compact summary.
Refuses to run if /tmp/p22904_probe.json already exists.
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

SX = "/opt/friday_universe/Stratex"
REC = os.path.join(SX, "testnet_trade_ledger.jsonl")
RP = os.path.join(SX, "state/realized_pnl.json")
ARTIFACT = "/tmp/p22904_probe.json"
LED = os.path.join(SX, "state/fill_ledger.jsonl")
CTR = os.path.join(SX, "self_experiments_data/trial_counter.json")
EXP = os.path.join(SX, "self_experiments_data/experiments.jsonl")
HB = os.path.join(SX, "state/daemon_heartbeat.json")

if os.path.exists(ARTIFACT):
    print(json.dumps({"ok": False, "error": "artifact already exists, refusing re-run"}))
    sys.exit(1)

out = {"task": "TASK-P22-904", "run": 45, "steps": [],
       "probe_at": datetime.now(timezone.utc).isoformat()}


def step(name, ok, detail=""):
    out["steps"].append({"name": name, "ok": bool(ok), "detail": str(detail)[:600]})
    if not ok:
        out["ABORTED"] = name
        print(json.dumps(out, indent=2))
        sys.exit(1)
    return ok


def sh(cmd, timeout=30):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout.strip(), r.stderr.strip()[:300]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def rows_of(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


# Daemon + health
rc, so, se = sh("systemctl show Stratex-Daemon.service --property=MainPID,ActiveState,SubState,NRestarts")
step("daemon-active", "ActiveState=active" in so, so)
out["daemon"] = so
rc, so, se = sh("systemctl show Stratex.service --property=MainPID,ActiveState,SubState,NRestarts")
step("stratex-service-active", "ActiveState=active" in so, so)
out["stratex_service"] = so
rc, so, se = sh("curl -s -m 15 -w '\n%{time_total}' http://127.0.0.1:8003/health")
step("health-200", rc == 0 and so.startswith("{"), f"rc={rc} len={len(so)}")
*body_lines, elapsed = so.rsplit("\n", 1)
hj = json.loads("\n".join(body_lines))
step("health-status-ok", hj.get("status") == "ok", hj.get("status"))
out["health"] = hj
out["health_elapsed_s"] = elapsed

# Heartbeat
with open(HB) as f:
    hb = json.load(f)
step("heartbeat-parse", isinstance(hb, dict) and hb.get("status") == "RUNNING", hb.get("status"))
out["heartbeat"] = hb

# Trial counter
with open(CTR) as f:
    ctr = json.load(f)
step("counter-parse", isinstance(ctr, dict) and "value" in ctr, str(ctr)[:200])
out["trial_counter"] = ctr

# Experiments log
exp_rows = rows_of(EXP)
step("experiments-rows", len(exp_rows) > 0, len(exp_rows))
out["experiments"] = {"rows": len(exp_rows), "bytes": os.path.getsize(EXP),
                      "md5": md5(EXP), "mtime": os.path.getmtime(EXP),
                      "last_rows": exp_rows[-2:]}

# Fill ledger
led_rows = rows_of(LED)
step("ledger-rows", len(led_rows) > 0, len(led_rows))
net = round(sum(r.get("net_pnl", 0) or 0 for r in led_rows), 4)
out["ledger"] = {"rows": len(led_rows), "bytes": os.path.getsize(LED),
                 "md5": md5(LED), "mtime": os.path.getmtime(LED),
                 "net_pnl_sum": net,
                 "last_rows": led_rows[-3:],
                 "first_row_time": led_rows[0].get("recorded_at") or led_rows[0].get("timestamp"),
                 "last_row_time": led_rows[-1].get("recorded_at") or led_rows[-1].get("timestamp")}

# decl_0044 mentions (counts only)
rc, so, se = sh(f"grep -c 'decl_0044' {LED} || true")
out["decl_0044_ledger_mentions"] = int(so) if so.isdigit() else None
rc, so, se = sh(f"grep -c 'decl_0044' {EXP} || true")
out["decl_0044_experiments_mentions"] = int(so) if so.isdigit() else None

# Reconciliation ledger (run-43 evidence shape) + realized P&L
rec_rows = rows_of(REC)
step("reconciliation-rows", len(rec_rows) > 0, len(rec_rows))
pnl_key = next((k for k in ("net_pnl", "pnl", "realized_pnl", "profit")
                if rec_rows and k in rec_rows[-1]), None)
rec_net = round(sum(r.get(pnl_key, 0) or 0 for r in rec_rows), 4) if pnl_key else None
out["reconciliation"] = {"rows": len(rec_rows), "bytes": os.path.getsize(REC),
                         "md5": md5(REC), "mtime": os.path.getmtime(REC),
                         "pnl_key": pnl_key, "net_pnl_sum": rec_net,
                         "last_rows": rec_rows[-3:],
                         "last_row_time": rec_rows[-1].get("recorded_at") or rec_rows[-1].get("timestamp") or rec_rows[-1].get("exit_time")}
with open(RP) as f:
    rp = json.load(f)
step("realized-pnl-parse", isinstance(rp, dict), str(rp)[:200])
out["realized_pnl"] = rp

out["ok"] = True
with open(ARTIFACT, "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps({"ok": True, "probe_at": out["probe_at"],
                  "daemon": out["daemon"],
                  "health_positions": hj.get("open_positions"),
                  "health_balance": hj.get("daemon_balance"),
                  "health_unrealized": hj.get("unrealized_pnl"),
                  "scan_count": hb.get("scan_count"),
                  "trial_counter": ctr.get("value"),
                  "experiments_rows": out["experiments"]["rows"],
                  "experiments_md5": out["experiments"]["md5"][:12],
                  "ledger_rows": out["ledger"]["rows"],
                  "ledger_md5": out["ledger"]["md5"][:12],
                  "ledger_net": net,
                  "reconciliation_rows": out["reconciliation"]["rows"],
                  "reconciliation_md5": out["reconciliation"]["md5"][:12],
                  "reconciliation_net": rec_net,
                  "realized_pnl": rp}))
