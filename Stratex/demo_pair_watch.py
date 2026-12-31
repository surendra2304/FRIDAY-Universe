"""Public testnet quotes only. No keys, order interface, balances or execution."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from email.utils import parsedate_to_datetime
import hashlib
import json
import math
from pathlib import Path
import time

import requests

from carry_depth import _book, _vwap
from carry_forward import INTERVAL, _times
from lot_replay import eligible, rules

VENUES = {"spot": "https://testnet.binance.vision/api/v3/", "futures": "https://demo-fapi.binance.com/fapi/v1/"}
SYMBOLS = ("BTCUSDT", "XRPUSDT")


def public(venue, endpoint, **params):
    if endpoint not in ("exchangeInfo", "depth", "fundingRate"):
        raise ValueError("unsupported data request")
    start = time.time_ns() // 1000000
    r = requests.get(VENUES[venue] + endpoint, params=params, timeout=7, allow_redirects=False)
    end = time.time_ns() // 1000000
    if r.status_code != 200:
        raise ValueError("unavailable public data")
    if endpoint == "depth":
        stamp = int(parsedate_to_datetime(r.headers["Date"]).timestamp() * 1000)
        return dict(started_ms=start, received_ms=end, server_ms=stamp, book=r.json())
    return r.json()


def limits():
    out = {}
    for venue in VENUES:
        rows = public(venue, "exchangeInfo")["symbols"]
        for symbol in SYMBOLS:
            (row,) = [x for x in rows if x["symbol"] == symbol]
            if row["status"] != "TRADING":
                raise ValueError("inactive instrument")
            fields = {f["filterType"]: f for f in row["filters"]}
            out.setdefault(symbol, {})[venue] = fields
    return out


def amount(symbol, filters, pair, *, cap=1250):
    spot, perp = filters["spot"], filters["futures"]
    rule = rules(dict(status="TRADING", filters=[perp[k] for k in ("LOT_SIZE", "MARKET_LOT_SIZE", "MIN_NOTIONAL")]))
    lot = spot["LOT_SIZE"]
    market = spot["MARKET_LOT_SIZE"]
    steps = [rule["step"], Decimal(lot["stepSize"]), Decimal(market["stepSize"])]
    step = max(steps)
    if any(x < 0 or (x and step % x) for x in steps):
        raise ValueError("incompatible increments")
    a = _book(pair["spot"], False)["asks"]
    b = _book(pair["futures"], True)["bids"]
    if cap not in (75, 1250):
        raise ValueError("unsupported simulation cap")
    budget = Decimal(cap)
    q = budget / Decimal(str(max(a[0][0], b[0][0]))) // step * step
    while q > 0:
        av = _vwap(a, float(q))
        bv = _vwap(b, float(q))
        if float(q) * max(av, bv) <= float(budget):
            break
        q -= step
    if q <= 0 or not eligible(rule, q, bv) or abs(av / bv - 1) > 0.01:
        raise ValueError("invalid matched exposure")
    for row in [lot, market]:
        if not Decimal(row["minQty"]) <= q <= Decimal(row["maxQty"]):
            raise ValueError("invalid spot quantity")
    notional = spot["NOTIONAL"]
    if not Decimal(notional["minNotional"]) <= q * Decimal(str(av)) <= Decimal(notional["maxNotional"]):
        raise ValueError("invalid spot notional")
    return float(q)


def receipt_sum(symbol, entry, end, receipts, qty):
    boundaries = range(entry // INTERVAL + 1, end // INTERVAL + 1)
    if len(receipts) != len(boundaries):
        raise ValueError("missing or extra settlement")
    gross = stressed = 0.0
    for i, r in zip(boundaries, receipts):
        tick = int(r["fundingTime"])
        price, rate = float(r["markPrice"]), float(r["fundingRate"])
        if (
            r["symbol"] != symbol
            or not 0 <= tick - i * INTERVAL < 1000
            or not entry < tick <= end
            or not math.isfinite(price)
            or price <= 0
            or not math.isfinite(rate)
        ):
            raise ValueError("invalid settlement")
        paid = price * rate * qty
        gross += paid
        stressed += min(paid, 2 * paid)
    return gross, stressed


def roundtrip(symbol, first, last, receipts, qty):
    _, start = _times(first)
    end, stamp = _times(last)
    if start >= end or symbol not in SYMBOLS or not 0 < qty < float("inf"):
        raise ValueError("invalid observation")
    a = _vwap(_book(first["spot"], False)["asks"], qty)
    b = _vwap(_book(first["futures"], True)["bids"], qty)
    c = _vwap(_book(last["spot"], False)["bids"], qty)
    d = _vwap(_book(last["futures"], True)["asks"], qty)
    funding, adverse = receipt_sum(symbol, start, end, receipts, qty)
    gross = qty * ((c - a) + (b - d))
    fees = qty * (0.001 * (a + c) + 0.0005 * (b + d))
    return dict(
        orders=0,
        entry_ms=start,
        observed_ms=stamp,
        quantity=qty,
        spot_buy=a,
        spot_sell=c,
        futures_sell=b,
        futures_buy=d,
        gross=gross,
        fees=fees,
        funding=funding,
        net=gross + funding - fees,
        stress_net=gross + adverse - fees - qty * 0.0009 * (a + b + c + d),
        receipts=len(receipts),
    )


def capture(symbol):
    with ThreadPoolExecutor(max_workers=2) as pool:
        work = {v: pool.submit(public, v, "depth", symbol=symbol, limit=20) for v in VENUES}
        obj = {v: f.result() for v, f in work.items()}
    _times(obj)
    for v in VENUES:
        _book(obj[v], v == "futures")
    return obj


def begin():
    filters = limits()
    initial = {}
    for s in SYMBOLS:
        pair = capture(s)
        size = amount(s, filters[s], pair)
        initial[s] = dict(book=pair, quantity=size)
    return dict(venues=VENUES, mode="OBSERVATION_ONLY", filters=filters, initial=initial)


def observe(source):
    raw = source.read_bytes()
    start = json.loads(raw)
    if start["venues"] != VENUES or start["mode"] != "OBSERVATION_ONLY":
        raise ValueError("unexpected source")
    result = {}
    for s in SYMBOLS:
        first = start["initial"][s]["book"]
        size = amount(s, start["filters"][s], first)
        if size != start["initial"][s]["quantity"]:
            raise ValueError("quantity mismatch")
        later = capture(s)
        _, t = _times(first)
        end, _ = _times(later)
        payments = (
            []
            if end // INTERVAL == t // INTERVAL
            else public("futures", "fundingRate", symbol=s, startTime=t + 1, endTime=end, limit=1000)
        )
        result[s] = dict(book=later, payments=payments, result=roundtrip(s, first, later, payments, size))
    return dict(mode="OBSERVATION_ONLY", source_sha256=hashlib.sha256(raw).hexdigest(), marks=result)


def decimal_check(first, last, payments, row):
    """Cross-check quote-currency cash flows independently using raw decimal levels."""
    quantity = Decimal(str(row["quantity"]))

    def sweep(pair, venue, side):
        remaining = quantity
        total = Decimal(0)
        for price, size in pair[venue]["book"][side]:
            take = min(remaining, Decimal(str(size)))
            total += take * Decimal(str(price))
            remaining -= take
            if remaining == 0:
                return total
        raise ValueError("incomplete depth")

    buy = sweep(first, "spot", "asks")
    sell = sweep(last, "spot", "bids")
    short = sweep(first, "futures", "bids")
    cover = sweep(last, "futures", "asks")
    gross = sell - buy + short - cover
    fees = (buy + sell) / 1000 + (short + cover) / 2000
    flows = [quantity * Decimal(str(r["markPrice"])) * Decimal(str(r["fundingRate"])) for r in payments]
    net = gross - fees + sum(flows)
    adverse = net + sum(p for p in flows if p < 0) - (buy + sell + short + cover) * 9 / 10000
    for k, v in dict(gross=gross, fees=fees, funding=sum(flows), net=net, stress_net=adverse).items():
        if not math.isclose(float(v), row[k], rel_tol=1e-12, abs_tol=1e-9):
            raise ValueError("cash flow mismatch")


def replay(source, target):
    raw = source.read_bytes()
    start = json.loads(raw)
    mark = json.loads(target.read_bytes())
    if (
        mark["source_sha256"] != hashlib.sha256(raw).hexdigest()
        or start["venues"] != VENUES
        or start["mode"] != "OBSERVATION_ONLY"
        or mark["mode"] != start["mode"]
        or any(set(x) != set(SYMBOLS) for x in (start["initial"], start["filters"], mark["marks"]))
    ):
        raise ValueError("invalid observation pair")
    out = {}
    for s in SYMBOLS:
        original, current = start["initial"][s], mark["marks"][s]
        first, last = original["book"], current["book"]
        for pair in (first, last):
            if set(pair) != set(VENUES) or any(
                type(q[k]) is not int or q[k] <= 0
                for q in pair.values()
                for k in ("started_ms", "received_ms", "server_ms")
            ):
                raise ValueError("invalid quote metadata")
        size = amount(s, start["filters"][s], first)
        if size != original["quantity"]:
            raise ValueError("invalid initial size")
        row = roundtrip(s, first, last, current["payments"], size)
        if (
            row != current["result"]
            or not all(math.isfinite(n) for n in row.values())
            or row["observed_ms"] > time.time_ns() // 1000000 + 500
        ):
            raise ValueError("inconsistent cash flows or time")
        decimal_check(first, last, current["payments"], row)
        out[s] = row
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="new output file, or initial snapshot for --replay")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--from-file", type=Path)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if args.replay:
        print(json.dumps(replay(args.path, args.replay), allow_nan=False, indent=2))
    else:
        result = observe(args.from_file) if args.from_file else begin()
        payload = json.dumps(result, allow_nan=False, indent=2) + "\n"
        with args.path.open("x") as f:
            f.write(payload)
