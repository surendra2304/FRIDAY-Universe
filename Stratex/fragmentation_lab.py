"""Offline trade-size and participation study. Requires archived candles only."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import prices
from premium_lab import TRAIN, OTHER, replay, series
from union_lab import HERE, data

NEW = "ETC ATOM XLM DOT UNI FIL".split()


def signals(d):
    cols = ["open", "close", "count", "quote_volume", "taker_buy_quote_volume"]
    if (
        d.empty
        or str(d.index.tz) != "UTC"
        or not d.index.equals(pd.date_range(d.index[0].floor("h"), periods=len(d), freq="h"))
        or not np.isfinite(d[cols]).all().all()
        or (d[cols[:2]] <= 0).any().any()
        or (d["count"] < 0).any()
        or (d.quote_volume < 0).any()
        or ((d["count"] == 0) != (d.quote_volume == 0)).any()
        or (d["count"] % 1 != 0).any()
        or not d.taker_buy_quote_volume.between(0, d.quote_volume).all()
    ):
        raise ValueError("invalid hourly activity panel")

    idle = d["count"] == 0
    if idle.any():
        fields = ["open", "close", "high", "low"]
        if not set(fields).issubset(d) or (d.loc[idle, fields].nunique(axis=1, dropna=False) != 1).any():
            raise ValueError("zero volume with price movement")

    def surprise(x):
        past = x.groupby(d.index.hour).transform(lambda h: h.shift().rolling(14).median())
        return x / past

    size = surprise(d.quote_volume / d["count"])
    activity = surprise(d["count"].mask(idle))
    imbalance = 2 * d.taker_buy_quote_volume / d.quote_volume - 1
    # An average size shock is a proxy. Public bars cannot identify traders.
    pressure = imbalance.where(imbalance.abs() >= 0.15, 0.0)
    split = pressure.where((activity >= 2) & (size <= 0.65), 0.0) * activity.fillna(0)
    large = pressure.where((size >= 2) & (activity >= 0.75), 0.0) * size.fillna(0)
    out = {}
    for label, vector in (("split", split), ("large", large)):
        out[label + "_follow"] = vector.to_numpy()
        out[label + "_fade"] = -vector.to_numpy()
        out[label + "_absorbed"] = -vector.where((d.close - d.open) * vector < 0, 0.0).to_numpy()
    # Separately study the top percentile of signed count/size divergence.
    # Use a prior four-week distribution and never include the signal itself.
    skew = np.log(activity / size)
    for label, weight in (("count_tail", skew), ("size_tail", -skew)):
        strength = imbalance * weight.clip(lower=0)
        cutoff = strength.abs().shift(1).rolling(24 * 28).quantile(0.99)
        event = strength.where(strength.abs() > cutoff, 0.0)
        out[label + "_follow"] = event.to_numpy()
        out[label + "_fade"] = -event.to_numpy()
    return out


def extra(root, hourly, symbol):
    grid = pd.date_range("2024-01-01", "2026-12-01", freq="h", tz="UTC", inclusive="left")
    files = json.loads((HERE / "fragmentation_files.json").read_text())[symbol]["klines"]
    d = prices(hourly / "klines", files, grid)
    if (
        not np.isfinite(d[["low", "high"]]).all().all()
        or (d.low <= 0).any()
        or (d.low > d[["open", "close"]].min(axis=1)).any()
        or (d.high < d[["open", "close"]].max(axis=1)).any()
    ):
        raise ValueError("invalid price bounds")
    fund = data(root, symbol, False)
    if not grid[::4].equals(pd.DatetimeIndex(fund.timestamp)):
        raise ValueError("funding coverage mismatch")
    money = np.zeros(len(grid))
    money[::4] = fund.funding_per_unit.to_numpy()
    d["funding"] = money
    d["atr"] = (
        (np.maximum(d.high, d.close.shift().fillna(d.high)) - np.minimum(d.low, d.close.shift().fillna(d.low)))
        .rolling(48)
        .mean()
    )
    d.index = grid
    return d


def run(root, hourly, panel):
    assets = {"train": TRAIN, "later": TRAIN, "transfer": OTHER, "extra": NEW}[panel]
    frames = {}
    for name in assets:
        s = name + "USDT"
        frames[s] = extra(root, hourly, s) if panel == "extra" else series(root, hourly, s, panel)
    results = {}
    with open(f"fragmentation_{panel}.jsonl", "w") as ledger:
        for scenario, lag, stress in (("base", 1, False), ("stress", 1, True), ("late", 3, True)):
            for k, v in replay(frames, lag, stress, signal_fn=signals).items():
                for r in v.pop("rows"):
                    print(json.dumps(dict(rule=k, scenario=scenario, **r), allow_nan=False), file=ledger)
                results.setdefault(k, {})[scenario] = v
    Path(f"fragmentation_{panel}.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("hourly", type=Path)
    parser.add_argument("panel", choices=["train", "transfer", "later", "extra"])
    run(**vars(parser.parse_args()))
