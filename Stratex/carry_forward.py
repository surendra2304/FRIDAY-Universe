"""Observe a fixed public pair benchmark. No exchange order or account access."""
import argparse
import json
import math
from pathlib import Path

from carry_depth import STEPS, REPLICATION, _book, _vwap, capture, measure

INTERVAL = 8 * 60 * 60 * 1000


def _times(pair):
    spot, perp = pair["spot"], pair["futures"]
    start = min(spot["started_ms"], perp["started_ms"])
    end = max(spot["received_ms"], perp["received_ms"])
    if abs(spot["received_ms"] - perp["received_ms"]) > 1500:
        raise ValueError("Receipt skew exceeds 1500 ms")
    if start // INTERVAL != end // INTERVAL:
        raise ValueError("Cannot place paired quote on one side of funding boundary")
    return start, end


def mark(symbol, initial, later, settlements):
    _, entry = _times(initial)
    closing, exit_time = _times(later)
    if closing <= entry:
        raise ValueError("Overlapping or reversed quote windows")
    original = measure(symbol, initial["spot"], initial["futures"])
    qty = original["coins"]
    spot = _vwap(_book(later["spot"], False)["bids"], qty)
    perp = _vwap(_book(later["futures"], True)["asks"], qty)
    expected = range(entry // INTERVAL + 1, exit_time // INTERVAL + 1)
    if len(settlements) != len(expected):
        raise ValueError("Incomplete funding history")
    funding = 0.
    for index, row in zip(expected, settlements):
        ts = int(row["fundingTime"])
        price, rate = float(row["markPrice"]), float(row["fundingRate"])
        if (row["symbol"] != symbol or not 0 <= ts - index * INTERVAL < 1000
                or ts > closing or not math.isfinite(price) or price <= 0
                or not math.isfinite(rate)):
            raise ValueError("Invalid funding receipt")
        funding += qty * price * rate
    gross = qty * ((spot - original["spot_buy"]) + (original["futures_sell"] - perp))
    fees = qty * (.001 * (spot + original["spot_buy"])
                  + .0005 * (original["futures_sell"] + perp))
    return dict(coins=qty, opened_ms=entry, marked_ms=exit_time, gross=gross,
                fees=fees, funding=funding, payments=len(expected),
                net=gross + funding - fees, elapsed_days=(exit_time-entry)/86400000)


def payments(symbol, initial, later):
    import requests

    _, entry = _times(initial)
    closing, _ = _times(later)
    if entry // INTERVAL == closing // INTERVAL:
        return []
    response = requests.get("https://fapi.binance.com/fapi/v1/fundingRate", params={
        "symbol": symbol, "startTime": entry+1, "endTime": closing, "limit": 1000,
    }, timeout=10, allow_redirects=False)
    response.raise_for_status()
    return response.json()


def observe(initial):
    quotes = capture()
    receipts, errors = {}, {}
    for sym in STEPS | REPLICATION:
        try:
            receipts[sym] = payments(sym, initial[sym], quotes[sym])
        except Exception as exc:
            errors[sym] = str(exc) if type(exc) is ValueError else type(exc).__name__
    return dict(quotes=quotes, receipts=receipts, errors=errors)


def report(initial, observation):
    results = {}
    for sym in STEPS | REPLICATION:
        try:
            results[sym] = mark(sym, initial[sym], observation["quotes"][sym],
                                observation["receipts"][sym])
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            results[sym] = {"unavailable": observation.get("errors", {}).get(sym, str(exc))}
    complete = all("net" in r for r in results.values())
    return dict(status="OBSERVATION_ONLY" if complete else "INCOMPLETE",
                mean_usdt_per_10000=sum(r["net"] for r in results.values()) / 6 if complete else None,
                minimum_days=min(r["elapsed_days"] for r in results.values()) if complete else None,
                results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", type=Path)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text())
    if args.capture:
        with args.capture.open("x") as file:
            saved = observe(baseline)
            json.dump(saved, file, allow_nan=False)
    else:
        saved = json.loads(args.replay.read_text())
    print(json.dumps(report(baseline, saved), indent=2, allow_nan=False))
