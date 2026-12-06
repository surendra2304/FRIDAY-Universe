#!/usr/bin/env python3
"""TASK-P22-532 venue-governed probe (read-only on live state).

Independently re-verifies the 3 reconciler missing closes (run 11,
daily_2026-12-03.json) with FRESH venue reads via the deployed
reconciler's own DemoFuturesReader (signed GETs, demo only):
  - userTrades per symbol -> group by orderId -> realized P&L / VWAP
  - income REALIZED_PNL since the Nov-14 reset -> window identity check
  - entry-leg corroboration for an honest entry_price where identifiable
Then builds the reconciled-book candidate (live ledger 96 rows + 3
venue-governed rows) and a classification record, all under /tmp/p22532.
Writes NOTHING to live Stratex state.
"""
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RECON = Path("/opt/friday_universe/Stratex/scripts/daily_fill_ledger_reconciliation.py")
ENV = Path("/opt/friday_universe/Stratex/.env")
LEDGER = Path("/opt/friday_universe/Stratex/state/fill_ledger.jsonl")
OUT = Path("/tmp/p22532")
OUT.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location("p22532_recon", RECON)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

TARGETS = {
    # order_id: (symbol, expected realized, expected qty, expected side, fills, first_fill_ms)
    "1615011544": ("LTCUSDT", -9.4149, 5.706, "BUY", 1, 1795746384067),
    "435073458": ("ALGOUSDT", 39.5674, 2021.3, "SELL", 1, 1796302975079),
    "463549828": ("VETUSDT", -10.1786, 55621.0, "BUY", 1, 1796308210087),
}
# run-11 window identity (daily_2026-12-03.json, run 11, 17:25:02Z)
EXPECT_VENUE_REALIZED = -70.329

reader = mod.DemoFuturesReader(ENV)
now_iso = datetime.now(timezone.utc).isoformat()

result = {"probe": "TASK-P22-532 venue-governed probe", "run_at_utc": now_iso,
          "targets": {}, "income": {}, "classification": [], "book": {}}

