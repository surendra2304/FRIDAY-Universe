"""Hourly derivatives positioning research. No account or order access."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from premium_lab import series, replay

PANELS = {
    "formation": ("2024-01-01", ("BTCUSDT", "ETHUSDT")),
    "later": ("2026-09-01", ("BTCUSDT", "ETHUSDT")),
    "transfer": ("2026-09-01", ("BNBUSDT", "XRPUSDT")),
}
FIELDS = {
    "sum_open_interest": "oi",
    "sum_toptrader_long_short_ratio": "leader",
    "count_long_short_ratio": "crowd",
    "count_toptrader_long_short_ratio": "top_count",
}


def align(raw, grid, symbol):
    if raw.empty or not raw.symbol.eq(symbol).all() or not grid.is_monotonic_increasing or not grid.is_unique:
        raise ValueError("invalid source or grid")
    data = raw[list(FIELDS)].rename(columns=FIELDS).astype(float)
    data["published"] = pd.to_datetime(raw.create_time, utc=True, errors="raise")
    data = data.drop_duplicates().sort_values("published")
    if data.published.isna().any() or data.published.duplicated().any():
        raise ValueError("ambiguous observation")
    # Candle t closes at t+60. Reserve five minutes for source availability.
    cutoff = grid + pd.Timedelta(minutes=55)
    selected = pd.merge_asof(
        pd.DataFrame(dict(cutoff=cutoff)),
        data,
        left_on="cutoff",
        right_on="published",
        direction="backward",
        tolerance=pd.Timedelta(minutes=10),
    )
    values = selected[list(FIELDS.values())].set_axis(grid)
    return values.where(np.isfinite(values) & (values > 0))


def signals(d):
    move = np.log(d[["leader", "crowd", "top_count", "oi"]]).diff(6)
    gap = move.leader - move.crowd

    def rank(x):
        past = x.shift().rolling(168, min_periods=150)
        z = (x - past.mean()) / past.std().clip(lower=0.015)
        return z.where((x.abs() >= 0.05) & (z.abs() >= 2) & (x * z > 0), 0.0)

    pressure = rank(gap)
    valid = move.notna().all(axis=1)

    def keep(x, condition=True):
        return x.where(condition & valid, 0.0).to_numpy()

    return dict(
        divergence=keep(pressure),
        fade=keep(-pressure),
        opposed=keep(pressure, move.leader * move.crowd < 0),
        expansion=keep(pressure, move.oi >= np.log(1.02)),
        unwind=keep(-pressure, move.oi <= np.log(0.98)),
        size_skew=keep(rank(move.leader - move.top_count)),
    )


def run(root, hourly, metrics, split):
    manifest = json.loads(Path(__file__).with_name("positioning_files.json").read_bytes())
    date, assets = PANELS[split]
    days = pd.date_range(date, periods=91, tz="UTC")
    grid = pd.date_range(date, periods=91 * 24, freq="h", tz="UTC")
    frames = {}
    coverage = {}
    for sym in assets:
        data = []
        for day in days:
            name = f"{sym}-metrics-{day.date()}.zip"
            path = metrics / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != manifest[name]:
                raise ValueError("checksum mismatch")
            data.append(pd.read_csv(path))
        values = align(pd.concat(data, ignore_index=True), grid, sym)
        coverage[sym] = int(values.notna().all(axis=1).sum())
        if coverage[sym] < 0.97 * len(grid):
            raise ValueError(f"insufficient coverage {sym} {coverage[sym]}")
        frames[sym] = series(root, hourly, sym, "later").loc[grid].join(values)
    result = {}
    for mode, lag, stress in (("base", 1, False), ("stress", 1, True), ("late", 3, True)):
        for name, r in replay(frames, lag, stress, signal_fn=signals).items():
            result.setdefault(name, {})[mode] = r
    return dict(coverage=coverage, results=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "hourly", "metrics"):
        parser.add_argument(key, type=Path)
    parser.add_argument("split", choices=PANELS)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2, allow_nan=False))
