"""FU-X126. Matched paper funding portfolios. No order or account methods."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import prices, price_grid
from funding_replay import _price_chunk
import hashlib
from carry_years import history
from family_screen import HOLD, REPLICA, load_data
from lot_replay import eligible, rules, number

HERE = Path(__file__).parent
SPOT = json.loads((HERE/"carry_spot_filters.json").read_text())["symbols"]
FUT = (json.loads((HERE/"demo_filters.json").read_text())["symbols"] |
       json.loads((HERE/"neutral_filters.json").read_text())["symbols"])


def pair_size(s, capital, spot, perp):
    a, b = number(spot), number(perp)
    f = rules(FUT[s])
    book = SPOT[s]
    spec = {x["filterType"]: x for x in book["filters"]}
    lot = spec["LOT_SIZE"]
    step = max(number(lot["stepSize"]), f["step"])
    if book["status"] != "TRADING" or step % number(lot["stepSize"]) or step % f["step"]:
        raise ValueError("invalid spot filters or incompatible increments")
    units = number(capital)/4/max(a,b) // step * step
    if not eligible(f, units, b) or not number(lot["minQty"]) <= units <= number(lot["maxQty"]):
        return 0.
    if not number(spec["NOTIONAL"]["minNotional"]) <= units*a <= number(spec["NOTIONAL"]["maxNotional"]):
        return 0.
    return float(units)


def scores(rates, i):
    """Only past settlements. Eight-hour rates are zero-padded to the 4h grid."""
    if i < 540:
        raise ValueError("90 days of receipts required")
    past = rates[i-540:i]
    if not np.isfinite(past).all():
        raise ValueError("nonfinite funding")
    monthly = past.reshape(3, 180).sum(axis=1)
    stressed = past + np.minimum(past, 0.)
    return dict(recent=float(3*monthly[-1]), floor=float(3*monthly.min()),
                total=float(monthly.sum()), downside=float(stressed.sum()),
                persistence=float(3*np.median(monthly)))


def clean_spot(d, symbol):
    duplicates = d[d.open_time.duplicated(keep=False)]
    if duplicates.empty:
        return d
    if (symbol != "AVAXUSDT" or len(duplicates) != 2 or
            duplicates.open_time.iloc[0] != 1778025600000000 or len(duplicates.drop_duplicates()) != 1):
        raise ValueError("unexpected duplicated spot bar")
    return d.drop_duplicates()


def spot_year(root, files, grid, symbol):
    chunks = []
    for name, digest in files.items():
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"bad checksum on {name}")
        chunks.append(_price_chunk(path))
    data = clean_spot(pd.concat(chunks, ignore_index=True).sort_values("open_time"), symbol)
    price_grid(data.open_time, grid)
    return data


def panel(root, symbol):
    if symbol in ("BTCUSDT", "XRPUSDT"):
        d = history(root, symbol)
        return d[(d.timestamp.dt.year >= 2024) & (d.timestamp < "2026-12-01")].reset_index(drop=True)
    d = load_data(root, symbol)
    grid = pd.DatetimeIndex(d.timestamp)
    files = json.loads((HERE/"carry_panel_spot.json").read_text())[symbol]["spot"]
    # The spot archive switched from milliseconds to microseconds in 2025.
    spot = pd.concat([spot_year(root/"spot", {k: v for k, v in files.items() if f"-{year}-" in k},
                             grid[grid.year == year], symbol) for year in (2024, 2025, 2026)], ignore_index=True)
    manifest = "family_holdout.json" if symbol in HOLD else "family_replica.json"
    marks = prices(root/"markPriceKlines", json.loads((HERE/manifest).read_text())[symbol]["markPriceKlines"], grid)
    return d.assign(spot_open=spot.open, spot_close=spot.close, mark_high=marks.high,
                    mark_close=marks.close)


def simulate(frames, policy, stress, delayed=False):
    times = pd.DatetimeIndex(next(iter(frames.values())).timestamp)
    if (not times.equals(pd.date_range("2024-01-01", "2026-12-01", freq="4h", inclusive="left", tz="UTC"))
            or any(not times.equals(pd.DatetimeIndex(f.timestamp)) for f in frames.values())):
        raise ValueError("missing or unaligned prices")
    rates = {s: (f.funding_per_unit/f.mark_open).to_numpy() for s, f in frames.items()}
    monthly = set(np.flatnonzero((times.day == 1) & (times.hour == 0)))
    cash = peak = 5000.
    drawdown = 0.
    ledger = []
    i = 540
    slip = .0009 if stress else .0002
    sc, fc = .001+slip, .0005+slip
    while i < len(times)-1:
        if i not in monthly:
            i += 1
            continue
        strength = {s: scores(x, i)[policy] for s, x in rates.items()}
        symbol = max(sorted(strength), key=strength.get)
        if strength[symbol] <= .0066:
            i += 1
            continue
        start = i+int(delayed)
        data = frames[symbol]
        entry = data.iloc[start]
        qty = pair_size(symbol, cash, entry.spot_open, entry.open)
        if not qty:
            i += 1
            continue
        opening = qty*(entry.spot_open*sc+entry.open*fc)
        collateral = cash-qty*entry.spot_open-opening
        minimum, funding = cash, 0.
        de_risk = False
        stop_at = len(times)
        for j, bar in enumerate(data.iloc[start:].itertuples(), start):
            if j > start:
                payment = qty * bar.funding_per_unit
                funding += payment + int(stress)*min(0., payment)
            if j in monthly and j > start and rates[symbol][j-180:j].sum() <= 0:
                stop_at = j+int(delayed)
            leave = de_risk or j == stop_at
            mark = bar.mark_open if leave else bar.mark_high
            minimum = min(minimum, collateral+funding+qty*(entry.open-mark)-qty*mark*(.01+fc))
            if not np.isfinite(minimum) or minimum <= 0:
                raise ValueError("margin breach")
            a, b = (bar.spot_open, bar.open) if leave else (bar.spot_close, bar.close)
            costs = opening + qty*(a*sc+b*fc)
            basis = qty*((a-entry.spot_open)-(b-entry.open))
            equity = cash + funding + basis - costs
            peak = max(peak, equity)
            drawdown = max(drawdown, 100*(1-equity/peak))
            if leave or j == len(times)-1:
                ledger.append(dict(symbol=symbol, units=qty, start=str(times[start]), end=str(times[j]),
                                   reason="collateral" if de_risk else "filter" if leave else "end",
                                   costs=costs, funding=funding, basis=basis, net=equity-cash,
                                   minimum_buffer=minimum))
                cash = equity
                i = j + (181 if de_risk else 1)
                break
            de_risk = bar.mark_close >= 2.5*entry.open
    return dict(net=cash-5000, drawdown_pct=drawdown, trades=len(ledger), ledger=ledger)


def run(root, transfer=False):
    pool = sorted(REPLICA if transfer else HOLD)
    frames = {s: panel(root, s) for s in pool+["BTCUSDT","XRPUSDT"]}
    results = {}
    for name, names in [("expanded", pool+["BTCUSDT","XRPUSDT"]), ("alternatives", pool),
                        ("BTC", ["BTCUSDT"]), ("XRP", ["XRPUSDT"])]:
        for policy in ("recent", "downside", "floor", "total", "persistence"):
            results[f"{name}-{policy}"] = {
                label: simulate({s: frames[s] for s in names}, policy, stress, delayed)
                for label, stress, delayed in [("base",False,False),("stress",True,False),("late",True,True)]}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.transfer), indent=2, allow_nan=False))
