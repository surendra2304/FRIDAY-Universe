#!/usr/bin/env python3
"""TASK-P22-491 merge probe (Muse 4) — reconcile diverged per-host ledgers.

Runs ON Stratex-Server (server 4) via bridge run_shell.
Venue: Binance Futures DEMO ONLY (demo-fapi.binance.com). Read-only on the
venue (signed GETs only — the DemoFuturesReader below is copied from the
merged STR-044 reconciler Stratex/scripts/daily_fill_ledger_reconciliation.py,
which has no POST/DELETE/PUT method; fail-closed unless BINANCE_ENV=demo,
BINANCE_KEY_TYPE=ed25519, TRADING_MODE != LIVE). No order placed, cancelled
or modified. Read-only on both ledgers (the S1 ledger digest is embedded
from the first-hand S1 read this run; the S4 ledger is read from disk).
Writes ONLY /tmp/p22491_* (merged book + merge record). The live S4 ledger
file is NOT modified by this script.

Merge rule (from the board acceptance + the live diff):
- S1's 4 broker SL/TP closes (rows 80-83 on S1, all net 0.0, empty order_id,
  recorded Dec 3 05:59-09:40 UTC) each pair with an S4 placeholder row for
  the SAME close (same symbol/side/qty/entry/strategy; different sampled
  exit price, seconds apart). Appending the S1 rows would double-count the
  closes, so the merge RESOLVES each pair to venue truth: one row per close
  carrying the venue fill's order_id, VWAP exit price, fill time,
  realized P&L and commission.
- The same treatment covers the ALGOUSDT close S1 missed (S4 placeholder
  only, same window, same shape) — disclosed separately, same rule.
- The LTCUSDT G1 gap (order 1615011544, Nov 27) is NOT resolved here: it
  predates the double-booking window and is already tracked as a standing
  item (stale discrepancy alert latched). It stays the 1 remaining missing
  close after the merge.
"""
import base64
import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

S4_LEDGER = Path("/opt/friday_universe/Stratex/state/fill_ledger.jsonl")
ENV_FILE = Path("/opt/friday_universe/Stratex/.env")
OUT_BOOK = Path("/tmp/p22491_merged_fill_ledger.jsonl")
OUT_RECORD = Path("/tmp/p22491_merge_record.json")
VENUE_BASE_URL = "https://demo-fapi.binance.com"
S4_LEDGER_MD5 = "9966c195cd70a4bcf2ec0bca9deffa09"  # frozen since run 6 (TP1)

# S1-only rows (first-hand S1 digest read this run: 84 rows, md5
# d16f045b031f0d26cfaff31f43fc5da7; rows 80-83). These name the 4 closes.
S1_ROWS = [
    {"symbol": "ETHUSDT", "side": "LONG", "qty": "0.111", "entry": "1681.3",
     "exit": "1662.73587209", "net": "0.0", "reason": "SL_TP_BROKER",
     "order_id": "", "recorded": "2026-12-03T05:59:14.046421+00:00",
     "strategy": "strategy_ha_trend_one_candle_4h", "lane": "FORWARD_TEST"},
    {"symbol": "XLMUSDT", "side": "SHORT", "qty": "1792.0", "entry": "0.13436",
     "exit": "0.12255", "net": "0.0", "reason": "SL_TP_BROKER",
     "order_id": "", "recorded": "2026-12-03T05:59:15.736195+00:00",
     "strategy": "strategy_donchian_turtle_n20_b26_4h", "lane": "FORWARD_TEST"},
    {"symbol": "BTCUSDT", "side": "LONG", "qty": "0.0025", "entry": "59889.32",
     "exit": "59524.0", "net": "0.0", "reason": "SL_TP_BROKER",
     "order_id": "", "recorded": "2026-12-03T09:22:56.257330+00:00",
     "strategy": "strategy_bar_patterns_inside_bar_4h", "lane": "FORWARD_TEST"},
    {"symbol": "VETUSDT", "side": "LONG", "qty": "40580.0", "entry": "0.004618",
     "exit": "0.0046506", "net": "0.0", "reason": "SL_TP_BROKER",
     "order_id": "", "recorded": "2026-12-03T09:40:12.100971+00:00",
     "strategy": "strategy_ha_trend_two_candle_4h", "lane": "FORWARD_TEST"},
]

# Venue order_ids for the 5 resolves (fresh run-7 reconciler report,
# missing_closes, 2026-12-03T12:40:09Z). LTC 1615011544 deliberately absent.
TARGET_ORDERS = {
    "ETHUSDT": "16886751903",
    "XLMUSDT": "747977065",
    "BTCUSDT": "28706289859",
    "VETUSDT": "463431835",
    "ALGOUSDT": "434923700",
}
CLOSING_SIDE = {"LONG": "SELL", "SHORT": "BUY"}


