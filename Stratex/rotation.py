"""FU-X113. Offline cross-market strength with fixed gross sizing."""
import argparse
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from carry_filter import replication_history
from carry_stress import STEPS as DEV, REPLICATION, PERIODS, load_window

STEPS = DEV | REPLICATION


def _panel(frames):
    if set(frames) != set(STEPS):
        raise ValueError("Six markets required")
    grid = pd.DatetimeIndex(frames["BTCUSDT"].timestamp)
    if not len(grid) or grid[0] != pd.Timestamp(year=grid[0].year, month=1, day=1, tz="UTC"):
        raise ValueError("Start with UTC January")
    if not grid.equals(pd.date_range(grid[0], periods=len(grid), freq="4h")):
        raise ValueError("Broken grid")
    panel = {}
    for symbol, frame in frames.items():
        values = frame[["open", "high", "low", "close", "mark_close", "funding_per_unit"]]
        if (not grid.equals(pd.DatetimeIndex(frame.timestamp))
                or not np.isfinite(values.to_numpy()).all()
                or (values.iloc[:, :-1] <= 0).any().any()
                or (values.low > values[["open", "close"]].min(axis=1)).any()
                or (values.high < values[["open", "close"]].max(axis=1)).any()):
            raise ValueError("Invalid market data")
        panel[symbol] = list(values.itertuples(index=False))
    return grid, panel


def simulate(frames, *, stress=False, reverse=False):
    grid, bars = _panel(frames)
    fee = .002 if stress else .001
    cash = peak = 10000.
    drawdown = 0.
    months = []
    for i, dt in enumerate(grid):
        if i < 186 or dt.day != 1 or dt.hour:
            continue
        rank = sorted((bars[s][i-6].open / bars[s][i-186].open, s) for s in STEPS)
        if rank[0][0] == rank[-1][0]:
            continue
        if reverse:
            rank.reverse()
        start = cash
        pair = {"month": dt.strftime("%Y-%m"), "long": rank[-1][1], "short": rank[0][1],
                "costs": 0., "funding": 0., "stops": 0}
        active = {}
        for side, symbol in [(1, pair["long"]), (-1, pair["short"])]:
            price = bars[symbol][i].open
            step = Decimal(STEPS[symbol])
            size = float((Decimal(500) / Decimal(str(price)) // step) * step)
            if not size:
                raise ValueError("Below minimum size")
            active[symbol] = (side * size, price, price * (1 - side * .1))
            pair["costs"] += size * price * fee
            cash -= size * price * fee

        for j in range(i, len(grid)):
            # Decide the timed exit before looking at this bar's stop events.
            timed = len(active) == 1 or grid[j].month != dt.month
            adverse = marked = cash
            for s, (qty, entry, stop) in list(active.items()):
                bar = bars[s][j]
                payment = -qty * bar.funding_per_unit if j > i else 0.
                if stress and payment < 0:
                    payment *= 2
                cash += payment
                pair["funding"] += payment
                worst = bar.low if qty > 0 else bar.high
                stopped = not timed and qty * (worst - stop) <= 0
                if timed:
                    worst = bar.open
                elif stopped:
                    worst = min(stop, bar.open) if qty > 0 else max(stop, bar.open)
                    pair["stops"] += 1
                exit_now = timed or stopped or j == len(grid) - 1
                px = worst if timed or stopped else (bar.close if exit_now else bar.mark_close)
                cost = abs(qty) * px * fee
                adverse += payment + qty * (worst-entry) - abs(qty) * worst * fee
                marked += payment + qty * (px-entry) - cost
                if exit_now:
                    cash += qty * (px-entry) - cost
                    pair["costs"] += cost
                    del active[s]
            drawdown = max(drawdown, 100 * (peak - min(marked, adverse)) / peak)
            peak = max(peak, marked)
            if not active:
                break
        months.append(dict(pair, net=cash-start))
    gains = sum(max(0, m["net"]) for m in months)
    losses = sum(max(0, -m["net"]) for m in months)
    return dict(net=cash-10000, drawdown_pct=drawdown, months=months,
                profit_factor=gains/losses if losses else None)


def study(root):
    results = []
    for year in PERIODS:
        data = {s: (load_window if s in DEV else replication_history)(root, s, year)
                for s in STEPS}
        for stress in (False, True):
            normal, control = (simulate(data, stress=stress, reverse=r) for r in (False, True))
            passed = (normal["net"] > max(0, control["net"]) and normal["drawdown_pct"] <= 5
                      and (normal["profit_factor"] or 0) >= 1.2)
            results.append(dict(year=year, stress=stress, passed=passed,
                                normal=normal, control=control))
    return dict(qualified=all(r["passed"] for r in results if r["stress"]), results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    print(json.dumps(study(parser.parse_args().archive), allow_nan=False, indent=2))
