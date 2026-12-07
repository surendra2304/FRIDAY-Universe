#!/usr/bin/env python3
"""TASK-P22-218 re-proof probe part 2 (Muse TP4, 2026-12-07).
Byte-level first-87 investigation + receipt slices + closing re-check.
Read-only."""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22218_receipt.json"))

raw = open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()
parts = raw.split(b"\n")
first87_raw = b"\n".join(parts[:87]) + b"\n"
print("SHA87-RAWBYTES %s" % hashlib.sha256(first87_raw).hexdigest()[:12])
first88_raw = b"\n".join(parts[:88]) + b"\n"
print("SHA88-RAWBYTES %s (run36 full-file sha was 4f5a98d9c8cf)" % hashlib.sha256(first88_raw).hexdigest()[:12])
first121_raw = b"\n".join(parts[:121]) + b"\n"
print("SHA121-RAWBYTES %s (run30 full-file sha was 3af9c1118f17)" % hashlib.sha256(first121_raw).hexdigest()[:12])
print("FILE-ENDS-NEWLINE %s total_lines_split=%d" % (raw.endswith(b"\n"), len(parts)))
print("LINE87-END %r" % parts[86][-80:])
print("LINE1 %r" % parts[0][:200])

bak_raw = open(os.path.join(S, "fill_ledger.jsonl.bak-20261203T141224Z"), "rb").read()
bparts = bak_raw.split(b"\n")
bak87_raw = b"\n".join(bparts[:87]) + b"\n"
print("BAK-SHA87 %s bak_rows_split=%d" % (hashlib.sha256(bak87_raw).hexdigest()[:12], len(bparts)))
bak87_md5 = hashlib.md5(bak87_raw).hexdigest()
print("BAK-MD5-87 %s (filed run35 ledger md5 was 7e608dc279b063bb1a0e56308c06c1bd)" % bak87_md5)
print("BAK-SHA87-FULL %s (filed run35 ledger sha256 was d53bd5408ba5...)" % hashlib.sha256(bak87_raw).hexdigest())
cur87_md5 = hashlib.md5(first87_raw).hexdigest()
print("CUR-MD5-87 %s (current bytes differ: Dec-3 rewrite reformatted separators)" % cur87_md5)

live = [json.loads(x) for x in parts[:87] if x.strip()]
bak = [json.loads(x) for x in bparts[:87] if x.strip()]
diff = [i+1 for i in range(min(len(live), len(bak))) if live[i] != bak[i]]
print("PARSED-DIFF live87-vs-bak87 rows=%s" % diff)
for i in diff[:10]:
    print("ROW %d live=%s" % (i, json.dumps(live[i-1])[:300]))
    print("ROW %d bak =%s" % (i, json.dumps(bak[i-1])[:300]))
cur = [json.loads(x) for x in parts if x.strip()]
bakall = [json.loads(x) for x in bparts if x.strip()]
d96 = [(i+1, bakall[i].get("symbol"), bakall[i].get("net_pnl"), cur[i].get("net_pnl"))
       for i in range(min(len(bakall), 96)) if bakall[i] != cur[i]]
print("DIFF96 changed=%d %s" % (len(d96), d96))
print("BACKUPDIFF %s" % json.dumps(R["backup_diff"])[:900])

d = R["latest_daily"]["summary"]
print("DAILY file=%s" % R["latest_daily"]["file"])
for k in ["status", "residual", "tolerance", "errors", "generated_at", "run_at_utc", "date"]:
    if k in d:
        print("DAILY %s=%s" % (k, json.dumps(d[k])[:400]))
for k in ["matching", "window_identity", "venue_gap", "venue_vs_ledger", "gaps", "unmatched", "reconciliation", "summary", "venue_account", "open_positions", "unmatched_zero_realized_fills", "aged_out_carry", "aged_out_unconfirmed", "resets_detected", "new_resets", "income_since_reset", "forward_window", "missing_closes"]:
    if k in d:
        print("DAILY[%s] %s" % (k, json.dumps(d[k])[:900]))
print("DAILY topkeys=%s" % list(d.keys()))

sc = R["forward_scorecard"]
print("SC topkeys=%s" % list(sc.keys()))
def walk(o, path=""):
    if isinstance(o, dict):
        if "unexplained" in o:
            print("SC unexplained@%s %s" % (path, json.dumps(o)[:800]))
        for k, v in o.items():
            walk(v, path + "/" + str(k))
walk(sc)
for k in ["binance_futures", "binance", "venues", "generated_at", "generated"]:
    if k in sc:
        print("SC[%s] %s" % (k, json.dumps(sc[k])[:1500]))
print("SC equity=%s" % json.dumps(sc.get("account_equity", sc.get("equity")))[:300])
hb = R["heartbeat"]
print("HB pid=%s status=%s scans=%s open=%s unrealised=%s equity=%s ts=%s" % (
    hb.get("pid"), hb.get("status"), hb.get("scan_count"),
    hb.get("open_positions", hb.get("open")), hb.get("unrealised", hb.get("unrealized")),
    hb.get("equity", hb.get("total_equity")), hb.get("timestamp")))
print("HB full-tail %s" % json.dumps(hb)[:900])

raw2 = open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()
print("CLOSING rows=%d sha=%s (probe1 values above)" % (
    len([x for x in raw2.decode().splitlines() if x.strip()]),
    hashlib.sha256(raw2).hexdigest()[:12]))
