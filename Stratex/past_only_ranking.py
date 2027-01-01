"""Weekly ridge ranks fit to a fixed development panel. No exchange or account interfaces."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from funding_diversified import combined, separate
from lot_replay import eligible
from relative_quality import BTC, CASES, book, passes

WEEK = 42
MAX_WEEKS = 52
MIN_WEEKS = 26


def ranks(x):
    a = np.asarray(x, float)
    if a.ndim != 1 or len(a) < 2 or not np.isfinite(a).all():
        raise ValueError("rank inputs")
    return (pd.Series(a).rank(method="average").to_numpy() - 1) * (2 / (len(a) - 1)) - 1


def features(arrays, t):
    p, lo, hi, f = arrays
    if not 181 <= t <= len(p):
        raise ValueError("short history")
    x = p[t - 181 : t]
    returns = np.diff(np.log(x), axis=0)
    low = lo[t - 181 : t - 1].min(axis=0)
    high = hi[t - 181 : t - 1].max(axis=0)
    position = np.divide(x[-1] - low, high - low, out=np.full_like(low, 0.5, dtype=float), where=high > low)
    vol = returns.std(axis=0)
    ratio = np.divide(returns[-42:].std(axis=0), vol, out=np.zeros_like(vol), where=vol > 0)
    raw = [np.log(x[-1] / x[-n - 1]) for n in (6, 42, 180)]
    raw.extend(
        (
            vol,
            position.clip(0, 1),
            (f[t - 43 : t - 1] / p[t - 43 : t - 1]).sum(axis=0),
            (returns[-42:] > 0).mean(axis=0),
            ratio,
        )
    )
    return np.column_stack([ranks(v) for v in raw])


def label(p, f, t, asof):
    start, end = t + 1, t + 37
    if not 0 <= t < end < asof <= len(p) or p.shape != f.shape:
        raise ValueError("unsettled label")
    return ranks((p[end] - p[start] - f[start + 1 : end + 1].sum(axis=0)) / p[start])


def fit(history, asof):
    rows = history[-MAX_WEEKS:]
    ts = [date for date, _, _ in rows]
    if len(rows) < MIN_WEEKS or ts[-1] >= asof or any(b - a != WEEK for a, b in zip(ts, ts[1:])):
        raise ValueError("overlap or insufficient training")
    x = np.vstack([row[1] for row in rows])
    y = np.concatenate([row[2] for row in rows])
    if x.shape != (len(y), 8) or not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("malformed training data")
    return np.linalg.solve(x.T @ x + 0.05 * len(y) * np.eye(8), x.T @ y).round(12)


def forecasts(grid, development):
    """One past-only coefficient vector per week. No peer outcomes or return-based selection."""
    p, _, _, f = development
    history = []
    previous = None
    weights = {}
    for t in range(181, len(grid)):
        if grid[t].weekday() != 0 or grid[t].hour:
            continue
        if previous is not None:
            if t - previous != WEEK:
                raise ValueError("missing week")
            history.append((previous + 37, features(development, previous), label(p, f, previous, t)))
        if len(history) >= MIN_WEEKS:
            weights[t] = fit(history, t)
        previous = t
    return weights


def choose(names, score):
    if len(names) < 7 or len(names) != len(score) or not np.isfinite(score).all():
        raise ValueError("invalid ranking")
    order = sorted(range(len(names)), key=lambda j: (score[j], names[j]))
    if score[order[2]] == score[order[3]] or score[order[-3]] == score[order[-4]]:
        return None
    return order[:-4:-1] + order[:3]


def size(dataset, start, indices):
    _, _, specs, (p, *_) = dataset
    units = []
    net = Decimal(0)
    for i, j in enumerate(indices):
        spec = specs[j]
        step = spec["step"]
        price = Decimal(str(p[start, j]))
        q = (Decimal(50) / price) // step * step
        if not eligible(spec, q, price):
            return None
        q = q if i < 3 else -q
        net += q * price
        units.append(float(q))
    if abs(net) > 5:
        return None
    return np.array(units)


def schedule(dataset, weights, lag, *, sizing=size):
    grid, names, _, arrays = dataset
    orders = {}
    skips = {"ties": 0, "limits": 0}
    for t, w in weights.items():
        start = t + lag
        if start + 36 >= len(grid):
            continue
        x = features(arrays, t)
        alpha = choose(names, (x @ w).round(12))
        momentum = choose(names, x[:, 1])
        if alpha is None or momentum is None:
            skips["ties"] += 1
            continue
        q = sizing(dataset, start, alpha)
        c = sizing(dataset, start, momentum)
        if q is None or c is None:
            skips["limits"] += 1
            continue
        orders[start] = dict(model=(alpha, q), momentum=(momentum, c), reverse=(alpha, -q))
    return orders, skips


def study(dataset, weights, *, sizing=size):
    cases = {}
    ledger = {}
    plans = {lag: schedule(dataset, weights, lag, sizing=sizing) for lag in (1, 2)}
    for name, (lag, stress) in CASES.items():
        plan, skips = plans[lag]
        cases[name] = dict(skipped=skips)
        for arm in ("model", "momentum", "reverse"):
            summary, rows = book(dataset, plan, arm, stress)
            cases[name][arm] = summary
            ledger[name + "_" + arm] = rows
    # Retain the exact weekly drawdown, control and concentration gates.
    passed = passes(
        {k: dict(laggards=c["model"], winners=c["momentum"], reverse=c["reverse"]) for k, c in cases.items()}
    )
    return dict(panel_pass=passed, cases=cases), ledger


def peers(data):
    grid, names, specs, arrays = data
    p, lo, hi, f = arrays
    if (
        len(names) != len(set(names))
        or len(names) != len(specs)
        or p.shape != (len(grid), len(names))
        or not ((grid[1:] - grid[:-1]).total_seconds() == 14400).all()
        or any(a.shape != p.shape or not np.isfinite(a).all() for a in arrays)
        or (lo <= 0).any()
        or (lo > p).any()
        or (hi < p).any()
    ):
        raise ValueError("invalid panel")
    ids = [i for i, name in enumerate(names) if name != BTC]
    return grid, [names[i] for i in ids], [specs[i] for i in ids], tuple(a[:, ids] for a in arrays)


def experiment(first, other):
    dev, rep = peers(first), peers(other)
    if not dev[0].equals(rep[0]) or set(dev[1]) & set(rep[1]) or (len(dev[1]), len(rep[1])) != (41, 24):
        raise ValueError("leakage or changed cohort")
    w = forecasts(dev[0], dev[3])
    trace = [dict(asof=str(dev[0][t]), last_label_close=str(dev[0][t - 5]), weights=a.tolist()) for t, a in w.items()]
    if not w:
        raise ValueError("no settled training period")
    dev_out, a = study(dev, w)
    rep_out, b = study(rep, w)
    return (
        dict(
            first=trace[0],
            last=trace[-1],
            weeks=len(w),
            development=dev_out,
            replication=rep_out,
            qualified=dev_out["panel_pass"] and rep_out["panel_pass"],
            orders=0,
        ),
        dict(weights=trace, development=a, replication=b),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "external", "separate", "ledger"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    output, trades = experiment(combined(args.root, args.external), separate(args.separate))
    with args.ledger.open("x") as out:
        json.dump(trades, out, allow_nan=False)
        out.write("\n")
    print(json.dumps(output, indent=2, allow_nan=False))
