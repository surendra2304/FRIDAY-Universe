"""Offline, point-in-time family comparison. No exchange account or order functions."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_filter import replication_history
from carry_stress import STEPS, REPLICATION, PERIODS, load_window
from funding_replay import load_archive

DEV = STEPS | REPLICATION
HOLD = dict(ADAUSDT="1", LINKUSDT=".01", DOTUSDT=".1", BNBUSDT=".01")
REPLICA = dict(AVAXUSDT="1", ETCUSDT=".01", ATOMUSDT=".01", NEARUSDT="1",
               DOGEUSDT="1", AAVEUSDT=".1", TRXUSDT="1", UNIUSDT="1")
FAMILIES = ("momentum", "breakout", "reversion", "flow", "funding")
MONTHS = pd.date_range("2025-01-01", "2026-11-01", freq="MS", tz="UTC")


def features(d):
    c = d.close
    tr = pd.concat([d.high-d.low, (d.high-c.shift()).abs(), (d.low-c.shift()).abs()], axis=1)
    delta = c.diff(180)
    efficiency = delta.abs() / c.diff().abs().rolling(180).sum()
    ratio = d.taker_buy_volume.rolling(18).sum() / d.volume.rolling(18).sum()
    z = (c-c.rolling(30).mean()) / c.rolling(30).std()
    rate = (d.funding_per_unit / d.get("mark_open", d.open)).rolling(42).sum()
    # Row i opens at the decision boundary. Row i-2 ended four hours ago.
    return pd.DataFrame(dict(
        atr=tr.max(axis=1).rolling(42).mean(),
        regime=np.where(efficiency >= .10, "trend", "range"),
        momentum=np.sign(delta),
        breakout=np.select([c > d.high.shift().rolling(120).max(),
                            c < d.low.shift().rolling(120).min()], [1, -1]),
        reversion=np.select([z < -1.5, z > 1.5], [1, -1]),
        flow=np.select([(ratio > .53) & (c.diff(18) > 0),
                        (ratio < .47) & (c.diff(18) < 0)], [1, -1]),
        funding=np.select([rate < -.002, rate > .002], [1, -1]),
    )).shift(2)


def episode(d, i, side, atr, step, stress):
    bars = d if isinstance(d, list) else list(d.itertuples(index=False))
    entry = bars[i].open
    stop = entry - side * 2.5 * atr
    if side not in (-1, 1) or not np.isfinite(atr) or atr <= 0 or stop <= 0:
        raise ValueError("Invalid risk inputs")
    raw = min(10 / (2.5 * atr + .002 * (entry+stop)), 500 / entry)
    lot = Decimal(str(step))
    units = float((Decimal(str(raw)) // lot) * lot)
    if not units:
        return None
    fee = .002 if stress else .001
    q = side * units
    funding = 0.
    path, lows = [], []
    for j in range(19):
        bar = bars[i+j]
        payment = -q * bar.funding_per_unit if j else 0.
        funding += payment * (2 if stress and payment < 0 else 1)
        worst = bar.open if j == 18 else (bar.low if side > 0 else bar.high)
        hit = j < 18 and side * (worst-stop) <= 0
        if hit:
            worst = min(stop, bar.open) if side > 0 else max(stop, bar.open)
        price = worst if hit or j == 18 else bar.close
        lows.append(q*(worst-entry) + funding - units*(entry+worst)*fee)
        path.append(q*(price-entry) + funding - units*(entry+price)*fee)
        if hit:
            break
    return dict(exit_bar=j, price=price, units=units, net=path[-1], funding=funding,
                costs=units*(entry+price)*fee, path=path+[path[-1]]*(18-j),
                lows=lows+[path[-1]]*(18-j))


def select(rows, month, regime):
    scores = []
    start = month - pd.Timedelta(days=365)
    groups = {f: [] for f in FAMILIES}
    for r in rows:
        if (r["symbol"] in DEV and r["regime"] == regime
                and start <= r["start"] <= r["end"] < month):
            groups[r["family"]].append(r)
    for f, group in groups.items():
        if len(group) < 60:
            continue
        net = [r["net"] for r in group]
        wins = sum(max(0, x) for x in net)
        losses = -sum(min(0, x) for x in net)
        breadth = sum(sum(r["net"] for r in group if r["symbol"] == s) > 0 for s in DEV)
        if breadth >= 4 and wins > losses and wins >= 1.2 * losses:
            scores.append((-sum(net)/len(net), f))
    return min(scores)[1] if scores else "cash"


def load_data(root, symbol, *, manifest=None):
    from carry_stress import prices
    grid = pd.date_range("2024-01-01", "2026-12-01", freq="4h", tz="UTC", inclusive="left")
    if symbol in DEV:
        loader = load_window if symbol in STEPS else replication_history
        d = pd.concat([loader(root, symbol, y) for y in PERIODS], ignore_index=True)
    else:
        name = "family_replica.json" if symbol in REPLICA else "family_holdout.json"
        manifest = manifest or Path(__file__).with_name(name)
        d = load_archive(root, symbol, manifest).reset_index(drop=True)
        entries = json.loads(manifest.read_text())[symbol]["markPriceKlines"]
        d["mark_open"] = prices(root / "markPriceKlines", entries, grid).open
    cols = ["open", "close", "low", "high", "funding_per_unit", "volume", "taker_buy_volume", "mark_open"]
    if (not grid.equals(pd.DatetimeIndex(d.timestamp))
            or not np.isfinite(d[cols].to_numpy()).all()
            or (d.low <= 0).any() or (d.low > d[["open", "close"]].min(axis=1)).any()
            or (d.high < d[["open", "close"]].max(axis=1)).any()
            or (d.taker_buy_volume < 0).any() or (d.volume < d.taker_buy_volume).any()):
        raise ValueError(f"Incomplete or invalid data for {symbol}")
    return d


def candidates(job):
    root, symbol = job
    d = load_data(root, symbol)
    bars = list(d.itertuples(index=False))
    sig = list(features(d).itertuples(index=False))
    result = []
    for i in range(198, len(d)-18, 18):
        if symbol not in DEV and bars[i].timestamp < MONTHS[0]:
            continue
        for name in FAMILIES:
            side = int(getattr(sig[i], name))
            if not side:
                continue
            for stress in ([True] if symbol in DEV else [False, True]):
                x = episode(bars, i, side, sig[i].atr, (DEV | HOLD | REPLICA)[symbol], stress)
                if x is not None:
                    result.append(dict(symbol=symbol, family=name, regime=sig[i].regime,
                                       start=bars[i].timestamp, end=bars[i+18].timestamp,
                                       side=side, stress=stress, **x))
    return result


def score(rows, panel=HOLD, *, lower_quantile=.025):
    by_time = {}
    by_symbol = dict.fromkeys(panel, 0.)
    years = {2025: 0., 2026: 0.}
    monthly = dict.fromkeys(MONTHS.strftime("%Y-%m"), 0.)
    for r in rows:
        if r["symbol"] not in panel:
            raise ValueError("Foreign symbol in evaluation panel")
        by_time.setdefault(r["start"], []).append(r)
        by_symbol[r["symbol"]] += r["net"]
        years[r["start"].year] += r["net"]
        monthly[r["start"].strftime("%Y-%m")] += r["net"]
    peak = cash = 10000.
    drawdown = day_loss = 0.
    day = None
    for start, group in sorted(by_time.items()):
        if len({r["symbol"] for r in group}) != len(group):
            raise ValueError("Double-counted exposure")
        path = cash + np.sum([r["path"] for r in group], axis=0)
        low = cash + np.sum([r["lows"] for r in group], axis=0)
        for i, (value, worst) in enumerate(zip(path, low)):
            date = (start + pd.Timedelta(hours=4*i)).date()
            if date != day:
                day_start = cash if i == 0 else path[i-1]
                day = date
            drawdown = max(drawdown, 100*(peak-worst)/peak)
            day_loss = max(day_loss, 100*(day_start-worst)/day_start)
            peak = max(peak, value)
        cash = path[-1]
    wins = sum(max(0, r["net"]) for r in rows)
    losses = -sum(min(0, r["net"]) for r in rows)
    pf = wins/losses if losses else None
    rng = np.random.default_rng(115)
    idx = (rng.integers(len(monthly), size=(10000, 8, 1)) + np.arange(3)) % len(monthly)
    samples = np.array(list(monthly.values()))[idx.reshape(10000, -1)[:, :len(monthly)]]
    lower = float(np.quantile(samples.mean(axis=1), lower_quantile))
    gates = dict(years=min(years.values()) > 0, breadth=sum(v > 0 for v in by_symbol.values()) >= 3 * len(panel) / 4,
                 count=len(rows) >= 100, factor=pf is not None and pf >= 1.2,
                 drawdown=drawdown < 5, daily=day_loss < 3, lower_bound=lower > 0)
    if abs(cash-10000-sum(years.values())) > 1e-6:
        raise ValueError("Portfolio reconciliation failed")
    return dict(trades=len(rows), net=float(cash-10000), years=years, markets=by_symbol,
                costs=sum(r["costs"] for r in rows), funding=sum(r["funding"] for r in rows),
                profit_factor=pf, drawdown_pct=float(drawdown), daily_loss_pct=float(day_loss),
                lower_monthly=lower, failed=[k for k, v in gates.items() if not v], monthly=monthly)


def run(root, replica=False):
    panel = REPLICA if replica else HOLD
    with ProcessPoolExecutor(max_workers=4) as pool:
        dev = [r for group in pool.map(candidates, [(root, s) for s in DEV]) for r in group]
        picks = {m.strftime("%Y-%m"): {reg: select(dev, m, reg) for reg in ("trend", "range")}
                 for m in MONTHS}
        if replica:
            original = json.loads(Path(__file__).with_name("family_results.json").read_text())
            if original["picks"] != picks:
                raise ValueError("Replication decisions changed")
        held = [r for group in pool.map(candidates, [(root, s) for s in panel]) for r in group]
    reports = {}
    for label, stressed in (("base", False), ("stress", True)):
        rows = [r for r in held if r["stress"] == stressed]
        reports[label] = {name: score([r for r in rows if r["family"] == name], panel) for name in FAMILIES}
        reports[label]["selector"] = score([
            r for r in rows if r["family"] == picks[r["start"].strftime("%Y-%m")][r["regime"]]
        ], panel)
    return dict(qualified=not reports["stress"]["selector"]["failed"], picks=picks, **reports)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--replica", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.archive, args.replica), allow_nan=False, indent=2))
