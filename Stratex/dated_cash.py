"""Fully funded spot and short USD-M quarterlies. Offline research only."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import price_grid
from funding_replay import _price_chunk
from lot_replay import eligible, rules

HERE = Path(__file__).parent
SPLITS = {"formation": ("BTCUSDT", 2022, 2024), "later": ("BTCUSDT", 2025, 2026), "transfer": ("ETHUSDT", 2022, 2026)}


def decisions(spot, future):
    if (
        spot.shape != future.shape
        or len(spot) < 193
        or not np.isfinite(spot + future).all()
        or min(spot.min(), future.min()) <= 0
    ):
        raise ValueError("invalid prices")
    ratio = future / spot
    slots = range(12, len(spot) - 180, 6)
    return dict(
        benchmark=12,
        premium=next((i for i in slots if ratio[i - 1] >= 1.013), None),
        persistent=next((i for i in slots if min(ratio[i - 6 : i]) >= 1.013), None),
        spike=next((i for i in slots if ratio[i - 1] >= 1.02), None),
    )


def load(root, s, stamp, files):
    expiry = stamp + pd.offsets.QuarterEnd()
    expiry -= pd.Timedelta(days=(expiry.day_of_week - 4) % 7)
    last = expiry - pd.Timedelta(days=5)
    contract = s + "_" + expiry.strftime("%y%m%d")
    grid = pd.date_range(stamp, last, freq="4h")

    def read(kind):
        chunks = []
        for name, digest in files[s if kind == "spot" else contract][kind].items():
            if not stamp.strftime("%Y-%m") <= name.split("-4h-")[1][:7] <= last.strftime("%Y-%m"):
                continue
            path = root / kind / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError("digest mismatch")
            x = _price_chunk(path)
            if x.open_time.iloc[0] >= 10**15:
                if (x.open_time % 1000 != 0).any():
                    raise ValueError("invalid microseconds")
                x["open_time"] = x.open_time // 1000
            chunks.append(x)
        d = pd.concat(chunks).sort_values("open_time")
        d = d[d.open_time <= last.value // 10**6].reset_index(drop=True)
        price_grid(d.open_time, grid)
        if (
            not np.isfinite(d[["open", "high", "low", "close", "volume"]]).all().all()
            or (d.low <= 0).any()
            or (d.low > d[["open", "close"]].min(axis=1)).any()
            or (d.high < d[["open", "close"]].max(axis=1)).any()
        ):
            raise ValueError("invalid candle")
        return d

    return contract, grid, read("spot"), read("klines"), read("markPriceKlines")


def size(filters, spot, future):
    a, b = map(lambda p: Decimal(str(p)), (spot, future))
    lot = rules({"status": "TRADING", "filters": list(filters["futures"].values())})
    ss = filters["spot"]
    sets = [ss[k] for k in ("LOT_SIZE", "MARKET_LOT_SIZE")]
    steps = [Decimal(x["stepSize"]) for x in sets] + [lot["step"]]
    step = max(steps)
    if any(x < 0 or (x and step % x) for x in steps):
        raise ValueError("incompatible lot")
    units = Decimal(500) / max(a, b) // step * step
    for x in sets:
        if not Decimal(x["minQty"]) <= units <= Decimal(x["maxQty"]):
            raise ValueError("spot lot not permitted")
    limits = ss["NOTIONAL"]
    if not (Decimal(limits["minNotional"]) <= units * a <= Decimal(limits["maxNotional"]) and eligible(lot, units, b)):
        raise ValueError("invalid notional")
    return float(units)


def episode(spot, future, mark, start, qty, cash, stress, thin=False, *, refine=None):
    if (
        start < 0
        or start >= len(spot) - 1
        or qty <= 0
        or any((d.volume.iloc[[start, -1]] <= 0).any() for d in (spot, future))
    ):
        raise ValueError("unfilled hedge")
    sf, ff = (0.0025, 0.002) if stress else (0.0015, 0.001)
    ff += 0.0025 if thin else 0.0
    a, b = spot.open.iloc[start], future.open.iloc[start]
    if a * qty * (1 + sf) > cash - 2500:
        raise ValueError("insufficient cash")

    def mark_to_exit(x, y):
        return qty * ((x - a) + (b - y) - sf * (x + a) - ff * (y + b))

    c, d = spot.open.iloc[-1], future.open.iloc[-1]
    gross = qty * ((c - a) + (b - d))
    cost = qty * (sf * (a + c) + ff * (b + d))
    net = gross - cost

    def path(frame, col):
        return frame[col].to_numpy()[start:-1]

    # Deliberately combine opposite extremes. No final-bar range is observed.
    adverse = np.maximum(path(future, "high"), path(mark, "high"))
    best = np.minimum(path(future, "low"), path(mark, "low"))
    worst = np.r_[mark_to_exit(path(spot, "low"), adverse), net]
    upper = np.r_[mark_to_exit(path(spot, "high"), best), net]
    if refine is not None:
        refine(start, worst, upper, mark_to_exit)
    peak = np.maximum.accumulate(np.maximum(upper, 0))
    margin = 2500 + qty * (b - np.r_[adverse, d] - ff * (b + np.r_[adverse, d]) - 0.01 * np.r_[adverse, d])
    day = np.arange(start, len(spot)) // 6
    # Bound daily losses by the entire high-to-low range on that UTC day,
    # including the prior close for overnight gaps.
    prior = 0.0
    bound = 0.0
    for key in np.unique(day):
        ix = day == key
        top = max(prior, upper[ix].max())
        bottom = min(prior, worst[ix].min())
        bound = max(bound, 100 * (top - bottom) / (cash + top))
        j = np.flatnonzero(ix)[-1] + start
        prior = mark_to_exit(spot.close.iloc[j], future.close.iloc[j]) if j < len(spot) - 1 else net
    return dict(
        gross=float(gross),
        cost=float(cost),
        net=float(net),
        peak=float(peak.max()),
        trough=float(worst.min()),
        min_buffer=float(margin.min()),
        daily_bound=float(bound),
        drawdown=float(np.max(100 * (peak - worst) / (cash + peak))),
    )


def study(root, split, *, refinement=None):
    s, first, last = SPLITS[split]
    filters = json.loads((HERE / "dated_limits.json").read_text())[s]
    files = json.loads((HERE / "dated_files.json").read_text())
    samples = []
    for stamp in pd.date_range(f"{first}-01-01", f"{last}-10-01", freq="QS", tz="UTC"):
        sym, grid, a, b, m = load(root, s, stamp, files)
        signals = decisions(a.close.to_numpy(), b.close.to_numpy())
        check = refinement(root, sym, grid, (a, b, m), signals, filters) if refinement else None
        samples.append((sym, grid, a, b, m, check, signals))
    results = {}
    for rule in samples[0][-1]:
        results[rule] = {}
        for mode, lag in (("base", 1), ("stress", 1), ("late", 2), ("thin", 1)):
            cash = high = 5000.0
            dd = daily = 0.0
            rows = []
            halted = False
            for sym, grid, a, b, m, check, signals in samples:
                if signals[rule] is None:
                    continue
                start = signals[rule] + lag
                qty = size(filters, a.open.iloc[start], b.open.iloc[start])
                t = episode(a, b, m, start, qty, cash, mode != "base", mode == "thin", refine=check)
                dd = max(dd, t["drawdown"], 100 * (1 - (cash + t["trough"]) / high))
                high = max(high, cash + t["peak"])
                daily = max(daily, t["daily_bound"])
                cash += t["net"]
                rows.append(
                    dict(
                        contract=sym,
                        signal=str(grid[start - lag]),
                        entry=str(grid[start]),
                        exit=str(grid[-1]),
                        qty=qty,
                        spot=[a.open.iloc[start], a.open.iloc[-1]],
                        dated=[b.open.iloc[start], b.open.iloc[-1]],
                        **t,
                    )
                )
                if dd >= 5 or daily >= 3 or t["min_buffer"] <= 0:
                    halted = True
                    break
            loss = -sum(x["net"] for x in rows if x["net"] < 0)
            wins = sum(x["net"] for x in rows if x["net"] > 0)
            results[rule][mode] = dict(
                trades=len(rows),
                net=round(cash - 5000, 5),
                pf=round(wins / loss, 5) if loss else None,
                drawdown=round(dd, 5),
                daily_bound=round(daily, 5),
                halted=halted,
                rows=rows,
            )
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=SPLITS)
    args = parser.parse_args()
    print(json.dumps(study(args.root, args.split), indent=2, allow_nan=False))
