"""FU-X127. Historical risk replay of the daily union, not the paper runner's ledger."""
import argparse
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

import strategy_bollinger_trend_p20 as bol
import strategy_donchian_turtle as don
from funding_replay import load_archive
from family_screen import HOLD, DEV, REPLICA, load_data
from entry_quality import FRESH
from lot_replay import rules, eligible

HERE = Path(__file__).parent
SYMBOLS = ("BTC ETH SOL BNB XRP DOGE ADA LTC LINK DOT TRX AVAX NEAR ATOM UNI ETC BCH FIL "
           "APT ARB OP INJ SUI XLM HBAR ALGO VET SAND MANA AAVE").split()
PANEL = [s+"USDT" for s in SYMBOLS]
VARIANTS = ("union", "bollinger", "donchian", "agreement", "single", "union_long", "union_short")


def masks(d, variant):
    def direction(module):
        buy, sell = module.signal_masks(d)
        return buy.astype(int)-sell.astype(int)
    a, b = direction(bol), direction(don)
    both = (a == b) & (a != 0)
    side = np.sign(a+b)
    if variant == "bollinger":
        side = a
    elif variant == "donchian":
        side = b
    elif variant == "agreement":
        side = side.where(both, 0)
    elif variant == "single":
        side = side.where(~both, 0)
    elif variant == "union_long":
        side = side.clip(lower=0)
    elif variant == "union_short":
        side = side.clip(upper=0)
    elif variant != "union":
        raise ValueError("unknown rule")
    side.iloc[:260] = 0
    atr = don.atr14(d)
    target = np.where((b != 0) & (variant != "bollinger"), 6., 4.)
    return pd.DataFrame(dict(side=side, sl=d.close-side*2*atr, tp=d.close+side*target*atr))


def in_range(side, opening, sl, tp):
    return min(sl, tp, opening) > 0 and side*(opening-sl)>0 and side*(tp-opening)>0


def bracket(side, opening, low, high, sl, tp):
    bad, good = (low, high) if side == 1 else (high, low)
    if side*(bad-sl) <= 0:
        return (min(opening, sl) if side == 1 else max(opening, sl)), "stop"
    if side*(good-tp) >= 0:
        return tp, "target"
    return None, None


def data(root, s, early):
    if early:
        return load_archive(root, s, HERE/"slow_history.json").reset_index(drop=True)
    path = (HERE/"entry_panel.json" if s in FRESH else None if s in DEV or s in HOLD or s in REPLICA
            else HERE/"union_data.json")
    return load_data(root, s, manifest=path)


def prepare(root, early, additional=None, *, override=None):
    table = {}
    for file in ("demo_filters", "neutral_filters", "union_filters"):
        table.update(json.loads((HERE/(file+".json")).read_text())["symbols"])
    symbols = [s for s in PANEL if s in DEV and s != "SOLUSDT"] if early else PANEL
    if additional:
        if not early or set(symbols).intersection(additional):
            raise ValueError("expected new earlier markets")
        symbols = symbols + sorted(additional)
    bars, signals, limits = {}, {}, {}
    grid = None
    for symbol in symbols:
        d = override[symbol] if override is not None else additional[symbol] if additional and symbol in additional else data(root, symbol, early)
        times = pd.DatetimeIndex(d.timestamp)
        if grid is None:
            grid = times
        if not grid.equals(times) or times[0].hour or not times.equals(pd.date_range(times[0], times[-1], freq="4h")):
            raise ValueError("missing or misaligned market")
        daily = d.set_index('timestamp').resample("1D").agg(
            dict(open="first", high="max", low="min", close="last"))
        signals[symbol] = {v: masks(daily, v).to_numpy() for v in VARIANTS}
        bars[symbol] = d[["open","low","high","funding_per_unit"]].to_numpy()
        limits[symbol] = rules(table[symbol])
    return grid, bars, signals, limits


