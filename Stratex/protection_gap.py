"""Compare a private paused demo snapshot to public mark candles. Never submits orders."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
import time

import requests

from stop_budget_audit import audit, num

DEMO = "https://demo-fapi.binance.com"
MINUTE = 60000
EIGHT = 480 * MINUTE
ROUNDING = Decimal("0.00000001")


def span(start, cutoff):
    if (
        type(start) is not int
        or type(cutoff) is not int
        or start % MINUTE
        or cutoff % MINUTE
        or not 0 < start < cutoff <= time.time_ns() // 1000000
        or cutoff - start > 14 * 24 * 60 * MINUTE
    ):
        raise ValueError("uncovered time span")


def capture(start, cutoff):
    """Fetch the entire fixed public cohort. No account data is passed to this function."""
    from demo_signal_parity import PANEL

    span(start, cutoff)

    def get(resource, s, left, right, **kwargs):
        res = requests.get(
            DEMO + "/fapi/v1/" + resource,
            params=dict(symbol=s, startTime=left, endTime=right - 1, **kwargs),
            timeout=16,
            allow_redirects=False,
        )
        res.raise_for_status()
        return res.json()

    def fetch(s):
        bars = []
        for left in range(start, cutoff, 1500 * MINUTE):
            right = min(left + 1500 * MINUTE, cutoff)
            page = get("markPriceKlines", s, left, right, interval="1m", limit=1500)
            if [row[0] for row in page] != list(range(left, right, MINUTE)):
                raise ValueError("missing or repeated mark candles")
            bars.extend(page)
        return s, dict(bars=bars, rates=get("fundingRate", s, start, cutoff, limit=1000))

    with ThreadPoolExecutor(3) as pool:
        marks = dict(pool.map(fetch, PANEL))
    return dict(start=start, cutoff=cutoff, marks=marks, source=DEMO)


def inspect(symbol, asset, start, cutoff, old_mark, qty, level):
    bars = asset["bars"]
    if len(bars) != (cutoff - start) // MINUTE:
        raise ValueError("missing mark minutes")
    touched = None
    nearest = None
    for t, row in zip(range(start, cutoff, MINUTE), bars, strict=True):
        if len(row) != 12 or type(row[0]) is not int or row[0] != t or row[6] != t + MINUTE - 1:
            raise ValueError("wrong candle")
        o, h, l, c = map(num, row[1:5])
        if not (0 < l <= min(o, c) <= max(o, c) <= h):
            raise ValueError("invalid mark range")
        if t == start and not l - ROUNDING <= old_mark <= h + ROUNDING:
            raise ValueError("snapshot outside initial range")
        distance = l - level if qty > 0 else level - h
        nearest = distance if nearest is None else min(nearest, distance)
        if distance <= 0 and touched is None:
            touched = t
    due = range(start // EIGHT + 1, (cutoff - 1) // EIGHT + 1)
    if len(due) != len(asset["rates"]):
        raise ValueError("unconfirmed eight-hour funding grid")
    paid = Decimal(0)
    for tick, x in zip(due, asset["rates"], strict=True):
        stamp = x["fundingTime"]
        p, r = num(x["markPrice"]), num(x["fundingRate"])
        if (
            x["symbol"] != symbol
            or type(stamp) is not int
            or not 0 <= stamp - tick * EIGHT < 1000
            or abs(r) >= 1
            or p <= 0
        ):
            raise ValueError("wrong funding identity")
        bar = bars[(stamp - start) // MINUTE]
        if not num(bar[3]) - ROUNDING <= p <= num(bar[2]) + ROUNDING:
            raise ValueError("funding price outside mark range")
        paid -= qty * p * r
    return dict(
        first_touch_ms=touched,
        initial_minute_ambiguous=touched == start,
        closest_distance_pct=float(100 * nearest / level),
        last_mark=str(c),
    ), paid


def review(account, history):
    prior = audit(account)
    if not account["paused"] or not account["count"] or "mark_mismatch" in prior["flags"]:
        raise ValueError("need consistent paused snapshot")
    start, cutoff = history["start"], history["cutoff"]
    span(start, cutoff)
    if (
        history["source"] != DEMO
        or start != int(num(account["t"]) // 60) * MINUTE
        or start % EIGHT == 0
        or num(account["end"]) * 1000 >= start + MINUTE
    ):
        raise ValueError("ambiguous or wrong snapshot boundary")
    levels = {s: num(v) for s, _, _, v, *_ in account["stops"]}
    rows = {}
    floating = paid = Decimal(0)
    receipts = 0
    for s, _, quantity, mark, entry in account["positions"]:
        if s not in history["marks"]:
            raise ValueError("missing symbol")
        q = num(quantity)
        source = history["marks"][s]
        rows[s], amount = inspect(s, source, start, cutoff, num(mark), q, levels[s])
        paid += amount
        receipts += len(source["rates"])
        floating += q * (num(rows[s]["last_mark"]) - num(entry))
    scenario = None
    if all(x["first_touch_ms"] is None for x in rows.values()):
        scenario = dict(
            assumption="constant inventory and unchanged stops, no other cash flows",
            funding=float(paid),
            receipts=receipts,
            floating=float(floating),
            estimated_equity=float(num(account["wallet"]) + paid + floating),
        )
    return dict(
        status="UNVERIFIED_SCENARIO",
        snapshot_end=account["end"],
        cutoff_exclusive_ms=cutoff,
        verified_balance=None,
        orders=0,
        entries_authorized=False,
        rows=rows,
        scenario=scenario,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    collect = sub.add_parser("collect")
    collect.add_argument("start", type=int)
    collect.add_argument("cutoff", type=int)
    collect.add_argument("output", type=Path)
    offline = sub.add_parser("review")
    offline.add_argument("private", type=Path)
    offline.add_argument("history", type=Path)
    offline.add_argument("sha256")
    args = cli.parse_args()
    if args.mode == "collect":
        data = json.dumps(capture(args.start, args.cutoff), allow_nan=False, separators=(",", ":")).encode()
        with args.output.open("xb") as out:
            out.write(gzip.compress(data, mtime=0))
        print(hashlib.sha256(data).hexdigest())
    else:
        data = gzip.decompress(args.history.read_bytes())
        if hashlib.sha256(data).hexdigest() != args.sha256:
            raise ValueError("changed market data")
        print(json.dumps(review(json.loads(args.private.read_bytes()), json.loads(data)), allow_nan=False, indent=2))
