"""FU-X122. Historical five-year test of the existing filtered carry rule."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from carry_extension import december
from carry_filter import replication_history
from carry_stress import STEPS, _monthly, load_window, prices
from funding_replay import load_archive

ROOT = Path(__file__).parent
SYMBOLS = ("BTCUSDT", "ETHUSDT", "LTCUSDT", "BCHUSDT", "XRPUSDT")


def passes_history(rows):
    if set(rows) != {str(y) for y in range(2022, 2027)}:
        return False
    for row in rows.values():
        keys = ("net", "minimum_buffer", "drawdown_pct", "entries")
        if not all(isinstance(row.get(k), (int, float)) and math.isfinite(row[k]) for k in keys):
            return False
        if (row["net"] <= 0 or row["minimum_buffer"] <= 0 or row["entries"] < 1
                or not 0 <= row["drawdown_pct"] <= 5):
            return False
    return True


def decision(times, rates, date):
    """Check the existing 30-day filter at a monthly boundary, without an order."""
    if (str(date.tz) != "UTC" or date.day != 1 or date != date.normalize()
            or len(times) != len(rates)):
        raise ValueError("expected first day of month at 00 UTC")
    grid = pd.date_range(end=date, periods=91, freq="8h")[:-1]
    observed = (times >= grid[0]) & (times < date)
    if not times[observed].equals(grid):
        raise ValueError("missing or duplicate settlements")
    values = np.asarray(rates, dtype=float)[observed]
    if not np.isfinite(values).all():
        raise ValueError("invalid rates")
    paid = math.fsum(values)
    return dict(paid=paid, enter=paid*3 > .0054 + 1e-14, exit=paid <= 1e-14)


def history(root, symbol):
    manifest = ROOT/"slow_history.json"
    entries = json.loads(manifest.read_text())[symbol]
    grid = pd.date_range("2022-01-01", "2024-01-01", freq="4h", inclusive="left", tz="UTC")
    frame = load_archive(root, symbol, manifest).reset_index(drop=True)
    if not pd.DatetimeIndex(frame.timestamp).equals(grid):
        raise ValueError("invalid early history")
    marks = prices(root/"markPriceKlines", entries["markPriceKlines"], grid)
    spot = prices(root/"spot", json.loads((ROOT/"carry_early_spot.json").read_text())[symbol]["spot"], grid)
    early = frame.assign(spot_open=spot.open, spot_close=spot.close, mark_open=marks.open,
                         mark_close=marks.close, mark_high=marks.high)
    loader = load_window if symbol in STEPS else replication_history
    return pd.concat([early, *(loader(root, symbol, y) for y in range(2024, 2027)),
                      december(root, symbol)], ignore_index=True)


def cooled(frame, symbol, stress, extra):
    """Reassess after 180 new bars of cash, carrying equity through every exit."""
    totals = dict(basis=0., funding=0., costs=0., entries=0)
    cash = 5000.
    marks, events = [cash], []
    remaining = frame
    minimum = None
    while len(remaining) > 180:
        r = _monthly(remaining, symbol, stress, "filtered", extra, capital=cash, trace=marks)
        if r["net"] is None:
            return r
        for key in totals:
            totals[key] += r[key]
        cash += r["net"]
        if r["minimum_buffer"] is not None:
            minimum = min(minimum, r["minimum_buffer"]) if minimum is not None else r["minimum_buffer"]
        if r["exit"] != "DE_RISK":
            break
        stamp = pd.Timestamp(r["bar"])
        if stamp < remaining.timestamp.iloc[180] or stamp > remaining.timestamp.iloc[-1]:
            raise ValueError("non-advancing exit")
        events.append(str(stamp))
        # The first possible entry in _monthly is at index 180. A payment
        # at the exit belongs to the old short, so start one bar later.
        remaining = remaining[remaining.timestamp > stamp].reset_index(drop=True)
    peak = np.maximum.accumulate(marks)
    if not math.isclose(cash-5000, totals["basis"]+totals["funding"]-totals["costs"], abs_tol=1e-6):
        raise ValueError("unreconciled cash")
    return dict(**totals, net=cash-5000, cooldowns=len(events), exits=events,
                minimum_buffer=minimum, drawdown_pct=float(100*np.max(1-marks/peak)))


def rolling(frame, symbol):
    """Overlapping windows test start sensitivity. They are not independent trials."""
    result = {}
    for start in pd.date_range(frame.timestamp.iloc[0], frame.timestamp.iloc[-1], freq="MS"):
        end = start + pd.DateOffset(years=1)
        if end > frame.timestamp.iloc[-1] + pd.Timedelta(hours=4):
            break
        part = frame[(frame.timestamp >= start) & (frame.timestamp < end)]
        if len(part) != (end-start) // pd.Timedelta(hours=4):
            raise ValueError("missing four-hour bar")
        result[start.strftime("%Y-%m")] = cooled(
            part.reset_index(drop=True), symbol, True, 3)["net"]
    return result


def study(root):
    result = {}
    for symbol in SYMBOLS:
        frame = history(root, symbol)
        selection = frame.timestamp.dt.hour % 8 == 0
        times = pd.DatetimeIndex(frame.timestamp[selection])
        rates = (frame.funding_per_unit / frame.mark_open)[selection].to_numpy()
        record = {"last_decision": decision(times, rates, pd.Timestamp("2026-12-01", tz="UTC"))}
        for label, stressed, extra in (("base", False, 0), ("stress", True, 0), ("extra_3bp", True, 3)):
            annual = {str(y): _monthly(f.reset_index(drop=True), symbol, stressed, "filtered",
                                       extra, capital=5000.)
                      for y, f in frame.groupby(frame.timestamp.dt.year)}
            whole = _monthly(frame, symbol, stressed, "filtered", extra, capital=5000.)
            record[label] = dict(annual=annual, uninterrupted=whole, annual_pass=passes_history(annual),
                                 cooled=cooled(frame, symbol, stressed, extra))
        if record["extra_3bp"]["annual_pass"]:
            record["rolling"] = rolling(frame, symbol)
        result[symbol] = record
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps(study(args.root), allow_nan=False, indent=2))
