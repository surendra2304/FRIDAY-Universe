"""FU-X106. Isolated historical spot and USD-M simulation. No order interface."""
import argparse
import hashlib
import json
import math
from decimal import Decimal, ROUND_DOWN
from pathlib import Path

import numpy as np
import pandas as pd

from funding_replay import _price_chunk, load_archive

STEPS = {"BTCUSDT": "0.001", "ETHUSDT": "0.001", "SOLUSDT": "0.01"}
REPLICATION = {"LTCUSDT": "0.001", "BCHUSDT": "0.001", "XRPUSDT": "1"}
PERIODS = {2024: "compression_2024.json", 2025: "compression_2025.json",
           2026: "funding_replay.json"}
CAPITAL = 10_000.


def price_grid(ticks, expected):
    """Binance spot timestamps changed from milliseconds to microseconds in 2025."""
    if len(ticks) != len(expected) or not pd.api.types.is_integer_dtype(ticks.dtype):
        raise ValueError("Wrong timestamp count or type")
    unit = "us" if ticks.iloc[0] >= 10**15 else "ms"
    times = pd.to_datetime(ticks, unit=unit, utc=True)
    if not pd.DatetimeIndex(times).equals(pd.DatetimeIndex(expected)):
        raise ValueError("Shifted, duplicate or missing candle")


def prices(root, entries, grid):
    chunks = []
    for filename, digest in entries.items():
        path = root / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Bad checksum for {filename}")
        chunks.append(_price_chunk(path))
    bars = pd.concat(chunks, ignore_index=True).sort_values("open_time")
    price_grid(bars.open_time, grid)
    return bars.reset_index(drop=True)


def load_window(root, symbol, year):
    manifest = Path(__file__).with_name(PERIODS[year])
    end = "2026-12-01" if year == 2026 else f"{year + 1}-01-01"
    grid = pd.date_range(f"{year}-01-01", end, freq="4h", tz="UTC", inclusive="left")
    frame = load_archive(root, symbol, manifest).reset_index(drop=True)
    price_grid(frame.open_time, grid)
    marks = prices(root / "markPriceKlines",
                   json.loads(manifest.read_text())[symbol]["markPriceKlines"], grid)
    entries = json.loads(Path(__file__).with_name("carry_spot.json").read_text())[symbol]["spot"]
    spot = prices(root / "spot", {n: h for n, h in entries.items() if f"-{year}-" in n}, grid)
    return frame.assign(spot_open=spot.open, spot_close=spot.close,
                        mark_open=marks.open, mark_high=marks.high, mark_close=marks.close)


def evaluate(frame, symbol, stress=False, *, policy=None, extra_bps=0):
    if not math.isfinite(extra_bps) or extra_bps < 0:
        raise ValueError("Expected nonnegative execution stress")
    if policy is not None:
        return _monthly(frame, symbol, stress, policy, extra_bps)
    return _episode(frame, symbol, stress, CAPITAL, False, [], extra_bps)


def _episode(frame, symbol, stress, cash, exit_at_open, marks, extra_bps):
    fields = ["open", "close", "spot_open", "spot_close", "mark_open", "mark_close", "mark_high"]
    prices_array = frame[fields].to_numpy(dtype=float)
    if (frame.empty or not np.isfinite(prices_array).all() or (prices_array <= 0).any()
            or not np.isfinite(frame.funding_per_unit).all()
            or not frame.timestamp.diff().iloc[1:].eq(pd.Timedelta(hours=4)).all()
            or (frame.mark_high < frame[["mark_open", "mark_close"]].max(axis=1)).any()):
        raise ValueError("Invalid price or funding history")
    first = frame.iloc[0]
    quantity = ((Decimal(str(cash)) / 4) / Decimal(str(first.spot_open))).quantize(
        Decimal((STEPS | REPLICATION)[symbol]), rounding=ROUND_DOWN)
    if quantity <= 0:
        raise ValueError("No executable lot")
    q = float(quantity)
    slip = (.0006 if stress else .0002) + extra_bps / 10000
    spot_cost, perp_cost = .001 + slip, .0005 + slip
    opening = q * (first.spot_open * spot_cost + first.open * perp_cost)
    collateral = cash - q * first.spot_open - opening
    funding = drawdown = 0.
    peak = cash
    unwind = False
    min_buffer = math.inf
    for i, bar in enumerate(frame.itertuples()):
        if i:
            payment = q * bar.funding_per_unit
            funding += payment * (2 if stress and payment < 0 else 1)
        # Profits on the spot leg cannot rescue the segregated short.
        leave = unwind or (exit_at_open and i == len(frame) - 1)
        mark = bar.mark_open if leave else bar.mark_high
        buffer = collateral + funding + q * (first.open - mark) - q * mark * (.01 + perp_cost)
        min_buffer = min(buffer, min_buffer)
        if buffer <= 0:
            return dict(exit="MARGIN_BREACH", net=None, coins=q,
                        minimum_buffer=min_buffer, bar=bar.timestamp.isoformat())
        spot, perp = (bar.spot_open, bar.open) if leave else (bar.spot_close, bar.close)
        costs = opening + q * (spot * spot_cost + perp * perp_cost)
        basis = q * ((spot - first.spot_open) - (perp - first.open))
        net = basis + funding - costs
        equity = cash + net
        marks.append(equity)
        peak = max(peak, equity)
        drawdown = max(drawdown, (peak - equity) / peak)
        if unwind or i == len(frame) - 1:
            return dict(exit="DE_RISK" if unwind else ("FILTER" if leave else "WINDOW_END"), coins=q,
                        bar=bar.timestamp.isoformat(), minimum_buffer=min_buffer,
                        basis=basis, funding=funding, costs=costs, net=net,
                        return_pct=100 * net / cash, drawdown_pct=drawdown * 100)
        unwind = bar.mark_close >= 2.5 * first.open


