"""FU-X130. Paired futures price response to aggressive flow. Offline only."""
from decimal import Decimal
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from funding_replay import load_archive
from lot_replay import rules, eligible
from union_lab import PANEL, data, HERE

CORE = "BTC ETH LTC BCH XRP BNB DOGE ADA LINK DOT TRX AVAX NEAR".split()
TRAIN = [name+"USDT" for name in CORE]
TRANSFER = [s for s in PANEL if s not in TRAIN]
CAPITAL = 5000.


def scores(flow, returns, i):
    """At midnight i, standardize day i-1 against the preceding 60 days."""
    if i < 61 or i > len(flow) or len(flow) != len(returns):
        raise ValueError("incomplete formation period")
    def standard(x):
        hist = x[i-61:i-1]
        sd = hist.std(axis=0)
        if not np.isfinite(sd).all() or (sd <= 1e-12).any():
            raise ValueError("invalid formation history")
        return (hist-hist.mean(axis=0))/sd, (x[i-1]-hist.mean(axis=0))/sd
    x, f = standard(flow)
    y, r = standard(returns)
    corr = np.mean(x*y, axis=0)
    denom = np.sqrt(np.maximum(.1, 1-corr**2))
    impact = (r-corr*f)/denom
    pressure = (f-corr*r)/denom
    return dict(resilient=impact, impact_fade=-impact, latent_demand=pressure,
                demand_fade=-pressure, absorption=np.where(f*impact < 0, impact, 0.),
                continuation=np.where(f*r>0, (r+f)/2, 0.))


def select_pair(values):
    if not np.isfinite(values).all() or len(values)<2:
        return None
    top, bottom = int(values.argmax()), int(values.argmin())
    if (values[top]<1.5 or values[bottom]>-1.5 or
            any((values == values[j]).sum()!=1 for j in (top,bottom))):
        return None
    return top, bottom


def book(prices, low, high, funding, q, stress):
    fee = .002 if stress else .001
    entry = prices[0]
    flow = -funding*q
    flow[0] = 0
    paid = (flow + int(stress)*np.minimum(flow, 0)).sum(axis=1).cumsum()

    def equity(x):
        return (x-entry)@q + paid - fee*((x+entry)@np.abs(q))

    worst = equity(np.where(q>0,low,high))
    best = equity(np.where(q>0,high,low))
    # First adverse excursion requests a paired exit at the NEXT open.
    trigger = np.flatnonzero(worst[:-1] <= -10)
    end = int(trigger[0])+1 if trigger.size else len(prices)-1
    path = equity(prices)
    net = float(path[end])
    return dict(bars=end, net=net, funding=float(paid[end]),
                cost=float((entry+prices[end])@np.abs(q)*fee), guard=bool(trigger.size),
                minimum=float(min(worst[:end].min(),net)), maximum=float(max(best[:end].max(),net)))


def panel(root, split):
    frames = {}
    limits = {}
    for file in ("demo_filters","neutral_filters","union_filters"):
        limits.update(json.loads((HERE/(file+".json")).read_text())["symbols"])
    if split == "history":
        path = HERE/"response_history.json"
        for s in sorted(json.loads(path.read_text())):
            frames[s] = load_archive(root,s,path)
    elif split == "formation":
        for s in TRAIN:
            path = HERE/("slow_history.json" if s in TRAIN[:5] else "expanded_history.json")
            frames[s] = load_archive(root,s,path)
    elif split in ("transfer","later"):
        for s in (TRANSFER if split=="transfer" else TRAIN):
            frames[s] = data(root, s, False)
    else:
        raise ValueError("invalid panel")
    grid = pd.DatetimeIndex(next(iter(frames.values())).timestamp)
    if (grid[0].hour or len(grid)%6 or not grid.equals(pd.date_range(grid[0],grid[-1],freq="4h"))
            or any(not grid.equals(pd.DatetimeIndex(x.timestamp)) for x in frames.values())):
        raise ValueError("unaligned prices")
    def matrix(key):
        return np.column_stack([x[key].to_numpy(dtype=float) for x in frames.values()])
    p, low, high, payment, close, buy, vol = (
        matrix(k) for k in ("open","low","high","funding_per_unit","close","taker_buy_volume","volume"))
    if (not np.isfinite(p+low+high+payment+close+buy+vol).all() or (low<=0).any()
            or (low>np.minimum(p,close)).any() or (high<np.maximum(p,close)).any()
            or (buy<0).any() or (vol<buy).any()):
        raise ValueError("invalid market data")
    def daily(x):
        return x.reshape(-1,6,len(frames)).sum(axis=1)
    flow = 2*daily(buy)/daily(vol)-1
    r = np.log(close[5::6]/p[::6])
    return (grid, list(frames), [rules(limits[s]) for s in frames],
            (p,low,high,payment), flow, r)


def run(dataset, chosen=None):
    grid, names, limits, arrays, flow, returns = dataset
    events = {}
    for day in range(61, len(flow)):
        for name, values in scores(flow,returns,day).items():
            if chosen is not None and name != chosen:
                continue
            pair = select_pair(values)
            events.setdefault(name, [])
            if pair:
                events[name].append((day*6,pair))
    if not events:
        raise ValueError("no rules")
    report = {}
    ledger = []
    for name, signals in events.items():
        report[name] = {}
        for mode, lag, stress in (("base",1,False),("stress",1,True),("delay",2,True)):
            next_entry = 0
            peak = cash = CAPITAL
            dd = worst = 0.
            rows = []
            halted = False
            for boundary, pair in signals:
                start = boundary+lag
                if start < next_entry or start+12 >= len(grid):
                    continue
                window = [x[start:start+13, pair] for x in arrays]
                opened = window[0][0]
                qty = []
                for price, j, sign in zip(opened,pair,(1,-1)):
                    rule = limits[j]
                    q = Decimal(125)/Decimal(str(price))//rule['step']*rule['step']
                    if eligible(rule,q,price):
                        qty.append(sign*float(q))
                if len(qty)!=2 or abs(opened@qty)>10:
                    continue
                trade = book(*window, np.array(qty), stress)
                exit_at = start+trade['bars']
                next_entry = exit_at+1
                peak = max(peak,cash+trade['maximum'])
                dd = max(dd,100*(1-(cash+trade['minimum'])/peak))
                worst = max(worst,100*(trade["maximum"]-trade["minimum"])/cash)
                cash += trade['net']
                rows.append(dict(rule=name, scenario=mode, start=str(grid[start]),
                                 end=str(grid[exit_at]), markets=[names[k] for k in pair],
                                 qty=qty, **trade))
                if dd>=5 or worst>=3:
                    halted = True
                    break
            ledger.extend(rows)
            wins = sum(max(0., x["net"]) for x in rows)
            losses = -sum(min(0., x["net"]) for x in rows)
            report[name][mode] = dict(trades=len(rows), net=round(cash-CAPITAL,4),
                pf=round(wins/losses,4) if losses else None, drawdown=round(dd,4),
                max_trade_range_pct=round(worst,4), halted=halted,
                cost=round(sum(x['cost'] for x in rows),4), funding=round(sum(x['funding'] for x in rows),4))
    return report, ledger


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("split", choices=("formation","transfer","later","history"))
    p.add_argument("--frozen")
    args = p.parse_args()
    results, trades = run(panel(args.root, args.split), args.frozen)
    out = Path("response_"+args.split+"_report.json")
    out.write_text(json.dumps(results, allow_nan=False, indent=2)+"\n")
    out.with_suffix(".jsonl").write_text("".join(json.dumps(t,allow_nan=False)+"\n" for t in trades))
