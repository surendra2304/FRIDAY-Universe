"""Historical USD-M listing event study. No exchange client, no order interface."""

import argparse
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np

from lot_replay import eligible, rules

HERE = Path(__file__).parent
HOUR = 3600000
ARMS = ("short", "long", "short_winner", "short_loser")


def path(bars, qty, stress):
    """Liquidation equity including costs and funding at each hour, relative to entry."""
    entry = bars[0, 0]
    side = np.sign(qty)
    stop = entry * (1 - 0.12 * side)
    charge = 0.0035 if stress else 0.0015
    funding = 0.0
    marks = []
    for i, (op, hi, lo, close, unit) in enumerate(bars):
        if i:
            payment = -qty * unit
            funding += payment + min(0.0, payment) * int(stress)
        final = i == len(bars) - 1
        good, bad = (hi, lo) if qty > 0 else (lo, hi)
        stopped = not final and (bad - stop) * qty <= 0
        if final:
            close = good = bad = op
        elif stopped:
            close = bad = min(stop, op) if qty > 0 else max(stop, op)
            if (op - stop) * qty <= 0:
                good = op

        def net(px):
            return float(qty * (px - entry) + funding - abs(qty) * charge * (entry + px))

        marks.append((net(close), net(good), net(bad)))
        if final or stopped:
            return dict(
                bars=i,
                net=net(close),
                price=float(qty * (close - entry)),
                funding=float(funding),
                cost=float(abs(qty) * charge * (entry + close)),
                stopped=bool(stopped),
                marks=marks,
            )
    raise ValueError("empty path")


def aggregate(entries):
    """Combine synchronized marks. Capacity is occupied through the full exit hour."""
    active = []
    filled = []
    cash = prior = peak = opening = 5000.0
    day = halt = None
    worst = daily = 0.0
    queue = iter(entries)
    nxt = next(queue, None)
    t = nxt["hour"] if nxt else 0
    while active or (nxt and not halt):
        if not active:
            t = nxt["hour"]
        if t // 24 != day:
            opening, day = prior, t // 24
        while nxt and not halt and nxt["hour"] == t:
            if len(active) < 8:
                active.append(nxt)
                filled.append({k: v for k, v in nxt.items() if k != "marks"})
            nxt = next(queue, None)
        if nxt and not halt and nxt["hour"] < t:
            raise ValueError("unordered opportunity")
        values = [r["marks"][t - r["hour"]] for r in active]
        prior, high, low = [cash + sum(v) for v in zip(*values)]
        peak = max(peak, high)
        worst = max(worst, 100 * (peak - low) / peak)
        daily = max(daily, 100 * (opening - low) / opening)
        if halt is None:
            if low <= 0.97 * opening:
                halt = "daily"
            elif low <= 0.95 * peak:
                halt = "drawdown"
        cash += sum(r["net"] for r in active if r["hour"] + r["bars"] == t)
        active = [r for r in active if r["hour"] + r["bars"] > t]
        t += 1
    nets = [r["net"] for r in filled]
    loss = -sum(v for v in nets if v < 0)
    if abs(cash - 5000 - sum(nets)) > 1e-7 or abs(prior - cash) > 1e-7:
        raise ValueError("ledger cash mismatch")
    out = dict(
        count=len(nets),
        net=sum(nets),
        pf=sum(v for v in nets if v > 0) / loss if loss else None,
        excluding_top_two=sum(sorted(nets)[:-2]),
        daily=daily,
        drawdown=worst,
        halt=halt,
        wins=sum(v > 0 for v in nets),
        stops=sum(r["stopped"] for r in filled),
        fees=sum(r["cost"] for r in filled),
        funding=sum(r["funding"] for r in filled),
    )
    return out, filled


def read_rows(root, kind, pin):
    for name, digest in sorted(pin[kind].items()):
        if name.startswith("@"):
            record = json.loads((HERE / "listing_supplements.json").read_text())[name[1:]]
            rows = record["rows"]
            if (
                name != "@" + record["params"]["symbol"] + "-" + kind
                or hashlib.sha256(json.dumps(rows).encode()).hexdigest() != digest
            ):
                raise ValueError("supplement mismatch")
            yield from rows
            continue
        p = root / kind / name
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("checksum mismatch")
        with zipfile.ZipFile(p) as z:
            if len(z.namelist()) != 1:
                raise ValueError("unexpected archive")
            with z.open(z.namelist()[0]) as f:
                for row in csv.reader(io.TextIOWrapper(f)):
                    if row[0] not in ("open_time", "calc_time"):
                        yield row