def load_env_file(path):
    env = {}
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


class DemoFuturesReader:
    """Read-only Binance Demo Futures client (copied from the STR-044
    reconciler). GET only; fail-closed unless demo + Ed25519 + not LIVE."""

    def __init__(self, env_file):
        env = load_env_file(env_file)
        assert (env.get("BINANCE_ENV", "") or "").strip().lower() == "demo", "BINANCE_ENV != demo"
        assert (env.get("BINANCE_KEY_TYPE", "") or "").strip().lower() == "ed25519", "key type != ed25519"
        assert (env.get("TRADING_MODE", "") or "").strip().upper() != "LIVE", "TRADING_MODE LIVE"
        assert (env.get("LIVE_TRADING_ENABLED", "") or "").strip().lower() not in ("1", "true", "yes", "on"), "live enabled"
        self.api_key = env.get("BINANCE_API_KEY", "")
        key_path = env.get("BINANCE_PRIVATE_KEY_PATH", "")
        assert self.api_key and key_path, "BINANCE_API_KEY / BINANCE_PRIVATE_KEY_PATH missing"
        from cryptography.hazmat.primitives.serialization import load_pem_private_key
        with open(key_path, "rb") as fh:
            self._private_key = load_pem_private_key(fh.read(), password=None)
        self.base_url = VENUE_BASE_URL
        self._time_offset_ms = 0
        self._sync_time()

    def _sync_time(self):
        with urllib.request.urlopen(self.base_url + "/fapi/v1/time", timeout=20) as resp:
            server_time = json.loads(resp.read().decode())["serverTime"]
        self._time_offset_ms = int(server_time) - int(time.time() * 1000)

    def signed_get(self, path, params=None):
        query = dict(params or {})
        query["timestamp"] = int(time.time() * 1000) + self._time_offset_ms
        query["recvWindow"] = 5000
        qs = urllib.parse.urlencode(query, doseq=True)
        signature = base64.b64encode(self._private_key.sign(qs.encode("utf-8"))).decode("ascii")
        url = f"{self.base_url}{path}?{qs}&signature={urllib.parse.quote(signature, safe='')}"
        req = urllib.request.Request(url, headers={"X-MBX-APIKEY": self.api_key}, method="GET")
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())

    def user_trades(self, symbol):
        return self.signed_get("/fapi/v1/userTrades", {"symbol": symbol, "limit": 1000})


