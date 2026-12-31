"""FU-X169. Matched historical exit tests for the registered HA entries. Offline only."""

import argparse
from collections import Counter
from decimal import Decimal
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from carry_external import GRID, HERE, load_market
from carry_stress import prices
from funding_pressure import Risk
from ha_time_exits import entries
from lot_replay import eligible, rules

HOURLY = pd.date_range(GRID[0], periods=4 * len(GRID), freq="h")
ARMS = ("bracket", "day", "clock", "debits")


BREAK = pd.Timestamp("2024-10-28 20:00", tz="UTC")


def aligned(d, hourly, minutes):
    if len(hourly) != 4 * len(d):
        raise ValueError("missing hour")
    fields = ["open", "high", "low", "close"]
    h, f = hourly[fields].to_numpy(), d[fields].to_numpy()
    if not np.isfinite(h).all() or (h <= 0).any():
        raise ValueError("bad price")
    if (h[:, 1] < h.max(axis=1)).any() or (h[:, 2] > h.min(axis=1)).any():
        raise ValueError("bad OHLC")
    grouped = h.reshape(-1, 4, 4)
    volumes = hourly.volume.to_numpy()
    empty = np.flatnonzero(volumes == 0)
    if (
        not np.isfinite(volumes).all()
        or (volumes < 0).any()
        or len(empty) != 1
        or HOURLY[empty[0]] != BREAK
        or not np.allclose(volumes.reshape(-1, 4).sum(axis=1), d.volume, rtol=1e-10, atol=1e-8)
    ):
        raise ValueError("wrong volume or unexpected outage")
    i = int(empty[0])
    if not minutes.volume.iloc[1200:1260].eq(0).all() or minutes.volume.iloc[1260:1320].sum() <= 0:
        raise ValueError("outage not confirmed")
    # Ignore only the synthetic empty bar for the OHLC consistency check.
    grouped = grouped.copy()
    grouped[i // 4, 0, :] = h[i + 1, 0]
    bars = np.stack(
        [grouped[:, 0, 0], grouped[:, :, 1].max(axis=1), grouped[:, :, 2].min(axis=1), grouped[:, -1, 3]],
        axis=1,
    )
    if not np.array_equal(bars, f):
        raise ValueError("hourly and four-hour prices disagree")
    unit = np.zeros(len(h))
    unit[::4] = d.funding_per_unit
    return list(
        hourly[fields + ["volume"]].assign(timestamp=HOURLY, funding_per_unit=unit).itertuples(index=False)
    )


def settle(bars, qty, distance, arm, stress, risk):
    """Include settlement on a scheduled exit open. Never trade on a newly seen rate."""
    if arm not in ARMS or len(bars) not in (73, 74) or not qty or distance <= 0 or risk.halt:
        raise ValueError("invalid path or halted simulation")
    if bars[0].volume <= 0:
        raise ValueError("untradeable opening")
    entry = bars[0].open
    side = 1 if qty > 0 else -1
    stop = entry - side * distance
    target = entry + side * 2 * distance
    fee = 0.002 if stress else 0.001
    initial = risk.previous
    funding = 0.0
    count = streak = 0
    deadline = 24 if arm == "day" else 72
    for i, b in enumerate(bars):
        if i and b.timestamp.hour % 8 == 0:
            cash = -qty * b.funding_per_unit
            funding += cash * (2 if stress and cash < 0 else 1)
            count += 1
            streak = streak + 1 if cash < 0 else 0
            if (arm == "clock" and count == 3) or (arm == "debits" and streak == 3):
                deadline = min(deadline, i + 1)
        if b.volume == 0:
            continue
        bad, good = (b.low, b.high) if side == 1 else (b.high, b.low)
        reason = None
        px = b.close
        if side * (b.open - stop) <= 0:
            px = bad = good = b.open
            reason = "stop"
        elif side * (b.open - target) >= 0:
            px = bad = good = target
            reason = "target"
        elif i >= deadline:
            px = bad = good = b.open
            reason = arm if i < 72 else "cap"
        elif side * (bad - stop) <= 0:
            px = bad = stop
            good = target if side * (good - target) >= 0 else good
            reason = "stop"
        elif side * (good - target) >= 0:
            px = good = target
            reason = "target"

        def marked(price):
            return initial + qty * (price - entry) + funding - fee * abs(qty) * (entry + price)

        if risk.update(b.timestamp.date(), marked(px), marked(good), marked(bad)):
            reason = "halt"
        if reason:
            gross = qty * (px - entry)
            cost = fee * abs(qty) * (entry + px)
            return dict(
                reason=reason, hours=i, gross=gross, cost=cost, funding=funding, net=gross + funding - cost
            )
    raise ValueError("missing exit")


def stats(rows, risk):
    nets = [r["net"] for r in rows]
    net = sum(nets)
    loss = -sum(min(0, v) for v in nets)
    if not math.isclose(net, risk.previous - 5000, abs_tol=1e-7):
        raise ValueError("unreconciled capital")
    yearly = {str(y): sum(r["net"] for r in rows if r["year"] == y) for y in (2024, 2025, 2026)}
    return dict(
        count=len(nets),
        net=net,
        pf=sum(max(0, v) for v in nets) / loss if loss else None,
        annual=yearly,
        minus_two=sum(sorted(nets)[:-2]),
        reasons=dict(Counter(r["reason"] for r in rows)),
        dd=risk.dd,
        daily=risk.worst_day,
        halt=risk.halt,
        **{k: sum(r[k] for r in rows) for k in ("gross", "cost", "funding")},
    )


def paired(symbols, panel, specs, signals, delay, stress):
    free = 0
    histories = {k: [] for k in ARMS}
    risks = {k: Risk() for k in ARMS}
    for start, j, side, atr, _ in signals:
        t = 4 * (start + delay)
        if t < free or t + 72 >= len(panel[j]):
            continue
        if panel[j][t].volume == 0:
            t += 1
            if t + 72 >= len(panel[j]):
                continue
        path = panel[j][t : t + 73]
        if path[-1].volume == 0:
            path = panel[j][t : t + 74]
        px = path[0].open
        dist = 2 * atr
        if 2 * dist >= px:
            continue
        spec = specs[j]
        size = min(125 / px, 5 / (dist + 0.002 * (2 * px + dist)))
        units = Decimal(str(size)) // spec["step"] * spec["step"]
        if not eligible(spec, units, px):
            continue
        qty = side * float(units)
        for k in ARMS:
            r = settle(path, qty, dist, k, stress, risks[k])
            histories[k].append(
                dict(
                    symbol=symbols[j], year=path[0].timestamp.year, start=str(path[0].timestamp), qty=qty, **r
                )
            )
        free = t + len(path)
        if any(r.halt for r in risks.values()):
            break
    out = {k: stats(rows, risks[k]) for k, rows in histories.items()}
    for k in ("clock", "debits"):
        for c in ("day", "bracket"):
            deltas = [a["net"] - b["net"] for a, b in zip(histories[k], histories[c], strict=True)]
            out[k][c + "_delta"] = sum(deltas)
            out[k][c + "_wins"] = sum(x > 0 for x in deltas)
    return out, histories


def passes(rows, k):
    if k not in ("clock", "debits") or len(rows) != 4:
        return False
    for controls in rows:
        r = controls[k]
        if (
            any(s["halt"] for s in controls.values())
            or r["count"] < 100
            or (r["pf"] or 0) < 1.2
            or min(*r["annual"].values(), r["minus_two"], r["day_delta"], r["bracket_delta"]) <= 0
        ):
            return False
    return True


def study(root):
    def read(name):
        return json.loads((HERE / name).read_text())

    syms = read("carry_external_calendar.json")["picked"]
    pins = read("carry_external_files.json")
    limits = read("carry_external_filters.json")
    hours = read("ha_payment_hours.json")
    if len(syms) != 12 or set(hours) != set(syms) or len(set(syms)) != len(syms):
        raise ValueError("wrong cohort")
    outages = read("ha_payment_interruption.json")
    grid = pd.date_range(BREAK.normalize(), periods=1440, freq="min")
    frames = []
    panel = []
    for s in syms:
        if len(hours[s]) != 35 or any(Path(n).name != n or not n.startswith(s + "-1h-") for n in hours[s]):
            raise ValueError("unexpected hourly input")
        d = load_market(root, s, pins[s])
        frames.append(d)
        if set(outages[s]) != {s + "-1m-2024-10-28.zip"}:
            raise ValueError("wrong outage file")
        minutes = prices(root / "klines", outages[s], grid)
        panel.append(aligned(d, prices(root / "klines", hours[s], HOURLY), minutes))
    specs = [rules(limits[s]["perp"]) for s in syms]
    plans = entries(frames)
    report = {}
    traces = {}
    for name in ("one", "two"):
        cases = {}
        for delay in (0, 1):
            for stress in (False, True):
                label = f"lag{delay}_" + ("stress" if stress else "base")
                cases[label], traces[name + "_" + label] = paired(
                    syms, panel, specs, plans[name], delay, stress
                )
        report[name] = dict(
            cases=cases, passed={k: passes(list(cases.values()), k) for k in ("clock", "debits")}
        )
    return report, traces


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--trades", type=Path)
    args = cli.parse_args()
    summary, trades = study(args.root)
    if args.trades:
        args.trades.write_text(json.dumps(trades, indent=2, allow_nan=False) + "\n")
    print(json.dumps(summary, indent=2, allow_nan=False))
