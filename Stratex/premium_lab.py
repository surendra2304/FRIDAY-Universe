"""FU-X131. Offline hourly futures premium response. Cash until a candidate qualifies."""
import argparse
from decimal import Decimal
from pathlib import Path
import json

import numpy as np
import pandas as pd

from carry_stress import prices
from funding_replay import load_archive
from union_lab import data, HERE
from lot_replay import rules, eligible

TRAIN = "BTC ETH LTC BCH XRP BNB".split()
OTHER = "ADA DOGE LINK TRX AVAX NEAR".split()


def signals(d):
    """At the close of hour t, calibrate only on the preceding two weeks."""
    p = d.premium
    past = p.shift(1).rolling(336)
    z = (p-past.mean())/past.std().clip(lower=.00015)
    jump = z.where((z.abs()>=3) & (p.abs()>=.001), 0.)
    move = d.close.pct_change(6)
    prior = jump.shift(1).fillna(0)
    def keep(x, condition):
        return x.where(condition, 0.).to_numpy()
    return dict(dislocation=-jump.to_numpy(), continuation=jump.to_numpy(),
                trapped_shorts=keep(-jump, (jump<0)&(move>0)),
                trapped_longs=keep(-jump, (jump>0)&(move<0)),
                washout=keep(-jump, (jump<0)&(move<-.03)),
                chase=keep(jump, (jump>0)&(move>.03)),
                cooling=keep(-prior, (z.abs()<1.5)&(p.abs()<p.shift().abs())),
                persistent=keep(jump, jump*prior>0))


class DailyRisk:
    """UTC accounting, including the overnight mark before boundary funding."""

    def __init__(self):
        self.day = None
        self.worst = 0.
        self.breached = False

    def record(self, hour, opening, trough):
        if self.day != hour//24:
            self.day = hour//24
            self.start = opening
            self.breached = False
        loss = 100*(1-trough/self.start)
        self.worst = max(self.worst, loss)
        self.breached |= bool(loss >= 3.)
        return self.breached


def episode(p, low, high, payment, q, distance, stress, *, guard=None, offset=0, cash=5000.,
            active=None, horizon=None):
    if active is None:
        active = np.ones(len(p), dtype=bool)
    if horizon is None:
        horizon = len(p)-1
    if len(active) != len(p) or not active[0] or not 0 < horizon < len(p):
        raise ValueError("unavailable entry or invalid horizon")
    if distance<=0 or q==0 or len(p)<2 or not np.isfinite(p+low+high+payment).all():
        raise ValueError("invalid position")
    entry, side = p[0], np.sign(q)
    stop, tp = entry-side*distance, entry+side*2*distance
    fee = .002 if stress else .001
    funding = peak = trough = 0.
    for j, opening in enumerate(p):
        before = cash if not j else cash + q*(opening-entry) + funding - abs(q)*fee*(entry+opening)
        if j:
            paid = -q*payment[j]
            funding += paid + int(stress)*min(paid,0.)
        def value(level):
            return q*(level-entry) + funding - abs(q)*fee*(entry+level)
        if not active[j]:
            if guard is not None:
                guard.record(offset+j, before, cash+value(opening))
            peak = max(peak,value(opening))
            trough = min(trough,value(opening))
            continue
        if j >= horizon:
            reason, px = "time", opening
            worst = best = opening
        else:
            worst, best = (low[j],high[j]) if q>0 else (high[j],low[j])
            reason = None
            if side*(worst-stop)<=0:
                px = worst = min(opening,stop) if q>0 else max(opening,stop)
                reason = "stop"
            if side*(best-tp)>=0:
                best = tp
                if reason is None:
                    px, reason = tp, "target"
        if guard is not None:
            guard.record(offset+j, before, cash+value(worst))
        peak = max(peak,value(best))
        trough = min(trough,value(worst))
        if reason is not None:
            return dict(hours=j, reason=reason, net=float(value(px)), funding=float(funding),
                        cost=float(abs(q)*fee*(entry+px)), peak=float(peak), trough=float(trough))
    raise ValueError("unavailable exit")