for order_id, (symbol, exp_pnl, exp_qty, exp_side, exp_fills, exp_t) in TARGETS.items():
    trades = reader.user_trades(symbol)
    orders = reader.all_orders(symbol)
    groups = mod.group_venue_orders({symbol: trades}, {symbol: orders})
    g = groups.get(f"{symbol}:{order_id}")
    entry = {"order_id": order_id, "symbol": symbol}
    if g is None:
        entry.update({"status": "NOT_FOUND_ON_VENUE", "verdict": "UNRECONCILABLE",
                      "cause": "order absent from fresh userTrades/allOrders"})
        result["targets"][order_id] = entry
        continue
    fills = g.get("fills") or []
    vwap = mod._order_vwap(fills)
    entry.update({
        "status": g.get("status"), "side": g.get("side"),
        "qty": g.get("qty"), "realized_pnl": g.get("realized_pnl"),
        "commission": g.get("commission"), "fills": len(fills),
        "vwap": round(vwap, 8),
        "first_fill_time": min(int(f.get("time") or 0) for f in fills),
        "last_fill_time": max(int(f.get("time") or 0) for f in fills),
        "fill_detail": [
            {"id": str(f.get("id")), "price": mod._finite(f.get("price")),
             "qty": mod._finite(f.get("qty")),
             "realizedPnl": mod._finite(f.get("realizedPnl")),
             "commission": mod._finite(f.get("commission")),
             "time": int(f.get("time") or 0)} for f in fills],
        "expected": {"realized_pnl": exp_pnl, "qty": exp_qty, "side": exp_side,
                     "fills": exp_fills, "first_fill_time": exp_t},
    })
    checks = {
        "status_FILLED": g.get("status") == "FILLED",
        "side_match": g.get("side") == exp_side,
        "qty_match": abs(g.get("qty", 0) - exp_qty) < 1e-6,
        "realized_match": abs(g.get("realized_pnl", 0) - exp_pnl) < 0.005,
        "fills_match": len(fills) == exp_fills,
        "time_match": min(int(f.get("time") or 0) for f in fills) == exp_t,
    }
    entry["checks"] = checks
    # Implied entry price from venue gross: short close (BUY): entry = exit + pnl/qty;
    # long close (SELL): entry = exit - pnl/qty. (realizedPnl is gross of commission.)
    qty = g.get("qty") or 0.0
    pnl = g.get("realized_pnl") or 0.0
    if exp_side == "BUY":
        implied_entry = vwap + pnl / qty if qty else 0.0
        entry_side = "SELL"
    else:
        implied_entry = vwap - pnl / qty if qty else 0.0
        entry_side = "BUY"
    entry["implied_entry_price"] = round(implied_entry, 8)
    # Entry-leg corroboration: opposite-side fills before the close whose
    # qty sums to the close qty (within 1%), preferring the latest fills.
    close_t = min(int(f.get("time") or 0) for f in fills)
    cands = [f for f in trades
             if str(f.get("side")) == entry_side and int(f.get("time") or 0) < close_t]
    cands.sort(key=lambda f: int(f.get("time") or 0), reverse=True)
    acc, picked = 0.0, []
    for f in cands:
        if acc >= qty * 0.999:
            break
        picked.append(f)
        acc += mod._finite(f.get("qty"))
    entry_vwap = mod._order_vwap(picked) if picked else 0.0
    entry["entry_leg"] = {
        "candidate_order_ids": sorted({str(f.get("orderId")) for f in picked}),
        "candidate_qty": round(acc, 8),
        "candidate_vwap": round(entry_vwap, 8),
        "qty_close": abs(acc - qty) <= max(0.001, 0.01 * qty),
        "vwap_close": abs(entry_vwap - implied_entry) <= max(1e-9, 0.005 * abs(implied_entry)) if picked else False,
    }
    if picked and entry["entry_leg"]["qty_close"] and entry["entry_leg"]["vwap_close"]:
        entry["entry_price"] = round(entry_vwap, 8)
        entry["entry_time"] = max(int(f.get("time") or 0) for f in picked) / 1000.0
        entry["entry_order_id"] = ",".join(entry["entry_leg"]["candidate_order_ids"])
        entry["entry_corroborated"] = True
    else:
        entry["entry_price"] = 0.0
        entry["entry_time"] = 0.0
        entry["entry_order_id"] = ""
        entry["entry_corroborated"] = False
    entry["verdict"] = ("RESOLVED_VIA_USERTRADES" if all(checks.values())
                        else "UNRECONCILABLE")
    entry["cause"] = ("" if all(checks.values())
                      else "fresh venue read disagrees with run-11 record: " +
                      ",".join(k for k, v in checks.items() if not v))
    result["targets"][order_id] = entry

# Income corroboration: REALIZED_PNL since the Nov-14 reset floor.
rows = reader.income(mod.RESET_MS, "REALIZED_PNL")
total = round(sum(mod._finite(r.get("income")) for r in rows), 4)
result["income"] = {"rows_since_reset": len(rows), "realized_pnl_sum": total,
                    "expected": EXPECT_VENUE_REALIZED,
                    "match": abs(total - EXPECT_VENUE_REALIZED) < 0.005}
# Per-close income sums in +-1h around each fill (STR-104 style).
for order_id, t in result["targets"].items():
    fills = t.get("fill_detail") or []
    if not fills:
        continue
    ft = fills[0]["time"]
    s = round(sum(mod._finite(r.get("income")) for r in rows
                  if r.get("symbol") == t["symbol"]
                  and abs(int(r.get("time") or 0) - ft) <= 3600_000), 4)
    t["income_window_sum"] = s
    t["income_window_match"] = abs(s - t["realized_pnl"]) < 0.05

