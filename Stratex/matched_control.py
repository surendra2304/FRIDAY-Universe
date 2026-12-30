"""Exact fixed-direction label comparisons for the Dec 29 public sample."""

import argparse
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
from statistics import mean

import pandas as pd

from forward_cash_check import calculate
from prospective_control import run


def compare(sample):
    if not 2 <= len(sample) <= 12:
        raise ValueError("unexpected universe size")
    longs = set()
    observed = {}
    excess = {}
    for sym, (side, buy, sell) in sample.items():
        if type(side) is not int or side not in (-1, 1) or not all(isfinite(x) for x in (buy, sell)):
            raise ValueError("invalid directional outcome")
        if side == 1:
            longs.add(sym)
        observed[sym] = buy if side == 1 else sell
        excess[sym] = observed[sym] - buy

    def score(chosen):
        return mean(buy if s in chosen else sell for s, (_, buy, sell) in sample.items())

    population = [score(k) for k in combinations(sorted(sample), len(longs))]
    value = mean(observed.values())

    def worst(values):
        return min(mean(v for s, v in values.items() if s != drop) for drop in values)

    floor = worst(excess)
    return dict(
        longs=len(longs),
        shorts=len(sample) - len(longs),
        assignments=len(population),
        mean_pct=value,
        matched_mean_pct=mean(population),
        excess_pct=value - mean(population),
        at_least_as_good=sum(x >= value for x in population),
        worst_mean_pct=worst(observed),
        worst_excess_long_pct=floor,
        robust_excess=floor > 0,
        orders=0,
    )


def replay(path):
    checked = run(replay=path)
    source = Path(__file__).parent / "research" / "dec29_forward" / "watch.json"
    saved = json.loads(path.read_text())
    pairs = {}
    for sym, row in json.loads(source.read_text()).items():
        side = -row["signals"]["momentum"]
        quote = calculate(
            sym, dict(row, signals=dict(buy=1, sell=-1)), saved["receipts"][sym], pd.Timestamp(saved["observed"])
        )
        if checked["scores"][sym]["countertrend"] != quote["buy" if side == 1 else "sell"]:
            raise ValueError("countertrend mismatch")
        pairs[sym] = (side, quote["buy"], quote["sell"])
    return compare(pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("saved", type=Path)
    print(json.dumps(replay(parser.parse_args().saved), indent=2, allow_nan=False))
