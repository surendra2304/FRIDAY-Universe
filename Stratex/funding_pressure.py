"""Fixed historical funding-pressure study. Offline only. No exchange client."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import prices
from family_screen import DEV, load_data
from lot_replay import eligible, rules

HERE = Path(__file__).parent
NAMES = [f"{side}_{gate}" for side in ("fade", "follow") for gate in ("all", "turn", "trend")]
HOUR = 3600000


def signals(frames, i):
    """Entry at i. Only fully settled bars through i-2 are known."""
    if i < 44:
        return {}
    rates = [sum(d.rate.iloc[i - 7 : i - 1]) for d in frames]
    j = int(np.argmax(np.abs(rates)))
    if abs(rates[j]) <= 0.0006:
        return {}
    d = frames[j]
    sign = int(np.sign(rates[j]))
    change = sign * (d.close.iat[i - 2] - d.open.iat[i - 7])
    bars = d.iloc[i - 43 : i - 1]
    prior = d.close.to_numpy()[i - 44 : i - 2]
    tr = np.maximum(bars.high.to_numpy(), prior) - np.minimum(bars.low.to_numpy(), prior)
    atr = float(tr.mean())
    if atr <= 0:
        return {}
    return {
        f"{name}_{gate}": (j, side, atr)
        for name, side in (("fade", -sign), ("follow", sign))
        for gate, ok in (("all", True), ("turn", change < 0), ("trend", change > 0))
        if ok
    }


class Risk:
    def __init__(self):
        self.peak = self.previous = self.start = 5000.0
        self.day = self.halt = None
        self.worst_day = self.dd = 0.0

    def update(self, day, close, high, low):
        if self.day != day:
            self.day, self.start = day, self.previous
        self.peak = max(self.peak, high)
        self.dd = max(self.dd, 100 * (1 - low / self.peak))
        self.worst_day = max(self.worst_day, 100 * (1 - low / self.start))
        self.previous = close
        if low <= self.start * 0.97:
            self.halt = "daily"
        elif low <= self.peak * 0.95:
            self.halt = "drawdown"
        return self.halt


def attach(d, payments):
    # Separate boundary from later within-bar receipts. Never net debits
    # against credits before the asymmetric stress is applied.
    for label, a in payments.items():
        d[label + "_positive"] = np.maximum(a, 0).sum(axis=1)
        d[label + "_negative"] = np.minimum(a, 0).sum(axis=1)
    cols = ["open", "close", "high", "low", "rate"] + [k for k in d if k.endswith(("_positive", "_negative"))]
    if (
        not np.isfinite(d[cols].to_numpy()).all()
        or (d.low <= 0).any()
        or (d.low > d[["open", "close"]].min(axis=1)).any()
        or (d.high < d[["open", "close"]].max(axis=1)).any()
    ):
        raise ValueError("bad prices or funding")
    return d


def verify_june_history(symbol, frame, history):
    """Require the same missing four-hour payment in both public sources."""
    start = 1782259200000
    window = frame[frame.calc_time.between(start, start + 12 * HOUR + 999)]
    expected = [start + n * HOUR + 5 for n in (0, 8, 12)]
    if (
        symbol not in {"ALICEUSDT", "ANKRUSDT", "AXSUSDT"}
        or [t["fundingTime"] for t in history] != expected
        or list(window.calc_time) != expected
        or not window.funding_interval_hours.eq(4).all()
        or any(t["symbol"] != symbol for t in history)
        or [Decimal(str(t["fundingRate"])) for t in history] != [Decimal(str(v)) for v in window.last_funding_rate]
    ):
        raise ValueError("unconfirmed settlement gap")


def market(root, symbol, manifest, *, june_history=None):
    if symbol in DEV:
        d = load_data(root, symbol)
        d["rate"] = d.funding_per_unit / d.mark_open
        a = d.funding_per_unit.to_numpy()[:, None]
        return attach(d, dict(boundary=a, later=np.zeros_like(a)))
    grid = pd.date_range("2025-01-01", "2026-12-01", freq="4h", tz="UTC", inclusive="left")
    d = prices(root / "klines", manifest["klines"], grid)
    d["timestamp"] = grid
    mark = prices(root / "markPriceKlines", manifest["markPriceKlines"], grid).open
    marks = pd.Series(mark.to_numpy(), index=grid)
    for file, digest in manifest["hourly"].items():
        month = pd.Timestamp(file.split("-1h-")[1][:-4] + "-01", tz="UTC")
        hours = pd.date_range(month, month + pd.offsets.MonthBegin(), freq="h", inclusive="left")
        fine = prices(root / "markPriceKlines", {file: digest}, hours)
        extra = pd.Series(fine.open.to_numpy(), index=hours)
        marks = pd.concat([marks, extra[hours.hour % 4 != 0]])
    chunks = []
    for name, digest in sorted(manifest["fundingRate"].items()):
        path = root / "fundingRate" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("bad funding checksum")
        chunks.append(pd.read_csv(path))
    f = pd.concat(chunks, ignore_index=True)
    h = f.calc_time // HOUR
    dates = pd.to_datetime(h * HOUR, unit="ms", utc=True)
    gap = h.diff()
    # ENJ and MASK have no June 24, 04 UTC receipt in both archive and
    # public payment history. Require that specific 00 to 08 gap.
    exception = (symbol in ("ENJUSDT", "MASKUSDT")) & (dates == pd.Timestamp("2026-06-24T08:00Z")) & (gap == 8)
    if june_history is not None:
        verify_june_history(symbol, f, june_history)
        exception |= (dates == pd.Timestamp("2026-06-24T08:00Z")) & (gap == 8)
    change = f.funding_interval_hours.diff().gt(0) & gap.lt(f.funding_interval_hours)
    if (
        not f.funding_interval_hours.isin([1, 4, 8]).all()
        or (f.calc_time % HOUR >= 1000).any()
        or dates.iloc[0] != grid[0]
        or dates.iloc[-1] + pd.Timedelta(hours=int(f.funding_interval_hours.iloc[-1]))
        != pd.Timestamp("2026-12-01T00:00Z")
        or not h.is_monotonic_increasing
        or h.duplicated().any()
        or ((gap != f.funding_interval_hours) & gap.notna() & ~exception & ~change).any()
    ):
        raise ValueError("funding coverage failed")
    rate = f.last_funding_rate.to_numpy()
    m = marks.reindex(dates).to_numpy()
    if not np.isfinite(m).all() or (m <= 0).any():
        raise ValueError("missing settlement mark")
    hours = pd.date_range(grid[0], periods=len(grid) * 4, freq="h")

    def pack(v):
        return pd.Series(v, index=dates).reindex(hours, fill_value=0.0).to_numpy().reshape(-1, 4)

    d["rate"] = pack(rate).sum(axis=1)
    cash = pack(rate * m)
    return attach(d, dict(boundary=cash[:, :1], later=cash[:, 1:]))


def trade(bars, qty, stop_distance, stress, risk):
    entry = bars[0].open
    fee = 0.002 if stress else 0.001
    stop = entry - np.sign(qty) * stop_distance
    balance = risk.previous
    funding = 0.0
    for i, b in enumerate(bars):
        final = i == len(bars) - 1
        adverse, favorable = (b.low, b.high) if qty > 0 else (b.high, b.low)
        hit = not final and qty * (adverse - stop) <= 0
        if final:
            px = adverse = favorable = b.open
        elif hit:
            px = adverse = min(stop, b.open) if qty > 0 else max(stop, b.open)
        else:
            px = b.close

        def components(p, n):
            flows = (-qty * p, -qty * n)
            return min(flows) * (2 if stress else 1), max(flows)

        if i:
            funding += sum(components(b.boundary_positive, b.boundary_negative))
        loss, gain = (0.0, 0.0) if final else components(b.later_positive, b.later_negative)

        # An intrabar protective exit might precede a credit. Debit all
        # potential liabilities regardless of within-candle sequencing.
        def mark(price):
            return (price - entry) * qty - abs(qty) * fee * (entry + price) + funding

        lo = mark(adverse) + loss
        hi = mark(favorable) + gain
        funding += loss + (0 if hit else gain)
        net = mark(px)
        if risk.update(b.timestamp.date(), balance + net, balance + hi, balance + lo) or hit or final:
            return dict(
                net=float(net),
                funding=float(funding),
                stop=bool(hit),
                bars=i,
                cost=float(abs(qty) * fee * (entry + px)),
                price=float((px - entry) * qty),
            )
    raise ValueError("empty trade")


def simulate(panel, symbols, specs, opportunities, name, year, lag, stress):
    trades = []
    free = 0
    risk = Risk()
    for i, choices in opportunities:
        t = i + lag
        if t < free or name not in choices or t + 12 >= len(panel[0]):
            continue
        j, side, atr = choices[name]
        frame = panel[j]
        if frame[t].timestamp.year != year or frame[t + 12].timestamp.year != year:
            continue
        entry, dist = frame[t].open, 2.5 * atr
        if dist >= entry:
            continue
        spec = specs[j]
        target = min(250 / entry, 10 / (dist + 0.002 * (2 * entry + dist)))
        units = Decimal(str(target)) // spec["step"] * spec["step"]
        if not eligible(spec, units, entry):
            continue
        qty = side * float(units)
        row = trade(frame[t : t + 13], qty, dist, stress, risk)
        trades.append(dict(symbol=symbols[j], start=str(frame[t].timestamp), qty=qty, **row))
        free = t + row["bars"] + 1
        if risk.halt:
            break
    nets = [r["net"] for r in trades]
    loss = -sum(v for v in nets if v < 0)
    net = sum(nets)
    if abs(net + 5000 - risk.previous) > 1e-7:
        raise ValueError("cash mismatch")
    return dict(
        count=len(nets),
        net=net,
        pf=sum(v for v in nets if v > 0) / loss if loss else None,
        dd=risk.dd,
        daily=risk.worst_day,
        halt=risk.halt,
        **{k: sum(r[k] for r in trades) for k in ("cost", "funding", "price", "stop")},
    ), trades


def qualifies(by_lag):
    return len(by_lag) == 2 and all(
        sum(r["count"] for r in years.values()) >= 100
        and all(
            not r["halt"] and r["net"] > 0 and (r["pf"] or 0) >= 1.2 and r["dd"] < 5 and r["daily"] < 3
            for r in years.values()
        )
        for years in by_lag.values()
    )


def replays(root, prefix, transfer, opportunities, arms):
    pin = json.loads((HERE / f"{prefix}_panel.json").read_text())
    if set(pin) != {s + "USDT" for s in transfer.split()}:
        raise ValueError("unexpected transfer symbols")
    filters = {}
    for file in ("neutral_filters.json", f"{prefix}_filters.json"):
        filters.update(json.loads((HERE / file).read_text())["symbols"])
    results = {}
    ledger = []
    for names, groups in ((DEV, {"development": (2024, 2025), "later": (2026,)}), (pin, {"new": (2025, 2026)})):
        symbols = sorted(names)
        frames = [market(root, s, pin.get(s)) for s in symbols]
        specs = [rules(filters[s]) for s in symbols]
        if any(not f.timestamp.equals(frames[0].timestamp) for f in frames):
            raise ValueError("unaligned market history")
        opp = opportunities(frames)
        panel = [list(d.itertuples(index=False)) for d in frames]
        for key, years in groups.items():
            results[key] = {}
            for name in arms:
                item = results[key][name] = {}
                for stress, scenario in ((True, "stress"), (False, "base")):
                    item[scenario] = {}
                    for delay in (0, 1):
                        out = item[scenario][str(delay)] = {}
                        for year in years:
                            r, rows = simulate(panel, symbols, specs, opp, name, year, delay, stress)
                            out[str(year)] = r
                            ledger.extend(
                                dict(panel=key, rule=name, delay=delay, scenario=scenario, **x) for x in rows
                            )
    return results, ledger


def run(root):
    def noon(frames):
        return [(i, signals(frames, i)) for i, t in enumerate(frames[0].timestamp) if t.hour == 12]

    results, ledger = replays(root, "pressure", "GALA DYDX ENJ 1INCH LDO ENS", noon, NAMES)
    dev = results["development"]
    eligible_names = [k for k in sorted(dev) if qualifies(dev[k]["stress"])]
    pick = max(
        eligible_names,
        key=lambda k: min(r["net"] for yr in dev[k]["stress"].values() for r in yr.values()),
        default="cash",
    )
    return dict(
        selection=pick,
        replicates=pick != "cash" and all(qualifies(results[k][pick]["stress"]) for k in ("later", "new")),
        orders=0,
        results=results,
    ), ledger


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result, events = run(args.root)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    args.output.with_suffix(".jsonl").write_text(
        "".join(json.dumps(row, allow_nan=False) + "\n" for row in events)
    )