def history(root, pin, zero):
    bars = np.empty((193, 5))
    for kind in ("klines", "markPriceKlines"):
        seen = set()
        for row in read_rows(root, kind, pin):
            h, offset = divmod(int(row[0]), HOUR)
            i = h - zero
            if not 0 <= i <= 192:
                continue
            if i in seen or offset:
                raise ValueError("ambiguous price")
            seen.add(i)
            if kind == "klines":
                bars[i, :4] = list(map(float, row[1:5]))
            else:
                bars[i, 4] = float(row[1])
        if len(seen) != 193:
            raise ValueError("incomplete " + kind)
    if (
        not np.isfinite(bars).all()
        or np.min(bars) <= 0
        or (bars[:, 1] < np.maximum(bars[:, 0], bars[:, 3])).any()
        or (bars[:, 2] > np.minimum(bars[:, 0], bars[:, 3])).any()
    ):
        raise ValueError("bad price")
    payments = np.zeros(len(bars))
    last = interval = None
    for row in read_rows(root, "fundingRate", pin):
        h, offset = divmod(int(row[0]), HOUR)
        i = h - zero
        if i < 0 or i > 192:
            continue
        step = int(row[1])
        if step not in (1, 2, 4, 8) or offset >= 1000 or not np.isfinite(float(row[2])):
            raise ValueError("invalid receipt")
        # The SIGN transition from 4h to hourly skipped 09 UTC on Apr 29.
        transition = (
            h == 1745920800000 // HOUR
            and "SIGNUSDT-fundingRate-2025-04.zip" in pin["fundingRate"]
            and last == i - 2
            and step == 1
        )
        # Market history confirms RE had no June 24 04 UTC payment.
        transition |= (
            h == 1782288000000 // HOUR
            and "REUSDT-fundingRate-2026-06.zip" in pin["fundingRate"]
            and last == i - 8
            and step == 4
        )
        if last is not None and (
            i <= last or i - last != step and not (step > interval and i - last < step) and not transition
        ):
            raise ValueError("funding gap")
        if last is None and i > step:
            raise ValueError("late funding")
        payments[i] = float(row[2]) * bars[i, 4]
        last, interval = i, step
    if last is None or last + interval <= 192:
        raise ValueError("missing last funding")
    bars[:, 4] = payments
    return bars


def opportunities(samples, arm, delay, stress):
    skipped = []
    events = []
    for h, stamp, s, bars, rule in samples:
        change = bars[47, 3] - bars[0, 0]
        if (arm == "short_winner" and change <= 0) or (arm == "short_loser" and change >= 0):
            continue
        i = 48 + delay
        px = bars[i, 0]
        units = (Decimal(50) / Decimal(str(px)) // rule["step"]) * rule["step"]
        if not eligible(rule, units, px):
            skipped.append(s)
            continue
        qty = float(units) * (1 if arm == "long" else -1)
        events.append(dict(symbol=s, hour=h + i, qty=qty, **path(bars[i : i + 121], qty, stress)))
    return events, skipped


def qualifies(row):
    return bool(
        row["count"] >= 100
        and row["net"] > 0
        and (row["pf"] or 0) >= 1.2
        and row["excluding_top_two"] > 0
        and not row["halt"]
        and row["daily"] < 3
        and row["drawdown"] < 5
    )


def run(root):
    universe = json.loads((HERE / "listing_universe.json").read_text())["symbols"]
    pin = json.loads((HERE / "listing_archives.json").read_text())
    if len(universe) != 299 or set(pin) != set(universe):
        raise ValueError("listing panel changed")
    ranked = sorted((meta["start"], s) for s, meta in universe.items())
    groups = {"development": [], "later": []}
    errors = {}
    overlap = []
    for n, (stamp, s) in enumerate(ranked):
        h = stamp // HOUR + 1
        if n < 150 and (h + 192) * HOUR >= ranked[150][0]:
            overlap.append(s)
            continue
        try:
            bars = history(root, pin[s], h)
            # Use only the snapshot's size constraints for historical replay.
            # Current listing status is never used to drop delisted markets.
            rule = rules(dict(status="TRADING", filters=universe[s]["filters"]))
        except (ValueError, FileNotFoundError) as exc:
            errors[s] = str(exc) if isinstance(exc, ValueError) else "missing archive"
            continue
        groups["development" if n < 150 else "later"].append((h, stamp, s, bars, rule))
    output = {}
    ledger = []
    gates = {arm: not errors for arm in ARMS}
    for group, samples in groups.items():
        output[group] = {}
        for arm in ARMS:
            result = output[group][arm] = {}
            for delay in (0, 24):
                for stress in (False, True):
                    entries, skips = opportunities(samples, arm, delay, stress)
                    stat, trades = aggregate(entries)
                    key = ("stress" if stress else "base") + str(delay)
                    result[key] = dict(**stat, untradeable=skips, eligible=len(entries))
                    ledger.extend(dict(group=group, arm=arm, scenario=key, **r) for r in trades)
                    if stress:
                        gates[arm] &= qualifies(stat)
    return dict(
        orders=0,
        eligible_for_demo=False,
        screen=gates,
        missing=errors,
        overlap=overlap,
        coverage={k: len(v) for k, v in groups.items()},
        results=output,
    ), ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    report, events = run(args.root)
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False, ensure_ascii=False) + "\n")
    args.out.with_suffix(".jsonl").write_text("".join(json.dumps(e, allow_nan=False) + "\n" for e in events))
