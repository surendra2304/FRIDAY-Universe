"""FU-X124. Futures-only event study, one demo position maximum. Offline only."""
import argparse
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from neutral_lab import PANELS, HERE, load, rules, eligible

CAPITAL = 5000.
TRAIN = tuple(f"{p}-{y}" for p in ("development", "replication") for y in (2024, 2025))


def factors(d):
    c = d.close
    change = np.log(c).diff()
    vol = change.rolling(180).std().shift()
    span = d.high-d.low
    tr = pd.concat([span, abs(d.high-c.shift()), abs(d.low-c.shift())], axis=1).max(axis=1)
    return pd.DataFrame({
        "z": change / vol.replace(0, np.nan),
        "atr": tr.rolling(42).mean().shift(),
        "pressure": 2*d.taker_buy_volume/d.volume.replace(0, np.nan)-1,
        "clv": 2*(c-d.low)/span.replace(0, np.nan)-1,
        "turnover": d.volume / d.volume.rolling(42).median().shift().replace(0, np.nan),
        "trend": c.pct_change(180).shift(),
    }).shift(2)


def candidates(frames):
    """Rank by standardized shock size. Scores are signed directions."""
    f = [factors(d) for d in frames]
    z, atr, flow, clv, turn, trend = (
        np.column_stack([d[k] for d in f]) for k in f[0])
    ok = np.isfinite(z+atr+flow+clv+turn+trend) & (atr > 0)
    z = np.where(ok, z, 0.)
    side = np.sign(z)
    panic = (z <= -2) & (turn >= 2)
    pump = (z >= 2) & (turn >= 2)
    sweep = (np.abs(z) >= 2) & (turn >= 2)
    broad = (side * np.median(z, axis=1, keepdims=True) >= 1.)
    reject = side*clv < .25
    follow = (side*clv >= .7) & (side*flow > .10)
    return atr, {
        "panic_rebound": -z*panic,
        "pump_fade": -z*pump,
        "panic_absorption": -z*(panic & reject & (flow < -.1)),
        "pump_exhaustion": -z*(pump & reject & (flow > .1)),
        "isolated_rejection": -z*(sweep & ~broad & reject),
        "market_flush": -z*(panic & broad),
        "market_follow": z*(sweep & broad & follow),
        "trend_impulse": z*(sweep & follow & (side*trend > 0)),
        "uptrend_dip": -z*(panic & (trend > 0)),
        "downtrend_rally": -z*(pump & (trend < 0)),
        "sell_imbalance": z*(panic & follow),
        "buy_imbalance": z*(pump & follow),
    }


def fill(p, low, high, payments, qty, distance, stress):
    fee = .002 if stress else .001
    entry = p[0]
    stop = entry - np.sign(qty)*distance
    funding = trough = peak = worst = prev = 0.
    for j, px in enumerate(p):
        if j:
            change = -qty*payments[j]
            funding += change + (min(0., change) if stress else 0.)
        final = j == len(p)-1
        bad, good = (low[j], high[j]) if qty > 0 else (high[j], low[j])
        hit = not final and (bad-stop)*qty <= 0
        if hit:
            px = min(px, stop) if qty > 0 else max(px, stop)
            bad = px
        if final:
            bad = good = px
        def value(price):
            return qty*(price-entry) + funding - fee*abs(qty)*(entry+price)
        peak = max(peak, value(good))
        trough = min(trough, value(bad))
        worst = max(worst, prev-value(bad))
        prev = value(px)
        if hit:
            break
    return dict(bars=j, stop=bool(hit), net=float(value(px)), costs=float(fee*abs(qty)*(entry+px)),
                funding=float(funding), trough=float(trough), peak=float(peak), bar_drop=float(worst))


def replay(times, arrays, symbols, limits, atr, score, year, stress, hold=12):
    rows = []
    free = 0
    for i in np.flatnonzero((np.abs(score).max(axis=1)>0) & (times.year == year)):
        if i < free or i+hold >= len(times) or times[i+hold].year != year:
            continue
        j = np.abs(score[i]).argmax()
        s, rule = symbols[j], limits[j]
        opening = arrays[j][0][i]
        distance = 2.5*atr[i, j]
        if not 0 < distance < opening:
            continue
        raw = min(10/(distance+.002*(2*opening+distance)), 250/opening)
        units = Decimal(str(raw)) // rule['step'] * rule['step']
        if not eligible(rule, units, opening):
            continue
        qty = float(units)*np.sign(score[i, j])
        sl = slice(i, i+hold+1)
        r = fill(*(a[sl] for a in arrays[j]), qty, distance, stress)
        end = i+r['bars']
        rows.append(dict(symbol=s, start=str(times[i]), exit=str(times[end]),
                         qty=float(qty), entry=float(opening), **r))
        free = end+1
    return rows


def stats(rows):
    nets = np.array([r["net"] for r in rows])
    loss = -nets[nets < 0].sum()
    peak = cash = CAPITAL
    dd = 0.
    for r in rows:
        peak = max(peak, cash+r["peak"])
        dd = max(dd, 100*(1-(cash+r["trough"])/peak))
        cash += r["net"]
    return dict(trades=len(rows), net=round(float(nets.sum()), 4),
                pf=round(float(nets[nets>0].sum()/loss), 4) if loss else None,
                drawdown=round(dd, 4), worst=round(100*max((r['bar_drop'] for r in rows), default=0.)/CAPITAL, 4),
                fees=round(sum(r["costs"] for r in rows), 4),
                funding=round(sum(r["funding"] for r in rows), 4),
                stops=sum(r["stop"] for r in rows))


def choose(report):
    qualified = {}
    for name, cells in report.items():
        evaluated = [cells[k] for k in TRAIN]
        if (sum(x['trades'] for x in evaluated) >= 100 and all(
                x['net']>0 and (x['pf'] or 0)>=1.2 and x['drawdown']<5 and x['worst']<3
                for x in evaluated)):
            qualified[name] = min(x['net'] for x in evaluated)
    return max(sorted(qualified), key=qualified.get) if qualified else "cash"


def study(root, audit=None):
    meta = json.loads((HERE/"neutral_filters.json").read_text())["symbols"]
    report = {"base": {}, "stress": {}}
    ledger = []
    for panel, symbols in PANELS.items():
        train = panel in ("development", "replication")
        if audit is None and not train:
            continue
        frames = [load(root, s) for s in symbols]
        times = pd.DatetimeIndex(frames[0].timestamp)
        if any(not times.equals(pd.DatetimeIndex(d.timestamp)) for d in frames):
            raise ValueError("unaligned markets")
        arrays = [[d[k].to_numpy() for k in ("open","low","high","funding_per_unit")] for d in frames]
        limits = [rules(meta[s]) for s in symbols]
        atr, scores = candidates(frames)
        years = (2024, 2025) if audit is None else (2026,) if train else (2024, 2025, 2026)
        for name, score in scores.items():
            if audit is not None and name != audit:
                continue
            for y in years:
                for label in report:
                    rows = replay(times, arrays, symbols, limits, atr, score, y, label=="stress")
                    report[label].setdefault(name, {})[f"{panel}-{y}"] = stats(rows)
                    ledger.extend(dict(panel=panel, scenario=label, rule=name, **r) for r in rows)
    if not report["stress"]:
        raise ValueError("missing candidate")
    report["selection"] = choose(report["stress"]) if audit is None else "diagnostic"
    return report, ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--diagnostic")
    args = parser.parse_args()
    report, rows = study(args.root, args.diagnostic)
    args.output.write_text(json.dumps(report, allow_nan=False, indent=2)+"\n")
    args.output.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False)+"\n" for r in rows))
