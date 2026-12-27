"""FU-X120. Fixed weekly dollar-balanced baskets. Offline only, no order interface."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from entry_quality import FRESH, HERE
from family_screen import DEV, REPLICA, load_data
from lot_replay import rules, eligible

BLIND = "CRV SUSHI ZEC DASH COMP RUNE".split()
PANELS = dict(development=sorted(DEV), replication=sorted(REPLICA),
              transfer=sorted(set(FRESH) - {"ICPUSDT"}),
              unseen=[s + "USDT" for s in BLIND])
CAPITAL = 5000.
LEG = 200.


def ranks(price, rate, i):
    """The last close and funding known for a decision at i are at i-2."""
    if i < 182:
        raise ValueError("insufficient history")
    log = np.log(price[i-182:i-1])
    ret = np.diff(log, axis=0)
    market = ret.mean(axis=1)
    centered = market - market.mean()
    beta = centered @ ret / max(centered @ centered, 1e-12)
    residual = ret - np.outer(market, beta)
    vol = np.maximum(residual.std(axis=0), 1e-9)
    carry = rate[i-43:i-1].sum(axis=0)
    return {
        "reversal_3d": -ret[-18:].sum(axis=0),
        "reversal_7d": -ret[-42:].sum(axis=0),
        "residual_reversal": -residual[-18:].sum(axis=0) / vol,
        "residual_trend": residual[:-18].sum(axis=0) / vol,
        "trend_30d": log[-1] - log[0],
        "funding_spread": -carry,
        "low_idiosyncratic_vol": -vol,
        "low_beta": -beta,
    }


def directions(x):
    if len(x) < 5 or not np.isfinite(x).all():
        return None
    order = np.argsort(x)
    if x[order[1]] == x[order[2]] or x[order[-2]] == x[order[-3]]:
        return None
    side = np.zeros(len(x))
    side[order[:2]], side[order[-2:]] = -1, 1
    return side


def size(side, prices, limits):
    """Round down each target. Reject the entire basket if a hedge is infeasible."""
    qty = np.zeros(len(side))
    for j in np.flatnonzero(side):
        rule = limits[j]
        step = rule["step"]
        units = (Decimal(str(LEG)) / Decimal(str(prices[j])) // step) * step
        if not eligible(rule, units, prices[j]):
            return None
        qty[j] = side[j] * float(units)
    if abs(prices @ qty) > 40:
        return None
    return qty


def settle(p, low, high, payments, qty, stress):
    """Risk trigger uses the independent adverse extremes, then exits at next open."""
    cost = .002 if stress else .001
    entry = p[0]
    units = np.abs(qty)
    cash = -payments * qty
    cash[0] = 0
    funding = (cash + np.minimum(0, cash) * int(stress)).sum(axis=1).cumsum()
    worst = np.where(qty > 0, low, high)
    best = np.where(qty > 0, high, low)
    def value(px):
        return (px-entry) @ qty + funding - (px+entry) @ units * cost
    adverse = value(worst)
    hits = np.flatnonzero(adverse[:-1] <= -25)
    j = int(hits[0])+1 if hits.size else len(p)-1
    net = value(p)[j]
    return dict(net=float(net), cost=float((entry+p[j]) @ units * cost),
                funding=float(funding[j]), bars=j, trigger=bool(hits.size),
                low=float(min(adverse[:j].min(), net)), high=float(max(value(best)[:j].max(), net)))


def replay(frames, filters, year, selected=None):
    """Start each week flat. Separate each 164h holding period by one 4h bar."""
    times = frames[0].timestamp
    if any(not times.equals(f.timestamp) for f in frames[1:]):
        raise ValueError("misaligned basket")
    limits = [rules(filters[f.attrs["symbol"]]) for f in frames]
    def matrix(key):
        return np.column_stack([f[key].to_numpy(dtype=float) for f in frames])
    p, low, high = map(matrix, ("open", "low", "high"))
    payments = matrix("funding_per_unit")
    rates = payments / matrix("mark_open")
    close = matrix("close")
    result = []
    for i in range(182, len(p)-41):
        date = times.iloc[i]
        if (date.year != year or date.day_of_week != 0 or date.hour
                or times.iloc[i+41].year != year):
            continue
        for name, x in ranks(close, rates, i).items():
            if selected and name != selected:
                continue
            side = directions(x)
            qty = None if side is None else size(side, p[i], limits)
            for stress in (False, True):
                row = dict(start=str(date.date()), name=name, stress=stress, filled=qty is not None)
                if qty is not None:
                    window = slice(i, i+42)
                    row.update(settle(p[window], low[window], high[window],
                                      payments[window], qty, stress))
                    row['legs'] = {f.attrs['symbol']: float(q) for f, q in zip(frames, qty) if q}
                result.append(row)
    return result


def stats(rows):
    pnl = np.array([r.get("net", 0.) for r in rows])
    loss = -np.minimum(0, pnl).sum()
    peak = equity = CAPITAL
    dd = 0.
    for r in rows:
        peak = max(peak, equity+r.get('high', 0.))
        dd = max(dd, 100*(1-(equity+r.get('low', 0.))/peak))
        equity += r.get('net', 0.)
    return dict(weeks=len(rows), baskets=sum(r['filled'] for r in rows),
                net=round(float(pnl.sum()), 3), cost=round(sum(r.get('cost', 0.) for r in rows), 3),
                funding=round(sum(r.get('funding', 0.) for r in rows), 3),
                pf=round(float(np.maximum(0, pnl).sum()/loss), 4) if loss else None,
                drawdown_bound_pct=round(dd, 3), triggers=sum(r.get('trigger', False) for r in rows))


def evaluate(load, filters, stage, selected=None):
    if stage == "audit" and not selected:
        raise ValueError("freeze one candidate first")
    output = {}
    ledger = []
    for panel, symbols in PANELS.items():
        if stage == "train" and panel not in ("development", "replication"):
            continue
        frames = []
        for symbol in symbols:
            f = load(symbol)
            f.attrs["symbol"] = symbol
            frames.append(f)
        years = ([2024, 2025] if stage == "train" else
                 [2026] if panel in ("development", "replication") else [2024, 2025, 2026])
        for year in years:
            rows = replay(frames, filters, year, selected)
            if not rows:
                raise ValueError("empty experiment")
            for row in rows:
                row.update(year=year, panel=panel)
            ledger.extend(rows)
            for name in sorted({r["name"] for r in rows}):
                output.setdefault(name, {})[f"{panel}-{year}"] = {
                    key: stats([r for r in rows if r["name"] == name and r["stress"] == mode])
                    for key, mode in (("base", False), ("stress", True))}
    return output, ledger


def winner(output):
    """Rank by the weakest stressed cohort-year, with a fixed tie break."""
    return min(output, key=lambda name: (
        -min(cell['stress']['net'] for cell in output[name].values()), name))


def load(root, symbol):
    manifest = (HERE / "entry_panel.json" if symbol in FRESH else
                HERE / "neutral_panel.json" if symbol in PANELS["unseen"] else None)
    return load_data(root, symbol, manifest=manifest)



ANCHORS = ["BTCUSDT", "ETHUSDT"]


def anchor_size(p, limits):
    """Spend at most 300 each way. ETH absorbs BTC lot rounding."""
    qty = np.zeros(len(p))
    for j in [*range(2, len(p)), 0, 1]:
        price = p[j]
        target = 300 / (len(p)-2)
        if j < 2:
            hedged = -(qty[2:] @ p[2:])
            target = hedged / 2 if j == 0 else hedged - qty[0] * p[0]
        step = limits[j]['step']
        units = Decimal(str(target)) / Decimal(str(price)) // step * step
        if not eligible(limits[j], units, price):
            return None
        qty[j] = float(units) * (1 if j < 2 else -1)
    return qty if abs(qty @ p) <= 10 else None


def anchor_modes(close, i):
    if i < 182:
        raise ValueError("insufficient history")
    change = close[i-2] / close[i-182] - 1
    alts = change[2:].mean()
    return dict(always=True, weak_alts=bool(alts < 0),
                majors_lead=bool(change[:2].mean() > alts))


def monthly(frames, filters, years):
    names = [f.attrs["symbol"] for f in frames]
    if names[:2] != ANCHORS or len(set(names)) != len(names) or len(names) < 6:
        raise ValueError("invalid hedge universe")
    times = frames[0].timestamp
    if any(not times.equals(f.timestamp) for f in frames):
        raise ValueError("unaligned markets")
    limits = [rules(filters[s]) for s in names]
    p, low, high, fees, close = [np.column_stack([f[k] for f in frames])
                                 for k in ("open", "low", "high", "funding_per_unit", "close")]
    rows = []
    for i in range(182, len(times)-162):
        date = times.iloc[i]
        if date.year not in years or date.day != 1 or date.hour:
            continue
        qty = anchor_size(p[i], limits)
        for name, act in anchor_modes(close, i).items():
            for stress in (False, True):
                row = dict(start=str(date.date()), year=date.year, name=name, stress=stress,
                           signal=act, filled=act and qty is not None)
                if row["filled"]:
                    w = slice(i, i+163)
                    row.update(settle(p[w], low[w], high[w], fees[w], qty, stress))
                    row["legs"] = dict(zip(names, map(float, qty)))
                rows.append(row)
    return rows


def anchor_run(root, filters, stage, frozen=None):
    output, ledger = {}, []
    for panel, symbols in PANELS.items():
        original = panel in ("development", "replication")
        if stage == "train" and not original:
            continue
        frames = []
        for s in ANCHORS + sorted(set(symbols)-set(ANCHORS)):
            f = load(root, s)
            f.attrs['symbol'] = s
            frames.append(f)
        years = [2024, 2025] if stage == "train" else [2026] if original else [2024, 2025, 2026]
        rows = monthly(frames, filters, years)
        for r in rows:
            r.update(panel=panel)
            if frozen is None or r['name'] == frozen:
                ledger.append(r)
        for year in years:
            for name in sorted({r['name'] for r in rows}):
                if frozen and name != frozen:
                    continue
                cell = [r for r in rows if r['year'] == year and r['name'] == name]
                output.setdefault(name, {})[f"{panel}-{year}"] = {
                    k: stats([r for r in cell if r['stress'] == v])
                    for k, v in (("base", False), ("stress", True))}
    return output, ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--frozen", type=Path)
    parser.add_argument("--anchor", action="store_true")
    args = parser.parse_args()
    frozen = winner(json.loads(args.frozen.read_text())) if args.frozen else None
    meta = json.loads((HERE / "neutral_filters.json").read_text())["symbols"]
    run = anchor_run if args.anchor else evaluate
    report, trades = run(args.root if args.anchor else lambda s: load(args.root, s), meta,
                              "audit" if frozen else "train", frozen)
    args.out.write_text(json.dumps(report, allow_nan=False, indent=2)+"\n")
    args.out.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False)+"\n" for r in trades))
