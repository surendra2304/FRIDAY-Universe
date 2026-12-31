"""Prospective, public test environment quotes. No credentials or orders."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import time

from carry_depth import _book, _vwap
from carry_forward import _times
from demo_pair_watch import VENUES, amount, capture, public, receipt_sum
from family_screen import DEV, HOLD, REPLICA

DAY = 86400000
DEC30_SHA256 = "cf2c86b6ca97597b91b07ff3c04e33818a8121cecd3336f8f761a270f49d99ad"
PAIRS = sorted(DEV | HOLD) + sorted(REPLICA)


def history_window(day):
    if type(day) is not int or day <= 30 * DAY or day % DAY:
        raise ValueError("expected midnight")
    return day - 30 * DAY - DAY // 6, day - DAY // 6 - 1


def projection(symbol, day, rows):
    start, end = history_window(day)
    receipt_sum(symbol, start, end, rows, 1)
    rates = [float(r["fundingRate"]) for r in rows]
    adjusted = [min(x, 2 * x) for x in rates]
    month, week = sum(adjusted) * 20000, sum(adjusted[-21:]) * 10000
    if not math.isfinite(month + week):
        raise ValueError("invalid rates")
    return dict(funding_bps=month, week_bps=week, eligible=month > 66 and week > 0)


def value(symbol, first, later, rows, q, *, instant=False):
    _, t = _times(first)
    end, observed = _times(later)
    if instant:
        if first != later or rows:
            raise ValueError("different quote")
        funding = adverse = 0.0
    else:
        if end - t < 7 * DAY:
            raise ValueError("observation not mature")
        funding, adverse = receipt_sum(symbol, t, end, rows, q)
    if symbol not in PAIRS or not 0 < q < float("inf"):
        raise ValueError("invalid quantity")
    a = _vwap(_book(first["spot"], False)["asks"], q)
    b = _vwap(_book(first["futures"], True)["bids"], q)
    c = _vwap(_book(later["spot"], False)["bids"], q)
    d = _vwap(_book(later["futures"], True)["asks"], q)
    gross = q * (c - a + b - d)
    fees = q * ((a + c) * 0.001 + (b + d) * 0.0005)
    stress = gross - fees + adverse - 0.0009 * q * (a + b + c + d)
    return dict(
        orders=0,
        quantity=q,
        entry_ms=t,
        observed_ms=observed,
        gross=gross,
        fees=fees,
        funding=funding,
        net=gross - fees + funding,
        stress_net=stress,
        stress_bps=stress * 10000 / (q * a),
    )


def filters():
    selected = {s: {} for s in PAIRS}
    for venue in VENUES:
        symbols = public(venue, "exchangeInfo")["symbols"]
        for s in PAIRS:
            hit = [r for r in symbols if r["symbol"] == s and r["status"] == "TRADING"]
            if len(hit) != 1:
                continue
            use = {"LOT_SIZE", "MARKET_LOT_SIZE", "MIN_NOTIONAL" if venue == "futures" else "NOTIONAL"}
            ff = [r for r in hit[0]["filters"] if r["filterType"] in use]
            if len(ff) == 3 and {r["filterType"] for r in ff} == use:
                selected[s][venue] = {r["filterType"]: r for r in ff}
    return selected


def begin():
    day = int(time.time() * 1000) // DAY * DAY
    lo, hi = history_window(day)
    items = filters()

    def query(s):
        try:
            rates = public("futures", "fundingRate", symbol=s, startTime=lo, endTime=hi, limit=1000)
            return dict(rates=rates)
        except Exception as e:
            return dict(unavailable=type(e).__name__)

    with ThreadPoolExecutor(max_workers=3) as ex:
        records = dict(zip(PAIRS, ex.map(query, PAIRS)))
    for s in PAIRS:
        entry = records[s]
        entry["filters"] = items[s]
        try:
            entry["book"] = capture(s)
        except Exception as e:
            entry["depth_error"] = str(e) if type(e) is ValueError else type(e).__name__
    return dict(venues=VENUES, day=day, records=records)


def assess(snap):
    if snap["venues"] != VENUES or set(snap["records"]) != set(PAIRS):
        raise ValueError("incomplete study")
    out = {}
    day = snap["day"]
    for s in PAIRS:
        row = snap["records"][s]
        status = out[s] = {}
        try:
            status.update(projection(s, day, row["rates"]))
            if set(row["filters"]) != set(VENUES):
                raise ValueError("missing trading filters")
            if "book" not in row:
                raise ValueError(row.get("depth_error", "missing quote"))
            pair = row["book"]
            start, stop = _times(pair)
            if not day <= start <= stop < day + DAY:
                raise ValueError("quote outside observation day")
            q = amount(s, row["filters"], pair, cap=75)
            v = value(s, pair, pair, [], q, instant=True)
            status.update(roundtrip=v, covered=status["eligible"] and status["funding_bps"] + v["stress_bps"] > 0)
        except (ValueError, KeyError, TypeError, ArithmeticError) as e:
            status["unavailable"] = str(e)
    return dict(entries_authorized=False, orders=0, records=out)


def follow(raw):
    if hashlib.sha256(raw).hexdigest() != DEC30_SHA256:
        raise ValueError("changed source")
    snap = json.loads(raw)
    initial = assess(snap)["records"]
    last = max(r["roundtrip"]["entry_ms"] for r in initial.values() if "roundtrip" in r)
    if int(time.time() * 1000) < last + 7 * DAY:
        raise ValueError("observation not mature")
    marks = {}
    for s in PAIRS:
        if "roundtrip" not in initial[s]:
            marks[s] = dict(unavailable="no opening quote")
            continue
        try:
            pair = snap["records"][s]["book"]
            _, opening = _times(pair)
            if int(time.time() * 1000) < opening + 7 * DAY:
                raise ValueError("observation not mature")
            latest = capture(s)
            stop, _ = _times(latest)
            receipts = public("futures", "fundingRate", symbol=s, startTime=opening + 1, endTime=stop, limit=1000)
            result = value(s, pair, latest, receipts, initial[s]["roundtrip"]["quantity"])
            marks[s] = dict(book=latest, receipts=receipts, result=result)
        except Exception as e:
            marks[s] = dict(unavailable=str(e) if type(e) is ValueError else type(e).__name__)
    return dict(entries_authorized=False, orders=0, source_sha256=hashlib.sha256(raw).hexdigest(), marks=marks)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mode", choices=("capture", "assess", "follow"))
    cli.add_argument("snapshot", type=Path)
    cli.add_argument("output", type=Path, nargs="?")
    args = cli.parse_args()
    if args.mode == "capture":
        if args.snapshot.exists():
            raise ValueError("snapshot exists")
        output = args.snapshot
        result = begin()
    else:
        if not args.output or args.output.exists():
            raise ValueError("new report required")
        output = args.output
        raw = args.snapshot.read_bytes()
        result = assess(json.loads(raw)) if args.mode == "assess" else follow(raw)
    with output.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
        f.write("\n")
