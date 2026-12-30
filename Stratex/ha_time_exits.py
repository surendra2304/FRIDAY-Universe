"""Frozen fixed-horizon replication of the paired direction hypothesis. Offline."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np

from funding_pressure import market, Risk, trade
from lot_replay import eligible, rules
import strategy_ha_trend_one_candle_4h as one
import strategy_ha_trend_two_candle_4h as two


HERE = Path(__file__).parent
CONTROLS = {
    "one": ["fade_one"],
    "fade_one": ["one"],
    "two": ["fade_two"],
    "fade_two": ["two"],
    "failed": ["one", "fade_one"],
}


def consider(i, single, double, atr, close, mid, after):
    if i < 260:
        return {}
    out = {}
    best = {}
    for j, (a, b, v, p, m, c) in enumerate(zip(single, double, atr, close, mid, after, strict=True)):
        if (
            not np.isfinite([v, p, m, c]).all()
            or min(v, p, m, c) <= 0
            or a not in (-1, 0, 1)
            or b not in (-1, 0, 1)
        ):
            raise ValueError("invalid indicator")

        def offer(name, side, expiry, extra=0):
            if v / p > best.get(name, 0):
                best[name] = v / p
                out[name] = (i + 2 + extra, j, int(side), float(v), expiry)

        if a:
            offer("one", a, 18)
            offer("fade_one", -a, 18)
            if a * (c - m) < 0:
                offer("failed", -a, 18, 1)
        if b:
            offer("two", b, 1)
            offer("fade_two", -b, 1)
    return out


def entries(frames):
    if one._CFG.get("TWO_CANDLE") is not False or two._CFG.get("TWO_CANDLE") is not True:
        raise ValueError("registered masks unavailable")

    def masks(module, d):
        long, short = module.signal_masks(d)
        if (long & short).any():
            raise ValueError("contradictory signal")
        return long.fillna(False).astype(int) - short.fillna(False).astype(int)

    if any(not frames[0].timestamp.equals(d.timestamp) for d in frames):
        raise ValueError("unaligned markets")
    cols = [
        np.stack([item(d) for d in frames], axis=1)
        for item in (
            lambda d: masks(one, d),
            lambda d: masks(two, d),
            lambda d: one.atr14(d, 14),
            lambda d: d.close,
            lambda d: (d.high + d.low) / 2,
            lambda d: d.close.shift(-1),
        )
    ]
    plans = {k: [] for k in CONTROLS}
    for i in range(260, len(frames[0]) - 2):
        signals = consider(i, *(c[i] for c in cols))
        for k, v in signals.items():
            plans[k].append(v)
    return plans


def replay(symbols, bars, specs, plan, delay, stress):
    risk = Risk()
    events = []
    available = 0
    yearly = {}
    for start, j, side, atr, n in plan:
        t = start + delay
        frame = bars[j]
        if t < available or t + n >= len(frame):
            continue
        px = frame[t].open
        dist = 2 * atr
        if dist >= px:
            continue
        spec = specs[j]
        size = min(125 / px, 5 / (dist + 0.002 * (2 * px + dist)))
        units = Decimal(str(size)) // spec["step"] * spec["step"]
        if not eligible(spec, units, px):
            continue
        qty = side * float(units)
        result = trade(frame[t : t + n + 1], qty, dist, stress, risk)
        stamp = frame[t].timestamp
        year = str(stamp.year)
        yearly[year] = yearly.get(year, 0) + result["net"]
        events.append(
            dict(
                symbol=symbols[j],
                entry=str(stamp),
                exit=str(frame[t + result["bars"]].timestamp),
                qty=qty,
                **result,
            )
        )
        available = t + result["bars"] + 1
        if risk.halt:
            break
    nets = [r["net"] for r in events]
    loss = -sum(v for v in nets if v < 0)
    net = sum(nets)
    if abs(5000 + net - risk.previous) > 1e-7 or abs(net - sum(yearly.values())) > 1e-7:
        raise ValueError("cash mismatch")
    return dict(
        count=len(nets),
        years=yearly,
        net=net,
        trim=sum(sorted(nets)[:-2]),
        pf=sum(v for v in nets if v > 0) / loss if loss else None,
        dd=risk.dd,
        daily=risk.worst_day,
        halt=risk.halt,
        **{k: sum(r[k] for r in events) for k in ("cost", "funding", "price", "stop")},
    ), events


def passes(row, controls):
    return (
        row["count"] >= 100
        and row["net"] > max(0, *controls)
        and row["trim"] > 0
        and (row["pf"] or 0) >= 1.2
        and set(row["years"]) == {"2025", "2026"}
        and min(row["years"].values()) > 0
        and row["dd"] < 5
        and row["daily"] < 3
        and not row["halt"]
    )


def study(root):
    pins = json.loads((HERE / "ha_time_panel.json").read_text())
    meta = json.loads((HERE / "ha_time_filters.json").read_text())["symbols"]
    receipts = json.loads((HERE / "ha_time_settlements.json").read_text())
    universe = sorted(meta)
    if len(universe) != 12 or set(meta) != set(pins):
        raise ValueError("incomplete replication")
    results = {}
    ledger = []
    for group, symbols in (("first", universe[:6]), ("second", universe[6:])):
        frames = [market(root, s, pins[s], june_history=receipts.get(s)) for s in symbols]
        plans = entries(frames)
        specs = [rules(meta[s]) for s in symbols]
        bars = [list(d.itertuples(index=False)) for d in frames]
        cases = results[group] = {}
        for stress, label in [(False, "base"), (True, "stress")]:
            for delay in (0, 1):
                case = label + str(delay)
                rows = cases[case] = {}
                for key, plan in plans.items():
                    stats, trades = replay(symbols, bars, specs, plan, delay, stress)
                    rows[key] = stats
                    ledger.extend(dict(panel=group, case=case, arm=key, **e) for e in trades)
    screen = {
        k: all(
            passes(case[k], [case[v]["net"] for v in controls])
            for panel in results.values()
            for name, case in panel.items()
            if name.startswith("stress")
        )
        for k, controls in CONTROLS.items()
    }
    return dict(results=results, screen=screen, entries_authorized=False), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("archives", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    result, ledger = study(args.archives)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    args.output.with_suffix(".jsonl").write_text(
        "".join(json.dumps(row, allow_nan=False) + "\n" for row in ledger)
    )