def main():
    rec = {"started_at": datetime.now(timezone.utc).isoformat(), "resolutions": [],
           "errors": []}
    raw = S4_LEDGER.read_bytes()
    md5 = hashlib.md5(raw).hexdigest()
    print("S4 ledger md5:", md5, "expected:", S4_LEDGER_MD5, "MATCH" if md5 == S4_LEDGER_MD5 else "MISMATCH")
    assert md5 == S4_LEDGER_MD5, "S4 ledger moved since run 6 — stop, do not merge a moving target"
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    print("S4 ledger rows:", len(rows), "net:", round(sum(r.get("net_pnl", 0) or 0 for r in rows), 4))
    rec["s4_rows"] = len(rows)
    rec["s4_net"] = round(sum(r.get("net_pnl", 0) or 0 for r in rows), 4)

    reader = DemoFuturesReader(ENV_FILE)
    print("venue client: demo-fapi, Ed25519, GET-only")

    # Pair each S1 row with its S4 placeholder (same close, sampled exit).
    def find_placeholder(s1):
        cands = [r for r in rows
                 if r.get("symbol") == s1["symbol"] and r.get("side") == s1["side"]
                 and abs(float(r.get("qty")) - float(s1["qty"])) < 1e-9
                 and abs(float(r.get("entry_price")) - float(s1["entry"])) < 1e-9
                 and r.get("exit_reason") == "SL_TP_BROKER" and not r.get("order_id")
                 and (r.get("net_pnl", 0) or 0) == 0.0]
        return cands

    resolved_idx = {}
    for s1 in S1_ROWS:
        cands = find_placeholder(s1)
        print(f"pair {s1['symbol']}: S4 placeholder candidates: {len(cands)}")
        assert len(cands) == 1, f"expected exactly 1 S4 placeholder for {s1['symbol']}, got {len(cands)}"
        ph = cands[0]
        rec["resolutions"].append({"s1_row": s1, "s4_placeholder": ph,
                                  "venue_order_id": TARGET_ORDERS[s1["symbol"]]})
    # ALGO: S4-only placeholder, same window/shape (S1 missed it entirely).
    algo = [r for r in rows if r.get("symbol") == "ALGOUSDT" and r.get("side") == "SHORT"
            and abs(float(r.get("qty")) - 2293.4) < 1e-9 and r.get("exit_reason") == "SL_TP_BROKER"
            and not r.get("order_id") and (r.get("net_pnl", 0) or 0) == 0.0]
    print("ALGO S4 placeholder candidates:", len(algo))
    assert len(algo) == 1
    rec["resolutions"].append({"s1_row": None, "s4_placeholder": algo[0],
                               "venue_order_id": TARGET_ORDERS["ALGOUSDT"],
                               "note": "S4-only placeholder; S1 daemon missed this close"})

    # Resolve each against the venue fill.
    for res in rec["resolutions"]:
        sym = res["s4_placeholder"]["symbol"]
        oid = res["venue_order_id"]
        trades = reader.user_trades(sym)
        fills = [t for t in trades if str(t.get("orderId")) == oid]
        print(f"{sym} order {oid}: fills {len(fills)}")
        assert len(fills) == 1, f"expected exactly 1 fill for {sym} order {oid}, got {len(fills)}"
        f = fills[0]
        ph = res["s4_placeholder"]
        assert str(f.get("side")) == CLOSING_SIDE[ph["side"]], f"fill side {f.get('side')} != closing side for {ph['side']}"
        assert abs(float(f.get("qty")) - float(ph["qty"])) < 1e-9, "fill qty != row qty"
        fill_price = float(f.get("price"))
        fill_time_s = int(f.get("time")) / 1000.0
        realized = float(f.get("realizedPnl"))
        commission = float(f.get("commission"))
        # Cross-check the derived exit against the fill price.
        entry = float(ph["entry_price"])
        qty = float(ph["qty"])
        direction = 1.0 if ph["side"] == "LONG" else -1.0
        derived_exit = entry + direction * realized / qty
        print(f"  fill price {fill_price} derived_exit {derived_exit:.8f} "
              f"diff {abs(fill_price - derived_exit):.8g} realized {realized} commission {commission}")
        assert abs(fill_price - derived_exit) < max(1e-6, 0.002 * abs(fill_price)), "fill price != derived exit"
        res["venue_fill"] = {"orderId": oid, "price": fill_price, "qty": float(f.get("qty")),
                             "side": f.get("side"), "time_ms": int(f.get("time")),
                             "realizedPnl": realized, "commission": commission,
                             "quoteQty": float(f.get("quoteQty", 0) or 0)}
        res["merged_row"] = dict(ph)
        res["merged_row"].update({
            "exit_price": fill_price,
            "exit_time": fill_time_s,
            "order_id": oid,
            "gross_pnl": realized,
            "fees": commission,
            "net_pnl": round(realized - commission, 8),
        })
        # The S1 sampled exit vs the venue fill (double-booking proof).
        if res["s1_row"]:
            res["s1_sampled_exit"] = float(res["s1_row"]["exit"])
            res["s4_sampled_exit"] = float(ph["exit_price"])
        print(f"  MERGED {sym}: placeholder exit {ph['exit_price']} -> venue {fill_price}; "
              f"net 0.0 -> {res['merged_row']['net_pnl']}")

    # Build the merged book: same order, placeholders replaced in place.
    by_id = {id(r): r for r in rows}
    merged = []
    replaced = 0
    for r in rows:
        rep = None
        for res in rec["resolutions"]:
            if res["s4_placeholder"] is r:
                rep = res["merged_row"]
                break
        if rep is not None:
            merged.append(rep)
            replaced += 1
        else:
            merged.append(r)
    print("replaced placeholders:", replaced)
    assert replaced == 5
    merged_net = round(sum(r.get("net_pnl", 0) or 0 for r in merged), 4)
    print("merged rows:", len(merged), "net:", merged_net, "(was", rec["s4_net"], ")")
    rec["merged_rows"] = len(merged)
    rec["merged_net"] = merged_net
    rec["merged_delta"] = round(merged_net - rec["s4_net"], 4)

    with open(OUT_BOOK, "w", encoding="utf-8") as fh:
        for r in merged:
            fh.write(json.dumps(r) + "\n")
    with open(OUT_RECORD, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2)
    print("wrote", OUT_BOOK, "md5", hashlib.md5(OUT_BOOK.read_bytes()).hexdigest())
    print("wrote", OUT_RECORD)
    rec["finished_at"] = datetime.now(timezone.utc).isoformat()
    with open(OUT_RECORD, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2)


if __name__ == "__main__":
    main()