def series(root, hourly, symbol, panel):
    start, end = (("2022-01-01","2024-01-01") if panel=="train" else
                  ("2024-01-01","2026-12-01"))
    grid = pd.date_range(start,end,freq="1h",tz="UTC",inclusive="left")
    paths = json.loads((HERE/"premium_files.json").read_text())[symbol]
    def read(kind):
        selected = {k:v for k,v in paths[kind].items()
                    if start[:7] <= k.split("-1h-")[1][:7] < end[:7]}
        return prices(hourly/kind, selected, grid)
    quote = read("klines")
    index = read("premiumIndexKlines")
    if not np.isfinite(index.close).all() or not np.isfinite(quote[["open","low","high","close"]]).all().all():
        raise ValueError("missing quote")
    if (quote.low<=0).any() or (quote.low>quote[["open","close"]].min(axis=1)).any() or (
            quote.high<quote[["open","close"]].max(axis=1)).any():
        raise ValueError("invalid price")
    if panel=="train":
        manifest = "expanded_history.json" if symbol=="BNBUSDT" else "slow_history.json"
        f = load_archive(root, symbol, HERE/manifest)
    else:
        f = data(root,symbol,False)
    if not grid[::4].equals(pd.DatetimeIndex(f.timestamp)):
        raise ValueError("funding coverage mismatch")
    money = np.zeros(len(grid))
    money[::4] = f.funding_per_unit.to_numpy()
    quote = quote.assign(premium=index.close, funding=money)
    span = pd.concat([quote.high-quote.low,(quote.high-quote.close.shift()).abs(),
                      (quote.low-quote.close.shift()).abs()],axis=1)
    quote["atr"] = span.max(axis=1).rolling(48).mean()
    quote.index = grid
    return quote


def replay(frames, lag, stress, *, signal_fn=signals):
    limits = json.loads((HERE/"demo_filters.json").read_text())["symbols"]
    limits.update(json.loads((HERE/"neutral_filters.json").read_text())["symbols"])
    ordered = sorted(frames)
    lot = {s:rules(limits[s]) for s in ordered}
    series_by_symbol = {s:signal_fn(d) for s,d in frames.items()}
    books = {s:[d[k].to_numpy() for k in ("open","low","high","funding","atr")] for s,d in frames.items()}
    active = {s:d["count"].to_numpy()>0 for s,d in frames.items()}
    times = frames[ordered[0]].index
    results = {}
    for name in series_by_symbol[ordered[0]]:
        score = np.column_stack([series_by_symbol[s][name] for s in ordered])
        rows = []
        free = 0
        balance = high = 5000.
        drawdown = swing = 0.
        halted = False
        guard = DailyRisk()
        for t in np.flatnonzero(np.abs(score).max(axis=1)>0):
            # t is the open timestamp of the signal candle. Wait until it
            # closes and then another lag hours. Never fill on the signal bar.
            start = t+1+lag
            if start<free or start+48>=len(times):
                continue
            j = np.abs(score[t]).argmax()
            s = ordered[j]
            if not active[s][start]:
                continue
            level = books[s][0][start]
            distance = max(.015*level, 3*books[s][4][t])
            if not 0 < distance < .45*level:
                continue
            amount = min(10/(distance+.002*(2*level+distance)),250/level)
            step = lot[s]["step"]
            q = Decimal(str(amount))//step*step
            if not eligible(lot[s], q, level):
                continue
            signed = float(q)*np.sign(score[t,j])
            end = start+48
            while end < len(times) and not active[s][end]:
                end += 1
            obs = episode(*(x[start:end+1] for x in books[s][:4]),signed,distance,stress,
                          guard=guard, offset=start, cash=balance, active=active[s][start:end+1], horizon=48)
            finish = start+obs["hours"]
            free = finish+1
            rows.append(dict(symbol=s, detected=str(times[t+1]), entry=str(times[start]),
                             exit=str(times[finish]), price=float(level), qty=float(signed), **obs))
            high = max(high,balance+obs["peak"])
            drawdown = max(drawdown,100*(1-(balance+obs["trough"])/high))
            swing = max(swing,100*(obs["peak"]-obs["trough"])/balance)
            balance += obs["net"]
            if drawdown >= 5 or swing >= 3 or guard.worst >= 3:
                halted = True
                break
        gross = sum(max(x["net"],0) for x in rows)
        loss = -sum(min(x["net"],0) for x in rows)
        results[name] = dict(trades=len(rows), net=round(balance-5000,4), halted=halted,
                             pf=round(gross/loss,4) if loss else None,
                             drawdown=round(drawdown,4), worst_day=round(guard.worst,4),
                             max_episode_range_pct=round(swing,4),
                             fees=round(sum(r["cost"] for r in rows),4), rows=rows)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("hourly",type=Path)
    parser.add_argument("panel",choices=("train","later","transfer"))
    args = parser.parse_args()
    symbols = [s+"USDT" for s in (OTHER if args.panel=="transfer" else TRAIN)]
    frames = {s:series(args.root,args.hourly,s,args.panel) for s in symbols}
    results = {}
    with open(f"premium_{args.panel}.jsonl","w") as ledger:
        for label, delay, charged in (("base",1,False),("stress",1,True),("late",3,True)):
            for name, record in replay(frames,delay,charged).items():
                for r in record.pop("rows"):
                    print(json.dumps(dict(rule=name,scenario=label,**r),allow_nan=False),file=ledger)
                results.setdefault(name,{})[label] = record
    Path(f"premium_{args.panel}.json").write_text(json.dumps(results,allow_nan=False,indent=2)+"\n")
