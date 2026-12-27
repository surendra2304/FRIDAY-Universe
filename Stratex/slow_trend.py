"""FU-X121. Low turnover historical demo research. Never connects to an account."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from funding_replay import load_archive
from neutral_lab import load, HERE, CAPITAL, PANELS, rules, eligible


def signals(close, i):
    if i < 1082:
        raise ValueError("180 days of closed history required")
    t = i-2
    price = close[t]
    votes = [int(np.sign(price-close[t-6*d])) for d in (30, 90, 180)]
    direction = votes[0] if len(set(votes)) == 1 else 0
    window = close[t-540:t]
    channel = int(price > window.max()) - int(price < window.min())
    return {"consensus": direction, "majority": int(np.sign(sum(votes))),
            "long_only": max(0, direction), "short_only": min(0, direction),
            "monthly_long": max(0, direction), "monthly_both": direction,
            "monthly_average": int(price > close[t-1079:t+1].mean()),
            "channel": channel, "cash": 0}


def trade(p, low, high, pay, start, finish, qty, stress):
    """First touch at stop or worse gap. Exit boundary pays funding before sale."""
    entry = p[start]
    stop = entry * (1 - np.sign(qty)*.15)
    prices, funding, worst, best, opens = [], 0., [], [], []
    fee = .002 if stress else .001

    def value(x):
        return (x-entry)*qty + funding - abs(qty)*(entry+x)*fee

    for j in range(start, finish+1):
        opens.append(value(p[j]) if j > start else 0.)
        if j > start:
            transfer = -qty * pay[j]
            funding += transfer + (min(transfer, 0.) if stress else 0.)
        bad, good = (low[j], high[j]) if qty > 0 else (high[j], low[j])
        hit = j < finish and (bad-stop)*qty <= 0
        if hit:
            bad = min(stop, p[j]) if qty > 0 else max(stop, p[j])
        exit_price = bad if hit else p[j]
        worst.append(value(bad if j < finish else p[j]))
        best.append(value(good if j < finish else p[j]))
        prices.append(value(exit_price))
        if hit:
            break
    return dict(start=start, end=j, qty=qty, net=prices[-1], funding=funding,
                cost=abs(qty)*(entry+exit_price)*fee, worst=worst, best=best,
                path=prices, opens=opens, stopped=bool(hit))


def stream(frame, limit, name, stress, year):
    p, low, high, pay, c = [frame[k].to_numpy(dtype=float) for k in
                            ("open", "low", "high", "funding_per_unit", "close")]
    times = frame.timestamp
    within = np.flatnonzero(times.dt.year.to_numpy() == year)
    if not len(within):
        raise ValueError("missing replay year")
    days = [i for i in within if i >= 1082 and times.iloc[i].hour == 0]
    if not days:
        raise ValueError("no post-warmup decisions")
    last = int(within[-1])
    decisions = []
    side = 0
    for i in days:
        i = int(i)
        if name.startswith("monthly_") and times.iloc[i].day != 1:
            continue
        advice = signals(c, i)[name]
        if name == "channel" and not advice and side:
            trailing = c[i-182:i-2]
            if side*(c[i-2] - (trailing.min() if side > 0 else trailing.max())) > 0:
                advice = side
        if advice != side:
            decisions.append((i, advice))
            side = advice
    decisions.append((last, 0))
    rows, skipped = [], 0
    for (i, side), (j, _) in zip(decisions, decisions[1:]):
        if not side or i >= j:
            continue
        step = limit["step"]
        units = Decimal("90") / Decimal(str(p[i])) // step * step
        if not eligible(limit, units, p[i]):
            skipped += 1
            continue
        # No re-entry while an unchanged signal persists after a protective exit.
        rows.append(trade(p, low, high, pay, i, j, side*float(units), stress))
    return rows, skipped


def portfolio(frames, limits, name, stress, year):
    times = next(iter(frames.values())).timestamp
    equity = np.full(len(times), CAPITAL)
    downside, upside = np.zeros(len(times)), np.zeros(len(times))
    opening_adjustment = np.zeros(len(times))
    ledger, skipped = [], 0
    for s, frame in frames.items():
        if not times.equals(frame.timestamp):
            raise ValueError("unaligned prices")
        rows, missing = stream(frame, limits[s], name, stress, year)
        skipped += missing
        for r in rows:
            w = slice(r['start'], r['end']+1)
            path = np.array(r.pop("path"))
            opening_adjustment[w] += r.pop("opens") - path
            downside[w] += r.pop("worst") - path
            upside[w] += r.pop("best") - path
            equity[w] += path
            equity[r['end']+1:] += r['net']
            ledger.append(dict(symbol=s, **r, start_time=str(times.iloc[r['start']]),
                               end_time=str(times.iloc[r['end']])))
    peak = np.maximum.accumulate(equity + upside)
    loss = -sum(min(0, r['net']) for r in ledger)
    gain = sum(max(0, r['net']) for r in ledger)
    if not np.isclose(equity[-1]-CAPITAL, gain-loss, atol=1e-7):
        raise ValueError("bad ledger")
    days = np.arange(0, len(times), 6)
    trough = np.minimum.reduceat(equity + downside, days)
    opening = (equity + opening_adjustment)[days]
    return dict(net=round(gain-loss, 4), trades=len(ledger), skipped=skipped,
                pf=round(gain/loss, 4) if loss else None,
                cost=round(sum(r['cost'] for r in ledger), 4),
                funding=round(sum(r['funding'] for r in ledger), 4),
                stopped=sum(r['stopped'] for r in ledger),
                worst_day=round(float(100*(1-trough/opening).max()), 4),
                drawdown_bound=round(float(100*(1-(equity+downside)/peak).max()), 4)), ledger


def run(root, phase, choice=None):
    meta = json.loads((HERE/"neutral_filters.json").read_text())["symbols"]
    output, rows = {}, []
    for group, symbols in PANELS.items():
        if phase == "train" and group not in ("development", "replication"):
            continue
        if phase == "earlier" and group != "development":
            continue
        if phase == "earlier":
            # SOL settled more frequently than the supported 8h grid.
            symbols = [s for s in symbols if s != "SOLUSDT"]
            frames = {s: load_archive(root, s, HERE/"slow_history.json").reset_index(drop=True)
                      for s in symbols}
        else:
            frames = {s: load(root, s) for s in symbols}
        limits = {s: rules(meta[s]) for s in symbols}
        years = ([2022, 2023] if phase == "earlier" else [2024, 2025] if phase == "train"
                 else [2026] if group in ("development", "replication") else [2024, 2025, 2026])
        for year in years:
            for name in ([choice] if choice else list(signals(np.ones(1083), 1082))):
                cell = output.setdefault(name, {}).setdefault(f"{group}-{year}", {})
                for stress in (False, True):
                    stats, ledger = portfolio(frames, limits, name, stress, year)
                    cell["stress" if stress else "base"] = stats
                    rows.extend(dict(panel=group, year=year, stress=stress, rule=name, **r)
                                for r in ledger)
    return output, rows


def select(report):
    """Choose by weakest cost-stressed year, with cash as the fallback."""
    return min(report, key=lambda n: (-min(r["stress"]["net"] for r in report[n].values()), n))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--phase', choices=['train', 'earlier', 'audit'], default='train')
    p.add_argument('--diagnostic', choices=['consensus', 'majority', 'channel', 'long_only', 'short_only', 'monthly_long', 'monthly_both', 'monthly_average'])
    args = p.parse_args()
    results, ledger = run(args.root, args.phase, args.diagnostic)
    args.output.write_text(json.dumps(results, allow_nan=False, indent=2)+"\n")
    args.output.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False)+"\n"
                                                        for r in ledger))
