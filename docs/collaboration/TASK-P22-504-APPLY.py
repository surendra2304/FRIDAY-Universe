#!/usr/bin/env python3
"""M4 TASK-P22-504 apply probe, server 4 (Stratex-Server): apply the filed
merged book to the live canonical ledger. FAILS CLOSED on any bad precondition.
Steps: precondition gates -> download filed book from PR #3449 branch ->
md5 gate -> backup live ledger -> cp merged book over live path (same inode)
-> verify live md5/rows/net -> daemon + health post-checks. No reconciler
run here (separate prove probe); no daemon restart; no trades."""
import hashlib
import json
import os
import subprocess
import sys

SX = "/opt/friday_universe/Stratex"
LED = os.path.join(SX, "state/fill_ledger.jsonl")
EXPECTED_LIVE_MD5 = "9966c195cd70a4bcf2ec0bca9deffa09"
EXPECTED_BOOK_MD5 = "1d4f61b87023ca4b0e8ed7413f8699d1"
BOOK_URL = ("https://raw.githubusercontent.com/surendra2304/FRIDAY-Universe/"
            "muse4/task-p22-491-stratex-ledger-reconciliation/"
            "docs/collaboration/TASK-P22-491-MERGED-BOOK.jsonl")
out = {"steps": []}

def step(name, ok, detail=""):
    out["steps"].append({"name": name, "ok": ok, "detail": str(detail)[:800]})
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
    return r.returncode, r.stdout.strip()[:1000], r.stderr.strip()[:300]

# --- Preconditions ---
rc, so, se = sh("pgrep -af 'daily_fill_ledger' | grep -v pgrep | head")
step("no-reconciler-running", rc != 0 or so == "", so)
with open(LED) as f:
    live_rows = [json.loads(l) for l in f if l.strip()]
step("live-ledger-md5", md5(LED) == EXPECTED_LIVE_MD5, md5(LED))
step("live-ledger-rows", len(live_rows) == 96, len(live_rows))
step("live-ledger-net", round(sum(r.get("net_pnl", 0) or 0 for r in live_rows), 4) == 84.2908,
     round(sum(r.get("net_pnl", 0) or 0 for r in live_rows), 4))
rc, so, se = sh("systemctl show Stratex-Daemon.service --property=MainPID,ActiveState,SubState")
step("daemon-single", "MainPID=276918" in so and "ActiveState=active" in so, so)

# --- Download filed book + md5 gate ---
stamp = subprocess.run(["date", "-u", "+%Y%m%dT%H%M%SZ"],
                       capture_output=True, text=True).stdout.strip()
book_path = f"/tmp/p22504_merged_book_{stamp}.jsonl"
rc, so, se = sh(f"curl -fsSL -m 60 -o {book_path} '{BOOK_URL}'")
step("download-book", rc == 0 and os.path.exists(book_path), f"rc={rc} {se}")
step("book-md5-gate", md5(book_path) == EXPECTED_BOOK_MD5, md5(book_path))
with open(book_path) as f:
    book_rows = [json.loads(l) for l in f if l.strip()]
step("book-rows", len(book_rows) == 96, len(book_rows))
step("book-net", round(sum(r.get("net_pnl", 0) or 0 for r in book_rows), 4) == 73.9427,
     round(sum(r.get("net_pnl", 0) or 0 for r in book_rows), 4))

# --- Backup live ledger ---
bak_path = os.path.join(SX, f"state/fill_ledger.jsonl.bak-{stamp}")
rc, so, se = sh(f"cp {LED} {bak_path}")
step("backup-cp", rc == 0 and os.path.exists(bak_path), f"rc={rc} {se}")
step("backup-md5", md5(bak_path) == EXPECTED_LIVE_MD5, md5(bak_path))
out["backup_path"] = bak_path

# --- Apply: cp merged book over live path (same inode, keeps perms/owner) ---
rc, so, se = sh(f"cp {book_path} {LED}")
step("apply-cp", rc == 0, f"rc={rc} {se}")
step("live-md5-after", md5(LED) == EXPECTED_BOOK_MD5, md5(LED))
with open(LED) as f:
    new_rows = [json.loads(l) for l in f if l.strip()]
step("live-rows-after", len(new_rows) == 96, len(new_rows))
step("live-net-after", round(sum(r.get("net_pnl", 0) or 0 for r in new_rows), 4) == 73.9427,
     round(sum(r.get("net_pnl", 0) or 0 for r in new_rows), 4))
step("live-last-row", new_rows[-1].get("symbol") == "WIFUSDT"
     and str(new_rows[-1].get("order_id")) == "354391320",
     f"{new_rows[-1].get('symbol')} {new_rows[-1].get('order_id')}")
# The 5 venue-resolved rows carry order_ids now
resolved = [r for r in new_rows if str(r.get("order_id")) in
            ("16886751903", "747977065", "28706289859", "463431835", "434923700")]
step("resolved-rows-present", len(resolved) == 5, len(resolved))

# --- Daemon + health post-checks ---
rc, so, se = sh("systemctl show Stratex-Daemon.service --property=MainPID,ActiveState,SubState")
step("daemon-alive-after", "MainPID=276918" in so and "ActiveState=active" in so, so)
rc, so, se = sh("curl -s -m 15 http://127.0.0.1:8003/health | head -c 400")
step("health-200-after", rc == 0 and '"status":"ok"' in so, so[:200])
out["applied_book_md5"] = EXPECTED_BOOK_MD5
out["stamp"] = stamp
print(json.dumps(out, indent=2))
