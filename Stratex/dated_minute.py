"""Refine risk envelopes only. Signals, costs and execution prices stay frozen."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import prices
from dated_cash import HERE, SPLITS, size, study


def envelope(minute, original, value):
    for k, (d, bar) in enumerate(zip(minute, original, strict=True)):
        if len(d) != 240 or len(bar) != 1:
            raise ValueError("partial four-hour window")
        raw = d[["open", "high", "low", "close"]].to_numpy()
        o, h, l, c = raw.T
        # The traded four-hour open is the first print. Empty minutes
        # may repeat the last price. Keep their extremes in the risk bound.
        first = o[0]
        if k != 2 and "volume" in d:
            volume = d.volume.to_numpy()
            if not np.isfinite(volume).all() or (volume < 0).any() or not volume.any():
                raise ValueError("unavailable trade history")
            first = o[np.flatnonzero(volume > 0)[0]]
        if (
            not np.isfinite(raw).all()
            or (l <= 0).any()
            or (l > np.minimum(o, c)).any()
            or (h < np.maximum(o, c)).any()
            or not np.array_equal([first, h.max(), l.min(), c[-1]], bar[["open", "high", "low", "close"]].to_numpy()[0])
        ):
            raise ValueError("different minute and four-hour candles")
    a, b, m = minute
    low = value(a.low.to_numpy(), np.maximum(b.high.to_numpy(), m.high.to_numpy()))
    high = value(a.high.to_numpy(), np.minimum(b.low.to_numpy(), m.low.to_numpy()))
    return float(np.min(low)), float(np.max(high))


def refine(root, sym, grid, frames, signals, filters):
    a, b, m = frames
    # Include every day whose original range could cost at least 100 USDT
    # under any of the four policies and either entry lag, even after a halt.
    units = np.zeros(len(grid))
    for point in signals.values():
        if point is None:
            continue
        for lag in (1, 2):
            i = point + lag
            units[i:] = np.maximum(units[i:], size(filters, a.open.iloc[i], b.open.iloc[i]))
    top = a.high - np.minimum(b.low, m.low)
    bot = a.low - np.maximum(b.high, m.high)
    files = json.loads((HERE / "dated_minute_files.json").read_bytes())
    slices = {}
    for i in range(0, len(grid) - 1, 6):
        day = slice(i, i + 6)
        if (top.iloc[day].max() - bot.iloc[day].min()) * units[day].max() < 100:
            continue
        start = grid[i]
        times = pd.date_range(start, periods=1440, freq="min")
        tables = []
        for venue in ("spot", "klines", "markPriceKlines"):
            market = sym.split("_")[0] if venue == "spot" else sym
            name = f"{market}-1m-{start.date()}.zip"
            digest = files[market][venue][name]
            tables.append(prices(root / venue, {name: digest}, times))
        for j in range(6):
            finer = [d.iloc[240 * j : 240 * (j + 1)] for d in tables]
            old = [d.iloc[i + j : i + j + 1] for d in frames]
            envelope(finer, old, lambda x, y: x - y)
            slices[i + j] = (finer, old)

    def check(start, worst, upper, value):
        for index, (finer, old) in slices.items():
            if index < start:
                continue
            k = index - start
            lo, hi = envelope(finer, old, value)
            if lo < worst[k] - 1.0e-9 or hi > upper[k] + 1.0e-9:
                raise ValueError("refinement expanded range")
            worst[k], upper[k] = lo, hi

    return check


def reconcile(result):
    for cases in result.values():
        for name, case in cases.items():
            spot = Decimal(".0015" if name == "base" else ".0025")
            future = Decimal({"base": ".001", "thin": ".0045"}.get(name, ".002"))
            total = Decimal(0)
            previous = None
            for row in case["rows"]:
                qty, a, c, b, d = map(lambda v: Decimal(str(v)), [row["qty"], *row["spot"], *row["dated"]])
                entry = pd.Timestamp(row["entry"])
                lag = entry - pd.Timestamp(row["signal"])
                expiry = pd.Timestamp("20" + row["contract"][-6:], tz="UTC")
                exit_at = pd.Timestamp(row["exit"])
                if (
                    lag != pd.Timedelta(hours=8 if name == "late" else 4)
                    or entry >= exit_at
                    or exit_at != expiry - pd.Timedelta(days=5)
                    or (previous is not None and previous >= entry)
                    or qty <= 0
                    or qty * max(a, b) > 500
                ):
                    raise ValueError("invalid execution timing or size")
                previous = exit_at
                net = qty * (c * (1 - spot) - a * (1 + spot) + b * (1 - future) - d * (1 + future))
                if abs(net - Decimal(str(row["net"]))) > Decimal("1e-8"):
                    raise ValueError("trade discrepancy")
                total += net
            if abs(total - Decimal(str(case["net"]))) > Decimal(".0000051"):
                raise ValueError("cash discrepancy")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=SPLITS)
    args = parser.parse_args()
    result = study(args.root, args.split, refinement=refine)
    reconcile(result)
    print(json.dumps(result, indent=2, allow_nan=False))