# Classification record.
for order_id, t in result["targets"].items():
    result["classification"].append({
        "symbol": t["symbol"], "order_id": order_id,
        "verdict": t["verdict"], "cause": t.get("cause", ""),
        "source": "userTrades VWAP (fresh) + income window" if t["verdict"].startswith("RESOLVED") else "none",
        "realized_pnl": t.get("realized_pnl"), "commission": t.get("commission"),
    })
result["classification"].append({
    "symbol": "*", "order_id": "aged-out-carry-34",
    "verdict": "CARRIED_VIA_INCOME", "cause": "",
    "source": "income endpoint (run 11: 34 orders, +26.6267, all income_confirmed)",
    "realized_pnl": 26.6267, "commission": None})
result["classification"].append({
    "symbol": "*", "order_id": "oanda-2-rows",
    "verdict": "OUT_OF_SCOPE_BINANCE",
    "cause": "2 ledger rows are venue oanda, not binance_futures; reconciler matches Binance only",
    "source": "ledger by_venue (run 11)", "realized_pnl": -0.0478,
    "commission": None})
unrec = [c for c in result["classification"] if c["verdict"] == "UNRECONCILABLE"]
result["unreconcilable_count"] = len(unrec)

# Reconciled-book candidate: live ledger + venue-governed rows.
ledger_rows = mod.read_jsonl(LEDGER)
book_rows = list(ledger_rows)
new_rows = []
for order_id, t in result["targets"].items():
    if t["verdict"] != "RESOLVED_VIA_USERTRADES":
        continue
    gross = round(t["realized_pnl"], 4)
    fees = round(t["commission"], 4)
    row = {
        "strategy": "VENUE-GOVERNED",
        "engine": "reconciler-p22532",
        "venue": "binance_futures",
        "symbol": t["symbol"],
        "side": "SHORT" if t["side"] == "BUY" else "LONG",
        "qty": t["qty"],
        "entry_price": t["entry_price"],
        "exit_price": t["vwap"],
        "entry_time": t["entry_time"],
        "exit_time": t["first_fill_time"] / 1000.0,
        "gross_pnl": gross,
        "fees": fees,
        "fees_source": "broker",
        "net_pnl": round(gross - fees, 4),
        "exit_reason": "VENUE_GOVERNED_CLOSE",
        "order_id": order_id,
        "entry_order_id": t["entry_order_id"],
        "signal_id": "",
        "record_type": "FILL",
        "recorded_at": now_iso,
    }
    new_rows.append(row)
    book_rows.append(row)
book_path = OUT / "reconciled_book_20261203.jsonl"
with open(book_path, "w", encoding="utf-8") as fh:
    for r in book_rows:
        fh.write(json.dumps(r) + "\n")
result["book"] = {
    "path": str(book_path), "rows": len(book_rows),
    "added_rows": len(new_rows),
    "live_rows": len(ledger_rows),
    "live_net": round(sum(mod._finite(r.get("net_pnl")) for r in ledger_rows), 4),
    "book_net": round(sum(mod._finite(r.get("net_pnl")) for r in book_rows), 4),
    "added_net": round(sum(mod._finite(r.get("net_pnl")) for r in new_rows), 4),
    "added_gross": round(sum(mod._finite(r.get("gross_pnl")) for r in new_rows), 4),
    "added_fees": round(sum(mod._finite(r.get("fees")) for r in new_rows), 4),
}
(OUT / "probe_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
(OUT / "classification.json").write_text(
    json.dumps(result["classification"], indent=2), encoding="utf-8")

print(json.dumps({
    "run_at_utc": now_iso,
    "targets": {k: {"verdict": v["verdict"], "status": v.get("status"),
                    "realized": v.get("realized_pnl"), "vwap": v.get("vwap"),
                    "entry_corroborated": v.get("entry_corroborated"),
                    "entry_price": v.get("entry_price"),
                    "checks": v.get("checks"),
                    "income_window": v.get("income_window_sum"),
                    "income_match": v.get("income_window_match")}
               for k, v in result["targets"].items()},
    "income": result["income"],
    "unreconcilable": result["unreconcilable_count"],
    "book": result["book"],
}, indent=2))
