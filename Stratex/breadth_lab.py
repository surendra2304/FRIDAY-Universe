"""Daily market breadth research. No account or exchange order access."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import numpy as np
import pandas as pd

from funding_replay import load_archive
from union_lab import PANEL, HERE, data, prepare, simulate
from union_stability import rotate, summarize

FOUR = 14400000


def regimes(close):
    btc = close.BTCUSDT
    long_ma = btc.rolling(200).mean()
    rising = np.sign(btc-long_ma)
    breadth = (close > close.rolling(90).mean()).mean(axis=1)
    consensus = np.where(breadth >= .65, 1, np.where(breadth <= .35, -1, 0))
    momentum = np.sign(btc.diff(90))
    return dict(btc_sma=rising.fillna(0).to_numpy(),
                breadth=consensus,
                aligned=np.where(consensus == rising, consensus, 0),
                momentum=np.where(consensus == momentum, consensus, 0),
                bull_only=np.where((rising > 0) & (consensus > 0), 1, 0),
                quiet=np.where(btc.pct_change().rolling(14).std() <
                               btc.pct_change().rolling(90).std(), rising, 0))


def extension(symbol, payload, start, end):
    if start % FOUR or end % FOUR or end <= start:
        raise ValueError("invalid time interval")
    raw = payload["klines"]
    if ([row[0] for row in raw] != list(range(start,end,FOUR)) or
            any(row[6] != row[0]+FOUR-1 for row in raw)):
        raise ValueError("missing or invalid candles")
    d = pd.DataFrame([row[1:6] for row in raw], columns=["open","high","low","close","volume"], dtype=float)
    if (not np.isfinite(d.to_numpy()).all() or (d<=0).any().any() or
            (d.low > d[["open","close"]].min(axis=1)).any() or
            (d.high < d[["open","close"]].max(axis=1)).any()):
        raise ValueError("invalid prices")
    times = range(start,end,FOUR)
    d["timestamp"] = pd.to_datetime(list(times), unit="ms", utc=True)
    money = np.zeros(len(d))
    expected = [t for t in times if t%(2*FOUR)==0]
    receipts = payload["fundingRate"]
    if len(receipts) != len(expected):
        raise ValueError("missing or duplicate funding")
    for t, x in zip(expected, receipts):
        mark, rate = float(x["markPrice"]), float(x["fundingRate"])
        if (x["symbol"] != symbol or not 0 <= x["fundingTime"]-t < 1000 or
                not np.isfinite(mark+rate) or mark<=0):
            raise ValueError("wrong funding receipt")
        money[(t-start)//FOUR] = mark*rate
    d["funding_per_unit"] = money
    return d


def assemble(root, mode):
    if mode == "early":
        manifest = HERE/"expanded_history.json"
        extra = {s:load_archive(root,s,manifest).reset_index(drop=True)
                 for s in json.loads(manifest.read_text())}
        book = prepare(root, True, extra)
    elif mode == "december":
        x = json.loads((HERE/"december_union.json").read_text())
        if set(x["markets"]) != set(PANEL):
            raise ValueError("missing market")
        extended = {}
        for s in PANEL:
            old = data(root, s, False)
            new = extension(s,x["markets"][s],x["start"],x["end"])
            if old.timestamp.iloc[-1]+pd.Timedelta(hours=4) != new.timestamp.iloc[0]:
                raise ValueError("noncontiguous extension")
            extended[s] = pd.concat([old[new.columns],new],ignore_index=True)
        book = prepare(root, False, override=extended)
    else:
        book = prepare(root, False)
    grid, bars, signals, _ = book
    daily = pd.DataFrame({k: v[:,2] for k,v in bars.items()}, index=grid).resample("1D").last()
    gates = regimes(daily)
    for s, by_name in signals.items():
        for name, gate in gates.items():
            rule = by_name["union"].copy()
            rule[rule[:,0]!=gate,0] = 0
            by_name[name] = rule
    return book, ["union", "agreement", *gates.keys()]


def run_one(job):
    book, name, mode = job
    day = 261
    if mode=="december":
        day = int(book[0].searchsorted(pd.Timestamp("2026-12-01",tz="UTC")))//6
    offsets = list(range(0, len(book[1]), 3))
    out = {}
    for lag in (1,2):
        raw = []
        for k in offsets:
            r, _ = simulate(rotate(book, k), name, True, lag, start_day=day)
            raw.append(dict(priority=k, **r))
        out[str(lag)] = dict(summary=summarize(raw), runs=raw)
    return name, out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("mode", choices=("early","recent","december"))
    args = parser.parse_args()
    book, names = assemble(args.root,args.mode)
    with ProcessPoolExecutor(max_workers=3) as pool:
        result = dict(pool.map(run_one, [(book, name, args.mode) for name in names]))
    print(json.dumps(result, indent=2, allow_nan=False))