def _monthly(frame, symbol, stress, policy, extra_bps, *, capital=CAPITAL, trace=None):
    if not math.isfinite(capital) or capital <= 0:
        raise ValueError("Invalid capital")
    if policy not in ("continuous", "filtered") or len(frame) < 181:
        raise ValueError("Unknown rule or insufficient history")
    if (not frame.timestamp.diff().iloc[1:].eq(pd.Timedelta(hours=4)).all()
            or str(frame.timestamp.dt.tz) != "UTC"
            or not (frame.mark_open > 0).all()):
        raise ValueError("Unaligned decision history")
    rates = frame.funding_per_unit / frame.mark_open
    if not np.isfinite(rates).all():
        raise ValueError("Invalid settlement observation")
    pending = None
    windows = []
    for i in range(180, len(frame)):
        t = frame.timestamp.iloc[i]
        if t.day != 1 or t.hour != 0:
            continue
        # Never include the settlement at the decision open in the signal.
        paid = math.fsum(rates.iloc[i-180:i])
        if pending is None:
            if policy == "continuous" or paid * 3 > .0054 + 1e-14:
                pending = i
        elif policy == "filtered" and paid <= 1e-14:
            windows.append((pending, i))
            pending = None
    if pending is not None:
        windows.append((pending, None))
    marks = [capital]
    totals = dict(basis=0., costs=0., funding=0.)
    last_exit = "CASH"
    last_bar = None
    entries = 0
    minimum = None
    for start, end in windows:
        piece = frame.iloc[start:None if end is None else end + 1]
        result = _episode(piece, symbol, stress, marks[-1], end is not None, marks, extra_bps)
        entries += 1
        if result["net"] is None:
            return dict(result, entries=entries)
        minimum = result["minimum_buffer"] if minimum is None else min(minimum, result["minimum_buffer"])
        for k in totals:
            totals[k] += result[k]
        last_exit, last_bar = result["exit"], result["bar"]
        if last_exit == "DE_RISK":
            break
    if trace is not None:
        trace.extend(marks[1:])
    peak = np.maximum.accumulate(marks)
    drawdown = float(np.max((peak - marks) / peak))
    first = frame.timestamp.iloc[windows[0][0]].isoformat() if windows else None
    net = marks[-1] - capital
    return dict(**totals, exit=last_exit, bar=last_bar, first_entry=first, entries=entries,
                minimum_buffer=minimum, net=net, return_pct=net / capital * 100,
                drawdown_pct=drawdown * 100)


def passes(rows):
    return bool(rows) and all(r["net"] is not None and r["net"] > 0
                              and r["drawdown_pct"] <= 5 for r in rows)


def study(root):
    rows = []
    for symbol in STEPS:
        for year in PERIODS:
            data = load_window(root, symbol, year)
            for stress in (False, True):
                rows.append(dict(symbol=symbol, year=year, stress=stress,
                                 **evaluate(data, symbol, stress)))
    return {"stressed_gate": passes([r for r in rows if r["stress"]]), "results": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(study(parser.parse_args().archive), indent=2, allow_nan=False))
