#!/usr/bin/env python3
"""M4 TASK-P22-504 prove probe, server 4: health (full body) + live ledger
state + fresh reconciler run against the applied merged book + forward P&L.
Read-only except the reconciler's own report file."""
import hashlib
import json
import os
import subprocess
import sys

SX = "/opt/friday_universe/Stratex"
LED = os.path.join(SX, "state/fill_ledger.jsonl")
out = {"steps": []}

def step(name, ok, detail=""):
    out["steps"].append({"name": name, "ok": ok, "detail": str(detail)[:600]})
    if not ok:
        out["ABORTED"] = name
        print(json.dumps(out, indent=2))
        sys.exit(1)

def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def sh(cmd, timeout=30):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout.strip(), r.stderr.strip()[:300]

# Health, full body, parsed
rc, so, se = sh("curl -s -m 15 http://127.0.0.1:8003/health")
hj = json.loads(so)
step("health-status-ok", hj.get("status") == "ok", hj.get("status"))
step("health-engine-healthy", hj.get("engine_healthy") is True, hj.get("engine_healthy"))
out["health"] = {"open_positions": hj.get("open_positions"),
                 "unrealized": hj.get("unrealized_pnl"),
                 "balance": hj.get("daemon_balance")}
rc, so, se = sh("systemctl show Stratex-Daemon.service --property=MainPID,ActiveState,SubState")
step("daemon-276918", "MainPID=276918" in so and "ActiveState=active" in so, so)

# Live ledger state (independent re-read)
with open(LED) as f:
    rows = [json.loads(l) for l in f if l.strip()]
step("ledger-md5", md5(LED) == "1d4f61b87023ca4b0e8ed7413f8699d1", md5(LED))
step("ledger-rows", len(rows) == 96, len(rows))
net = round(sum(r.get("net_pnl", 0) or 0 for r in rows), 4)
step("ledger-net", net == 73.9427, net)
step("backup-exists", os.path.exists(
    "/opt/friday_universe/Stratex/state/fill_ledger.jsonl.bak-20261203T141224Z"),
    "bak-20261203T141224Z")
# Forward P&L from the live ledger, independently computed
win_start = "2026-11-15T11:29:49+05:30"
wrows = [r for r in rows if str(r.get("recorded_at", "")) >= "2026-11-15T11:29:49+00:00"]
out["forward_pnl"] = {
    "all_time_net": net,
    "window_rows": len(wrows),
    "window_net": round(sum(r.get("net_pnl", 0) or 0 for r in wrows), 4),
    "by_lane": {},
    "by_venue": {},
}
for r in rows:
    lane = r.get("lane") or "(none)"
    out["forward_pnl"]["by_lane"][lane] = round(
        out["forward_pnl"]["by_lane"].get(lane, 0) + (r.get("net_pnl", 0) or 0), 4)
    ven = r.get("venue") or "(none)"
    out["forward_pnl"]["by_venue"][ven] = round(
        out["forward_pnl"]["by_venue"].get(ven, 0) + (r.get("net_pnl", 0) or 0), 4)

# Fresh reconciler run against the applied book
r = subprocess.run(
    ["/opt/friday_universe/venv/bin/python", "-u",
     "scripts/daily_fill_ledger_reconciliation.py",
     "--env-file", "/opt/friday_universe/Stratex/.env"],
    cwd=SX, capture_output=True, text=True, timeout=110,
)
step("reconciler-rc0", r.returncode == 0, r.returncode)
out["reconciler_log"] = r.stdout.strip()[-600:]
rep = os.path.join(SX, "state/reconciliation/daily_2026-12-03.json")
out["report_md5"] = md5(rep)
with open(rep) as f:
    rj = json.load(f)
out["report"] = {
    "run_at_utc": rj.get("run_at_utc"),
    "status": rj.get("status"),
    "errors": rj.get("errors"),
    "ledger": rj.get("ledger"),
    "matching": rj.get("matching"),
    "missing_closes": {
        "count": rj.get("missing_closes", {}).get("count"),
        "realized_pnl": rj.get("missing_closes", {}).get("realized_pnl"),
        "orders": [
            {"symbol": o.get("symbol"), "order_id": o.get("order_id"),
             "realized_pnl": o.get("realized_pnl")}
            for o in rj.get("missing_closes", {}).get("orders", [])
        ],
    },
    "aged_out_carry": {"count": rj.get("aged_out_carry", {}).get("count"),
                       "realized_pnl": rj.get("aged_out_carry", {}).get("realized_pnl")},
    "window_identity": rj.get("window_identity"),
    "forward_window": rj.get("forward_window"),
    "venue_account": rj.get("venue_account"),
    "new_resets": rj.get("new_resets"),
}
step("report-reconciled", rj.get("status") == "RECONCILED", rj.get("status"))
step("report-errors-empty", rj.get("errors") == [], rj.get("errors"))
# Ledger md5 unchanged by the reconciler run (read-only on ledger)
step("ledger-md5-after-run", md5(LED) == "1d4f61b87023ca4b0e8ed7413f8699d1", md5(LED))
print(json.dumps(out, indent=2))
