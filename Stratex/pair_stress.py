"""Offline comparison of rejection and downside resilience on frozen market panels."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np

from funding_diversified import audit, combined, eligible, portfolio, separate

SIGNALS = ("rejection", "resilience")
SCENARIOS = {"base": (1, False), "stress": (1, True), "delay": (2, True)}


def features(price, high, t):
    if not 181 <= t <= len(price) or price.shape != high.shape:
        raise ValueError("unaligned history")
    p = price[t - 181 : t]
    h = high[t - 181 : t - 1]
    if not np.isfinite(p).all() or not np.isfinite(h).all() or (p <= 0).any() or (h < p[:-1]).any():
        raise ValueError("invalid observations")
    changes = np.diff(np.log(p), axis=0)
    vol = changes.std(axis=0)
    centered = changes - changes.mean(axis=0)
    norm = np.linalg.norm(centered, axis=0)
    corr_factor = centered / np.where(norm > 0, norm, 1)
    market = np.median(changes, axis=1)
    x = market - market.mean()
    idx = np.argsort(market, kind="stable")
    residual = centered - np.outer(x, x @ centered / (x @ x)) if x @ x > 0 else centered
    excursion = np.maximum(0.0, np.log(h / np.maximum(p[1:], p[:-1])))
    return dict(
        rejection=-excursion[-42:].max(axis=0) / np.where(vol > 0, vol, 1),
        resilience=residual[idx[:18]].mean(axis=0) - residual[idx[-18:]].mean(axis=0),
        corr=corr_factor.T @ corr_factor,
        valid=vol > 0,
    )


def choose(names, data, key, reserved):
    score = data[key]
    free = data["valid"].copy()
    free[list(reserved)] = False
    delta = score[:, None] - score[None, :]
    ok = (delta > 0) & (data["corr"] >= 0.6) & free[None, :] & free[:, None]
    if not ok.any():
        return None
    top = np.max(delta[ok])
    a, b = min(np.argwhere(ok & (delta == top)).tolist(), key=lambda pair: tuple(names[i] for i in pair))
    return [a, b]


def schedule(dataset, signals, key, lag):
    grid, names, specs, (price, _, _, _) = dataset
    orders = {}
    locks = {}
    for t, data in signals.items():
        start = t + lag
        if start + 30 >= len(grid):
            break
        locks = {s: end for s, end in locks.items() if end >= start}
        if len(locks) == 6:
            continue
        pair = choose(names, data, key, set(locks))
        if not pair:
            continue
        qty = []
        for j, side in zip(pair, (1, -1), strict=True):
            spec = specs[j]
            px = Decimal(str(price[start, j]))
            step = spec["step"]
            units = (Decimal(125) / 3 / px) // step * step
            if not eligible(spec, units, px):
                break
            qty.append(units * side)
        if len(qty) < 2:
            continue
        imbalance = sum(v * Decimal(str(price[start, j])) for j, v in zip(pair, qty, strict=True))
        if abs(imbalance) > Decimal(10) / 3:
            continue
        orders[start] = pair, np.array(qty, dtype=float)
        locks.update({j: start + 30 for j in pair})
    return orders


def qualifies(cases):
    if set(cases) != set(SCENARIOS):
        return False
    for case in cases.values():
        x = case["test"]
        if (
            x["halt"]
            or x["count"] < 100
            or (x["pf"] or 0) < 1.2
            or x["dd"] >= 5
            or x["daily"] >= 3
            or set(x["annual"]) != {"2024", "2025", "2026"}
            or min(x["net"] - case["reverse"]["net"], x["minus_two"], x["without_worst_case"], *x["annual"].values())
            <= 0
        ):
            return False
    return True


def study(dataset):
    grid, names, specs, (p, lo, hi, f) = dataset
    if (
        len(names) != len(set(names))
        or len(names) != len(specs)
        or p.shape != (len(grid), len(names))
        or any(x.shape != p.shape or not np.isfinite(x).all() for x in (p, lo, hi, f))
        or (lo <= 0).any()
        or (lo > p).any()
        or (hi < p).any()
        or grid[0].hour != 0
        or not ((grid[1:] - grid[:-1]).total_seconds() == 14400).all()
    ):
        raise ValueError("invalid market panel")
    observations = {t: features(p, hi, t) for t in range(186, len(grid), 6)}
    results = {}
    ledger = {}
    for key in SIGNALS:
        cases = {}
        plans = {lag: schedule(dataset, observations, key, lag) for lag in (1, 2)}
        for name, (lag, stress) in SCENARIOS.items():
            cases[name] = {}
            for arm in ("test", "reverse"):
                args = dataset, plans[lag], 3, stress, arm == "reverse"
                score, rows = portfolio(*args)
                audit(*args, score, rows)
                if not score["halt"] and len(rows) != len(plans[lag]):
                    raise ValueError("incomplete paired schedule")
                cases[name][arm] = score
                ledger[f"{key}_{name}_{arm}"] = rows
        results[key] = dict(panel_pass=qualifies(cases), cases=cases)
    return dict(symbols=sorted(names), signals=results), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--external", type=Path)
    cli.add_argument("--ledger", type=Path)
    args = cli.parse_args()
    data = combined(args.root, args.external) if args.external else separate(args.root)
    output, trades = study(data)
    if args.ledger:
        with args.ledger.open("x") as f:
            json.dump(trades, f, allow_nan=False)
            f.write("\n")
    print(json.dumps(output, allow_nan=False, indent=2))
