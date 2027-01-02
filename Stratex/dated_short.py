"""Dated short-selection observation. Public closed market records, no trading."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import os
import time
from types import SimpleNamespace

import numpy as np
import requests
from concurrent_carry import DEV, HOLD, REPLICA, FUT
from demo_agreement import payments
from demo_signal_parity import FEEDS
from lot_replay import eligible, rules
from market_breadth import measure, pick, run
from short_selection import remap

HERE = Path(__file__).parent
BAR = 14400000
OPEN = 1798876800000
BEGIN = OPEN - 180 * BAR
DAYS = 56
FINISH = OPEN + ((DAYS - 1) * 6 + 43) * BAR
ANCHOR = "8b271c587310be7730d2f64fd278aff33139b20d6857045420ee5a459192c406"


def now():
    return time.time_ns() // 1000000


def cutoff(t):
    return min(FINISH, (t - 120000) // BAR * BAR)


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def suffix(old, new):
    if old.keys() != new.keys():
        raise ValueError("changed markets")
    diff = {}
    for s, rows in new.items():
        n = len(old[s])
        if len(rows) <= n or digest(rows[:n]) != digest(old[s]):
            raise ValueError("changed or stale history")
        diff[s] = rows[n:]
    return diff


def timing(opened, captures):
    return (
        "observed_before_open" if any(opened - BAR <= t < opened for t in captures) else "reconstructed_later"
    )


def universe():
    names = dict(
        development=sorted(DEV | HOLD),
        replication=sorted(REPLICA),
        external=sorted(json.loads((HERE / "carry_external_calendar.json").read_text())["picked"]),
        transfer=sorted(json.loads((HERE / "holdout_results.json").read_text())["names"]),
    )
    if len(set(sum(names.values(), []))) != 36:
        raise ValueError("universe")
    return names


def fetch(k, **params):
    if k not in ("klines", "markPriceKlines", "fundingRate", "time"):
        raise ValueError("read only")
    for attempt in range(3):
        try:
            r = requests.get(
                FEEDS["demo"] + "/fapi/v1/" + k, params=params, timeout=16, allow_redirects=False
            )
            r.raise_for_status()
            if r.status_code != 200:
                raise ValueError("unexpected response")
            return r.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def check_bar(row, t):
    if len(row) != 12 or row[0] != t or row[6] != t + BAR - 1:
        raise ValueError("clock")
    o, h, l, c = map(float, row[1:5])
    if not (0 < l <= min(o, c) <= max(o, c) <= h and np.isfinite([o, h, l, c]).all()):
        raise ValueError("bad candle")
    return row[1:5]


def market(s, end):
    def candles(k, start):
        rows = fetch(k, symbol=s, startTime=start, endTime=end - 1, interval="4h", limit=1000)
        ticks = range(start, end, BAR)
        if len(rows) != len(ticks):
            raise ValueError(s + " incomplete " + k)
        return {t: check_bar(r, t) for t, r in zip(ticks, rows)}

    trade = candles("klines", BEGIN)
    marks = {}
    rates = {}
    if end > OPEN:
        marks = candles("markPriceKlines", OPEN)
        receipts = fetch("fundingRate", symbol=s, startTime=OPEN, endTime=end - 1, limit=1000)
        rates = payments(s, receipts, {t: r[0] for t, r in marks.items()}, OPEN, end)
        if any(t % BAR for t in rates) or len(receipts) >= 1000:
            raise ValueError("unresolved settlement")
    return [[t, r, marks.get(t), rates.get(t, 0.0)] for t, r in trade.items()]


def history(folder):
    data = {s: [] for syms in universe().values() for s in syms}
    prev = None
    times = []
    for p in sorted(folder.glob("short-*.json.gz")):
        report = json.loads(gzip.decompress(p.read_bytes()))
        signature = report.pop("sha")
        start, end, received = (report[k] for k in ("start", "end", "received"))
        if (
            signature != digest(report)
            or report["previous"] != prev
            or (prev is None and signature != ANCHOR)
            or p.name != f"short-{end}.json.gz"
            or end != cutoff(start)
            or not OPEN - BAR <= end <= FINISH
            or not start <= received <= now()
            or (times and start <= times[-1][1])
            or report["rows"].keys() != data.keys()
        ):
            raise ValueError("invalid capture")
        for s, rows in report["rows"].items():
            if not rows:
                raise ValueError("empty extension")
            for t, x, y, z in rows:
                if t != BEGIN + len(data[s]) * BAR or (t >= OPEN) != (y is not None) or not np.isfinite(z):
                    raise ValueError("gap")
                data[s].append([t, x, y, z])
            if len(data[s]) * BAR + BEGIN != end:
                raise ValueError("incomplete capture")
        prev = signature
        times.append((end, received))
    return data, times, prev


def capture(folder):
    folder.mkdir(exist_ok=True, parents=True)
    data, times, prev = history(folder)
    if not times:
        raise ValueError("missing frozen observation")
    start = now()
    end = cutoff(start)
    if end < OPEN - BAR or end <= BEGIN + len(next(iter(data.values()))) * BAR:
        raise ValueError("not due")
    server = fetch("time")["serverTime"]
    if server < end + 60000 or abs(server - now()) > 15000:
        raise ValueError("exchange clock")
    with ThreadPoolExecutor(3) as pool:
        full = dict(zip(data, pool.map(lambda s: market(s, end), data)))
    record = dict(start=start, end=end, received=now(), previous=prev, rows=suffix(data, full))
    record["sha"] = digest(record)
    dest = folder / f"short-{end}.json.gz"
    with tempfile.NamedTemporaryFile(dir=folder) as tmp:
        tmp.write(gzip.compress(json.dumps(record, separators=(",", ":"), allow_nan=False).encode(), mtime=0))
        tmp.flush()
        os.link(tmp.name, dest)
    return record["sha"]


def bundle(data):
    catalog = json.loads((HERE / "carry_external_filters.json").read_text())
    panel = {}
    for s, rows in data.items():
        candles = []
        marks = []
        for t, x, y, z in rows:
            bar = SimpleNamespace(**dict(zip(("open", "high", "low", "close"), map(float, x))), funding=z)
            candles.append(bar)
            marks.append(
                None
                if y is None
                else SimpleNamespace(**dict(zip(("open", "high", "low", "close"), map(float, y))))
            )
        limits = FUT[s] if s in FUT and s in (DEV | HOLD | REPLICA) else catalog[s]["perp"]
        panel[s] = dict(
            bars=candles,
            marks=marks,
            spec=rules(limits),
            a=np.array([[b.close, b.high, b.low] for b in candles]),
        )
    return panel


def decide(panel, times):
    n = len(next(iter(panel.values()))["bars"])
    locked = {}
    orders = {}
    signals = []
    for i in range(180, 180 + DAYS * 6, 6):
        if i > n + 1:
            break
        t = BEGIN + i * BAR
        locked = {s: x for s, x in locked.items() if x >= i}
        obs = {s: (*measure(p["a"], i), p["a"][i - 2, 0]) for s, p in panel.items()}
        chosen = pick(obs, locked, False) if len(locked) < 4 else None
        row = dict(at=t, evidence=timing(t, times), status="no_signal" if len(locked) < 4 else "reserved")
        signals.append(row)
        if not chosen:
            continue
        s, side, atr = chosen
        width = 1.5 * atr
        row.update(symbol=s, direction=side, width=width)
        if i >= n:
            row["status"] = "pending_price"
            continue
        price = panel[s]["bars"][i].open
        spec = panel[s]["spec"]
        size = min(125 / price, 5 / (width + 0.002 * price + 0.008 * (price + width)))
        q = Decimal(str(size)) // spec["step"] * spec["step"]
        if 2 * width >= price or not eligible(spec, q, price):
            row["status"] = "ineligible"
            continue
        locked[s] = i + 42
        if side < 0:
            orders[i] = dict(sym=s, qty=-float(q), entry=price, dist=width)
            row["status"] = "paper_short"
        else:
            row["status"] = "long_slot_only"
    return signals, orders


def finalize(groups, complete):
    if not complete:
        raise ValueError("unmatured observation")
    result = {}
    for name, (panel, orders) in groups.items():
        if any(len(x["bars"]) != (FINISH - BEGIN) // BAR for x in panel.values()):
            raise ValueError("incomplete history")
        shifted = remap(panel, orders, 0, 1)
        cases = result[name] = dict(missing_controls=len(orders) - len(shifted))
        for mode in ("mixed", "severe"):
            cases[mode] = {}
            for label, choice in (("paper", orders), ("control", shifted)):
                stats, trades = run(panel, choice, True, False, mixed=mode == "mixed", begin=BEGIN)
                if not stats["halt"] and len(trades) != len(choice):
                    raise ValueError("incomplete ledger")
                cases[mode][label] = dict(summary=stats, trades=trades)
    return result


def report(folder):
    data, times, signature = history(folder)
    if not times:
        raise ValueError("copy the pinned first capture")
    panel = bundle(data)
    records = {}
    groups = {}
    for name, syms in universe().items():
        part = {s: panel[s] for s in syms}
        signals, orders = decide(part, [received for end, received in times if received < end + BAR])
        groups[name] = part, orders
        records[name] = signals
    end = BEGIN + len(next(iter(data.values()))) * BAR
    return dict(
        orders=0,
        authorized=False,
        history=signature,
        through=end,
        captures=[dict(through=t, received=r) for t, r in times],
        decisions=records,
        final=finalize(groups, True) if end == FINISH else None,
    )


def next_boundary(end):
    for j in range(DAYS):
        for offset in (-1, 1):
            t = OPEN + (j * 6 + offset) * BAR
            if t > end:
                return t
    return FINISH


def monitor(folder):
    from datetime import datetime, timezone

    while True:
        r = report(folder)
        if r["through"] == FINISH:
            print("closed through final observation", flush=True)
            return
        due = next_boundary(r["through"]) + 120000
        print("next UTC", datetime.fromtimestamp(due / 1000, timezone.utc), flush=True)
        while now() < due:
            time.sleep(min(300, max(0, (due - now()) / 1000)))
        for attempt in range(3):
            try:
                print("record", capture(folder), flush=True)
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(60 * (attempt + 1))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--monitor", action="store_true")
    args = cli.parse_args()
    if args.capture:
        capture(args.folder)
    if args.monitor:
        monitor(args.folder)
    print(json.dumps(report(args.folder), indent=2, allow_nan=False))
