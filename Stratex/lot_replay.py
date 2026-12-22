"""Reprice historical momentum sizing against a pinned, public demo venue snapshot."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
import json
from math import lcm
from pathlib import Path

from entry_quality import FRESH, HERE, net_orders, verify_orders
from family_screen import HOLD, REPLICA, MONTHS, features, load_data, episode, score


def number(value):
    n = Decimal(str(value))
    if not n.is_finite() or n <= 0:
        raise ValueError("Invalid exchange constraint")
    return n


def rules(meta):
    required = {"LOT_SIZE", "MARKET_LOT_SIZE", "MIN_NOTIONAL"}
    filters = {r["filterType"]: r for r in meta["filters"]}
    if meta["status"] != "TRADING" or len(meta["filters"]) != 3 or set(filters) != required:
        raise ValueError("Missing, duplicate or inactive market constraints")
    lots = [filters[name] for name in ("LOT_SIZE", "MARKET_LOT_SIZE")]
    steps = [number(r["stepSize"]) for r in lots]
    scale = 10**max(0, *(-s.as_tuple().exponent for s in steps))
    step = Decimal(lcm(*(int(s*scale) for s in steps))) / scale
    low = max(number(r["minQty"]) for r in lots)
    high = min(number(r["maxQty"]) for r in lots)
    if high < low or high < step:
        raise ValueError("Incompatible limits")
    return dict(step=step, low=low, high=high,
                floor=number(filters["MIN_NOTIONAL"]["notional"]))


def eligible(rule, units, price):
    qty = Decimal(str(units))
    return (qty.is_finite() and rule["low"] <= qty <= rule["high"]
            and qty % rule["step"] == 0 and qty * number(price) >= rule["floor"])


def split_required(rule, previous, current, price):
    change = abs(number(previous) - number(current))
    return bool(change) and not eligible(rule, change, price)


def shrink(row, quantity):
    """Reprice the same price path, using only the smaller retained size."""
    if number(quantity) > number(row["units"]):
        raise ValueError("Cannot exceed risk-sized target")
    ratio = quantity / row["units"]
    result = dict(row, units=quantity)
    for key in ("net", "funding", "costs"):
        result[key] *= ratio
    for key in ("path", "lows"):
        result[key] = [v * ratio for v in row[key]]
    return result


def collect(job):
    root, symbol, rule, retain = job
    manifest = HERE / "entry_panel.json" if symbol in FRESH else None
    d = load_data(root, symbol, manifest=manifest)
    bars = list(d.itertuples(index=False))
    sig = list(features(d).itertuples(index=False))
    kept = []
    skipped = 0
    for i in range(198, len(bars)-18, 18):
        t = bars[i].timestamp
        if t < MONTHS[0] or not sig[i].momentum:
            continue
        side = int(sig[i].momentum)
        trade = episode(bars, i, side, sig[i].atr, rule["step"], True)
        px = bars[i].open
        if trade is None or not eligible(rule, trade["units"], px):
            skipped += 1
            continue
        split = False
        if kept:
            old = kept[-1]
            if (old["end"] == t and old["side"] == side and old["exit_bar"] == 18
                    and side*(px-old["stop"]) > 0):
                split = split_required(rule, old["units"], trade["units"], px)
                if split and retain and old["units"] < trade["units"]:
                    trade = shrink(trade, old["units"])
                    trade["retained"] = True
                    split = False
        kept.append(dict(symbol=symbol, stress=True, side=side, start=t,
                         end=bars[i+18].timestamp, entry=px, force_split=split,
                         stop=px-side*2.5*sig[i].atr, **trade))
    return kept, skipped


def study(root, retain=False):
    snapshot = json.loads((HERE / "demo_filters.json").read_text())["symbols"]
    result = {}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for label, panel in (("original", HOLD), ("replication", REPLICA), ("fresh", FRESH)):
            available = {s: rules(snapshot[s]) for s in panel if s in snapshot}
            if not available:
                raise ValueError("No eligible markets")
            batches = list(pool.map(collect, [(root, s, rule, retain) for s, rule in available.items()]))
            original = [r for batch, _ in batches for r in batch]
            ideal = net_orders([dict(r, force_split=False) for r in original])
            realistic = net_orders(original)
            check = verify_orders(realistic)
            summary = score(realistic, available, lower_quantile=.0125)
            missing = sorted(set(panel)-set(available))
            if missing:
                summary["failed"].append("incomplete_panel")
            result[label] = dict(missing=missing, skipped=sum(n for _, n in batches),
                                 split=sum(r["force_split"] for r in original),
                                 unnetted=sum(r["net"] for r in original),
                                 ideal=sum(r["net"] for r in ideal),
                                 check=check, summary=summary,
                                 extra_bp=check["net"]-.0001*check["turnover"])
            if retain:
                result[label]["skipped_additions"] = sum(r.get("retained", False) for r in original)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--retain", action="store_true")
    args = parser.parse_args()
    print(json.dumps(study(args.archive, args.retain), indent=2, allow_nan=False))
