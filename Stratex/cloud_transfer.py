"""FU-X172. Offline, paired four-hour Ichimoku evaluation with independent signal verification."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

import strategy_ichimoku_trend_raw as raw
import strategy_ichimoku_trend as cloud
from carry_external import GRID, HERE, load_market
from carry_stress import prices
from funding_diversified import combined, separate
from funding_pressure import Risk
from lot_replay import eligible
from union_lab import data


def signals(d):
    """Cross-check the two registered masks against separate NumPy rolling windows."""

    def center(n):
        h = np.lib.stride_tricks.sliding_window_view(d.high.to_numpy(float), n)
        l = np.lib.stride_tricks.sliding_window_view(d.low.to_numpy(float), n)
        return np.r_[np.full(n - 1, np.nan), (h.max(axis=1) + l.min(axis=1)) / 2]

    fast, slow = center(9), center(26)
    diff = fast - slow
    cross = np.zeros(len(d), dtype=int)
    cross[1:] = ((diff[1:] > 0) & (diff[:-1] <= 0)).astype(int) - ((diff[1:] < 0) & (diff[:-1] >= 0)).astype(
        int
    )
    first = np.r_[np.full(26, np.nan), ((fast + slow) / 2)[:-26]]
    second = np.r_[np.full(26, np.nan), center(52)[:-26]]
    gate = (d.close.to_numpy() > np.maximum(first, second)) & (cross == 1)
    gate |= (d.close.to_numpy() < np.minimum(first, second)) & (cross == -1)
    checked = []
    for module, expected in [(raw, cross), (cloud, cross * gate)]:
        if (module.TIMEFRAME, module.SL_ATR, module.TP_ATR, module.WARMUP_BARS, module.ATR_PERIOD) != (
            "4h",
            2,
            4,
            260,
            14,
        ):
            raise ValueError("registered settings changed")
        up, down = module.signal_masks(d)
        found = up.to_numpy(int) - down.to_numpy(int)
        if (up & down).any() or not np.array_equal(found[260:], expected[260:]):
            raise ValueError("signal disagreement")
        found[:260] = 0
        checked.append(found)
    return (*checked, raw.atr14(d).to_numpy())


def bracket(path, qty, dist, stress, risk):
    if not qty or len(path) != 19 or dist <= 0 or risk.halt:
        raise ValueError("bad trade")
    entry = path[0].open
    fee = 0.002 if stress else 0.001
    start = risk.previous
    sign = 1 if qty > 0 else -1
    paid = 0.0
    stop = entry - sign * dist
    goal = entry + 2 * sign * dist
    for n, b in enumerate(path):
        if n:
            transfer = -qty * b.funding_per_unit
            paid += transfer * (2 if transfer < 0 and stress else 1)
        worst, best = (b.low, b.high) if qty > 0 else (b.high, b.low)
        exit_at = b.close
        reason = None
        if sign * (b.open - stop) <= 0:
            worst = best = exit_at = b.open
            reason = "stop"
        elif sign * (b.open - goal) >= 0:
            worst = best = exit_at = goal
            reason = "target"
        elif n == 18:
            worst = best = exit_at = b.open
            reason = "cap"
        else:
            if sign * (best - goal) >= 0:
                best = exit_at = goal
                reason = "target"
            if sign * (worst - stop) <= 0:
                worst = exit_at = stop
                reason = "stop"

        def equity(p):
            return start + (p - entry) * qty + paid - abs(qty) * (p + entry) * fee

        if risk.update(b.timestamp.date(), equity(exit_at), equity(best), equity(worst)):
            reason = "halt"
        if reason:
            gross = (exit_at - entry) * qty
            cost = abs(qty) * (entry + exit_at) * fee
            return dict(reason=reason, bars=n, net=gross - cost + paid, gross=gross, funding=paid, cost=cost)
    raise ValueError("no exit")


def prepare(root, extra):
    if extra:
        grid, names, specs, arrays = combined(root, extra)
        files = json.loads((HERE / "carry_external_files.json").read_text())

        def closes(s):
            return (load_market(extra, s, files[s]) if s in files else data(root, s, False)).close.to_numpy()
    else:
        grid, names, specs, arrays = separate(root)
        files = json.loads((HERE / "diversified_files.json").read_text())

        def closes(s):
            return prices(root / "klines", files[s]["klines"], GRID).close.to_numpy()

    if not grid.equals(GRID):
        raise ValueError("shifted grid")
    frames = []
    p, lo, hi, f = arrays
    if not np.isfinite(p + lo + hi + f).all():
        raise ValueError("invalid market inputs")
    for j, s in enumerate(names):
        close = closes(s)
        if (
            not np.isfinite(close).all()
            or (lo[:, j] <= 0).any()
            or (lo[:, j] > np.minimum(p[:, j], close)).any()
            or (hi[:, j] < np.maximum(p[:, j], close)).any()
        ):
            raise ValueError("inconsistent close")
        frames.append(
            pd.DataFrame(
                dict(
                    timestamp=grid,
                    open=p[:, j],
                    high=hi[:, j],
                    low=lo[:, j],
                    close=close,
                    funding_per_unit=f[:, j],
                )
            )
        )
    masks = [signals(d) for d in frames]
    atr = np.column_stack([x[-1] for x in masks])
    relative = atr / np.column_stack([d.close for d in frames])
    plans = {}
    for m, kind in enumerate(("raw", "cloud")):
        cases = []
        direction = np.column_stack([x[m] for x in masks])
        for i in np.flatnonzero(direction.any(axis=1)):
            j = min(np.flatnonzero(direction[i]), key=lambda k: (-relative[i, k], names[k]))
            cases.append((int(i + 2), int(j), int(direction[i, j]), float(atr[i, j]) * 2))
        plans[kind] = cases
    return names, specs, [list(d.itertuples(index=False)) for d in frames], plans


def summary(rows, risk):
    net = [r["net"] for r in rows]
    if abs(5000 + sum(net) - risk.previous) > 1e-7:
        raise ValueError("equity mismatch")
    loss = -sum(v for v in net if v < 0)
    leave = [sum(x["net"] for x in rows if x["symbol"] != s) for s in sorted({x["symbol"] for x in rows})]
    annual = {str(y): sum(r["net"] for r in rows if r["year"] == y) for y in (2024, 2025, 2026)}
    return dict(
        count=len(net),
        net=sum(net),
        pf=sum(max(0, x) for x in net) / loss if loss else None,
        dd=risk.dd,
        daily=risk.worst_day,
        halt=risk.halt,
        annual=annual,
        minus_two=sum(sorted(net)[:-2]),
        worst_exclusion=min(leave, default=0),
        **{k: sum(x[k] for x in rows) for k in ("gross", "cost", "funding")},
    )


def paired(names, specs, frames, plan, lag, stress):
    risks = {k: Risk() for k in (1, -1)}
    rows = {k: [] for k in risks}
    free = 0
    for start, j, side, dist in plan:
        t = start + lag
        if t < free or t + 18 >= len(frames[j]):
            continue
        path = frames[j][t : t + 19]
        entry = path[0].open
        if 2 * dist >= entry:
            continue
        spec = specs[j]
        size = min(125 / entry, 5 / (dist + 0.002 * (2 * entry + dist)))
        qty = Decimal(str(size)) // spec["step"] * spec["step"]
        if not eligible(spec, qty, entry):
            continue
        for k, risk in risks.items():
            signed = float(qty) * side * k
            r = bracket(path, signed, dist, stress, risk)
            rows[k].append(
                dict(start=t, year=path[0].timestamp.year, symbol=names[j], qty=signed, distance=dist, **r)
            )
        free = t + 19
        if any(r.halt for r in risks.values()):
            break
    result = {tag: summary(rows[k], risks[k]) for tag, k in (("original", 1), ("opposite", -1))}
    return result, rows


def passes(cases, k):
    other = "opposite" if k == "original" else "original"
    for runs in cases.values():
        r = runs[k]
        if (
            r["halt"]
            or runs[other]["halt"]
            or r["count"] < 100
            or (r["pf"] or 0) < 1.2
            or min(r["net"] - runs[other]["net"], r["worst_exclusion"], r["minus_two"], *r["annual"].values())
            <= 0
        ):
            return False
    return len(cases) == 4


def study(root, extra):
    names, specs, bars, plans = prepare(root, extra)
    result = {}
    ledger = {}
    for key, plan in plans.items():
        cases = {}
        for lag in (0, 1):
            for stress in (False, True):
                tag = f"lag{lag}" + ("_stress" if stress else "_base")
                cases[tag], ledger[key + "_" + tag] = paired(names, specs, bars, plan, lag, stress)
        result[key] = dict(cases=cases, passed={k: passes(cases, k) for k in ("original", "opposite")})
    return result, ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--external", type=Path)
    cli.add_argument("--ledger", type=Path)
    args = cli.parse_args()
    output, trades = study(args.root, args.external)
    if args.ledger:
        args.ledger.write_text(json.dumps(trades, allow_nan=False) + "\n")
    print(json.dumps(output, allow_nan=False, indent=2))