def simulate(prepared, variant, stress, lag, *, start_day=261):
    times, bars, signals, limits = prepared
    cash = peak = 5000.
    opening_day = cash
    drawdown = worst = 0.
    active = {}
    ledger = []
    fee = .002 if stress else .001
    halt = None
    if start_day < 261 or start_day*6 >= len(times):
        raise ValueError("start outside the warmed sample")
    for i in range(start_day*6, len(times)):
        final = i == len(times)-1
        if i%6 == 0:
            opening_day = cash + sum(pos["q"]*(bars[s][i,0]-pos["price"])+pos["funding"]-
                                     abs(pos["q"])*fee*(pos["price"]+bars[s][i,0]) for s, pos in active.items())
        if i%6 == lag and not final and not halt:
            for s in bars:
                if len(active) >= 3:
                    break
                if s in active:
                    continue
                side, sl, tp = signals[s][variant][i//6-1]
                p = bars[s][i,0]
                if not side or not in_range(side,p,sl,tp):
                    continue
                limit = limits[s]
                risk = min(10., cash*.002)
                raw = min(risk/(abs(p-sl)+.002*(p+sl)), 250./p)
                qty = Decimal(str(raw)) // limit["step"] * limit["step"]
                if not eligible(limit,qty,p):
                    continue
                active[s] = dict(q=side*float(qty), price=p, sl=sl, tp=tp, funding=0., bar=i)
        upside = downside = cash
        for s, pos in list(active.items()):
            p, lo, hi, payment = bars[s][i]
            q, entry = pos["q"], pos["price"]
            side = np.sign(q)
            if i > pos["bar"]:
                transfer = -q*payment
                pos["funding"] += transfer + int(stress)*min(0., transfer)
            price, why = (p, "end") if final else bracket(side,p,lo,hi,pos["sl"],pos["tp"])
            def value(px):
                return q*(px-entry) + pos["funding"] - fee*abs(q)*(entry+px)
            if final:
                bad = good = p
            else:
                bad, good = (lo, hi) if side > 0 else (hi, lo)
                if why == "stop":
                    bad = price
                if side*(good-pos["tp"]) > 0:
                    good = pos["tp"]
            upside += value(good)
            downside += value(bad)
            if price is not None:
                cash += value(price)
                ledger.append(dict(symbol=s, start=str(times[pos["bar"]]), end=str(times[i]),
                                   qty=q, reason=why, entry=entry, price=price,
                                   funding=pos["funding"], cost=fee*abs(q)*(entry+price), net=value(price)))
                del active[s]
        peak = max(peak, upside)
        drawdown = max(drawdown, 100*(1-downside/peak))
        worst = max(worst, 100*(1-downside/opening_day))
        if halt is None and (drawdown >= 5 or worst >= 3):
            halt = str(times[i])
    gross = sum(max(0., r["net"]) for r in ledger)
    losses = -sum(min(0., r["net"]) for r in ledger)
    if not np.isclose(gross-losses, cash-5000, atol=1e-7):
        raise ValueError("ledger mismatch")
    return dict(trades=len(ledger), net=round(cash-5000,4), drawdown=round(drawdown,4),
                worst_day=round(worst,4), halt=halt, pf=round(gross/losses,4) if losses else None,
                fees=round(sum(r["cost"] for r in ledger),4),
                funding=round(sum(r["funding"] for r in ledger),4)), ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--early", action="store_true")
    args = parser.parse_args()
    book = prepare(args.root, args.early)
    results = {}
    with args.output.with_suffix(".jsonl").open("w") as f:
        for name in VARIANTS:
            results[name] = {}
            for label, stress, lag in (("base", False, 1), ("stress", True, 1), ("late", True, 2)):
                stats, rows = simulate(book, name, stress, lag)
                results[name][label] = stats
                for row in rows:
                    print(json.dumps(dict(rule=name, scenario=label, **row), allow_nan=False), file=f)
    args.output.write_text(json.dumps(results, allow_nan=False, indent=2)+"\n")
