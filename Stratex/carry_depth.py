"""Public order-book observations only. No exchange account or order interface."""
import argparse
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, ROUND_DOWN
from email.utils import parsedate_to_datetime
from pathlib import Path

from carry_stress import REPLICATION, STEPS

URLS = {
    "spot": "https://api.binance.com/api/v3/depth",
    "futures": "https://fapi.binance.com/fapi/v1/depth",
}


def _capture(venue, symbol):
    import requests

    start = time.time_ns() // 1000000
    response = requests.get(URLS[venue], params={"symbol": symbol, "limit": 20},
                            timeout=5, allow_redirects=False)
    received = time.time_ns() // 1000000
    response.raise_for_status()
    if response.status_code != 200:
        raise ValueError("Unexpected response")
    server = parsedate_to_datetime(response.headers["Date"])
    return dict(received_ms=received, started_ms=start, server_ms=int(server.timestamp()*1000),
                book=response.json())


def _book(snapshot, futures):
    start, end = snapshot["started_ms"], snapshot["received_ms"]
    data = snapshot["book"]
    if not (0 <= end - start <= 2500 and -500 <= end - snapshot["server_ms"] <= 3000):
        raise ValueError("Slow or outdated HTTP snapshot")
    if futures and ("T" not in data or not -500 <= end - data["T"] <= 2500):
        raise ValueError("Missing or stale futures transaction time")
    if not data.get("lastUpdateId"):
        raise ValueError("Missing sequence")
    sides = {}
    for name, sign in (("bids", -1), ("asks", 1)):
        levels = [(float(price), float(qty)) for price, qty in data[name]]
        if not levels or not all(v > 0 and math.isfinite(v) for pair in levels for v in pair):
            raise ValueError("Bad order book")
        if any(sign * (b[0] - a[0]) <= 0 for a, b in zip(levels, levels[1:])):
            raise ValueError("Unsorted levels")
        sides[name] = levels
    if sides["bids"][0][0] >= sides["asks"][0][0]:
        raise ValueError("Crossed book")
    return sides


def _vwap(levels, quantity):
    remaining, value = quantity, 0.
    for price, size in levels:
        take = min(remaining, size)
        value += take * price
        remaining -= take
        if remaining <= 1e-12:
            return value / quantity
    raise ValueError("Insufficient displayed depth")


def measure(symbol, spot, futures):
    if abs(spot["received_ms"] - futures["received_ms"]) > 1500:
        raise ValueError("Quote pair too far apart")
    s, f = _book(spot, False), _book(futures, True)
    mid = (s["asks"][0][0] + s["bids"][0][0]) / 2
    step = Decimal((STEPS | REPLICATION)[symbol])
    qty = float((Decimal("2500") / Decimal(str(mid))).quantize(step, rounding=ROUND_DOWN))
    if qty <= 0:
        raise ValueError("No whole lot")
    sb, ss, fb, fs = (_vwap(book[side], qty)
                      for book in (s, f) for side in ("asks", "bids"))
    depth = ((sb - ss) + (fb - fs)) * qty
    fees = ((sb + ss) * .001 + (fb + fs) * .0005) * qty
    return dict(coins=qty, spot_buy=sb, spot_sell=ss, futures_sell=fs, futures_buy=fb,
                spread_depth_usdt=depth, fees_usdt=fees,
                round_trip_bps=(depth + fees) * 10000 / (qty * mid))


def capture():
    snapshots = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for symbol in STEPS | REPLICATION:
            futures = {venue: pool.submit(_capture, venue, symbol) for venue in URLS}
            try:
                snapshots[symbol] = {v: f.result() for v, f in futures.items()}
            except Exception as exc:
                snapshots[symbol] = {"unavailable": type(exc).__name__}
    return snapshots


def report(data):
    rows = {}
    for symbol in STEPS | REPLICATION:
        pair = data.get(symbol, {})
        try:
            rows[symbol] = measure(symbol, pair["spot"], pair["futures"])
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            rows[symbol] = {"unavailable": pair.get("unavailable", str(exc))}
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--capture", type=Path)
    choice.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if args.capture:
        with args.capture.open("x") as f:
            data = capture()
            json.dump(data, f, allow_nan=False)
    else:
        data = json.loads(args.replay.read_text())
    print(json.dumps(report(data), indent=2, allow_nan=False))
