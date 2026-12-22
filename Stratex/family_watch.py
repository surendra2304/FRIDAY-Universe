"""Research only. Record predictions before outcomes, never send orders."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from family_screen import FAMILIES, HOLD, REPLICA, features


def context(data, symbol, decision, side):
    """Annotate only. A forecast or news item cannot authorize an entry."""
    if side == 0:
        return "flat"
    try:
        issued = pd.Timestamp(data["timestamp"])
        received = pd.Timestamp(data["received_at"], unit="s", tz="UTC")
        if not (data["status"] == "OK" and data["symbol"] == symbol
                and isinstance(data["forecast_id"], str) and data["forecast_id"].strip()
                and data["intelx_context_included"] is True and data["evidence_class"] == "live"
                and data["confidence_status"] == "measured"
                and issued.tzinfo is not None and issued <= received <= decision
                and decision-issued <= pd.Timedelta(minutes=30)
                and data["drawdown_risk"]["horizon_hours"] == 24):
            return "unverified"
        risk = data["drawdown_risk"]["risk_level"]
        regime = data["regime_outlook"]["current"]
        if risk in ("HIGH", "CRITICAL") or regime == "HIGH_VOLATILITY":
            return "high_risk"
        if risk not in ("LOW", "MEDIUM"):
            return "unverified"
        if regime == "RANGING":
            return "neutral"
        return "aligned" if {"TRENDING_BULL": 1, "TRENDING_BEAR": -1}[regime] == side else "opposed"
    except (TypeError, KeyError, AttributeError, ValueError, OverflowError):
        return "unverified"


def get(path, symbol, **params):
    r = requests.get("https://fapi.binance.com/fapi/v1/" + path,
                     params=dict(symbol=symbol, **params), timeout=15, allow_redirects=False)
    r.raise_for_status()
    return r.json()


def snapshot(symbol, forecasts):
    boundary = pd.Timestamp.now(tz="UTC").floor("4h")
    ms = int(boundary.timestamp()) * 1000
    start = ms - 200 * 14400000
    candles = get("klines", symbol, interval="4h", startTime=start, endTime=ms-1, limit=200)
    if [r[0] for r in candles] != list(range(start, ms, 14400000)):
        raise ValueError("Missing candles")
    funding = get("fundingRate", symbol, startTime=start, endTime=ms-1, limit=200)
    times = [r["fundingTime"]//28800000*28800000 for r in funding]
    if (times != [r[0] for r in candles if not r[0] % 28800000]
            or any(r["symbol"] != symbol or r["fundingTime"] % 28800000 >= 1000 for r in funding)):
        raise ValueError("Funding grid mismatch")
    rates = {t: float(r["fundingRate"]) for t, r in zip(times, funding)}
    d = pd.DataFrame([dict(open=float(r[1]), high=float(r[2]), low=float(r[3]),
                           close=float(r[4]), volume=float(r[5]), taker_buy_volume=float(r[9]),
                           mark_open=1., funding_per_unit=rates.get(r[0], 0.)) for r in candles])
    if (not np.isfinite(d.to_numpy()).all() or (d.low <= 0).any()
            or (d.low > d[["open", "close"]].min(axis=1)).any()
            or (d.high < d[["open", "close"]].max(axis=1)).any()
            or (d.taker_buy_volume < 0).any() or (d.taker_buy_volume > d.volume).any()):
        raise ValueError("Invalid inputs")
    # Add the decision index. The two-row shift excludes the most recent candle.
    f = features(d.reindex(range(201))).iloc[-1]
    quote = get("ticker/bookTicker", symbol)
    now = pd.Timestamp.now(tz="UTC")
    bid, ask = float(quote["bidPrice"]), float(quote["askPrice"])
    if (now.floor("4h") != boundary or not 0 < bid < ask < float("inf")
            or quote["symbol"] != symbol or not 0 <= now.timestamp()*1000-quote["time"] <= 5000):
        raise ValueError("Stale or crossed quote")
    signals = {name: int(f[name]) for name in FAMILIES}
    evidence = forecasts.get(symbol, {})
    return dict(observed=now.isoformat(), signal_cutoff=(boundary-pd.Timedelta(hours=4)).isoformat(),
                bid=bid, ask=ask, regime=f.regime, signals=signals,
                advice={n: context(evidence, symbol, now, s) for n, s in signals.items()},
                forecast_id=evidence.get("forecast_id"), order_authorized=False)


def watch(forecasts):
    def observe(s):
        try:
            return s, snapshot(s, forecasts)
        except Exception as exc:
            return s, dict(unavailable=str(exc) if type(exc) is ValueError else type(exc).__name__)
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(observe, HOLD | REPLICA))


def outcome(symbol, sample, now):
    """Return stressed 24-hour diagnostic percentages, independent of 72h backtests."""
    start = pd.Timestamp(sample["observed"])
    finish = (start + pd.Timedelta(hours=24)).ceil("min")
    if start.tzinfo is None or now < finish + pd.Timedelta(minutes=1):
        raise ValueError("Forward observation pending")
    end = int(finish.timestamp()*1000)
    begin = int(start.timestamp()*1000)
    bar = get("klines", symbol, interval="1m", startTime=end, endTime=end+59999, limit=1)
    if len(bar) != 1 or bar[0][0] != end:
        raise ValueError("Missing forward open")
    px = float(bar[0][1])
    if not (0 < px < float("inf") and 0 < sample["bid"] < sample["ask"] < float("inf")):
        raise ValueError("Invalid prices")
    interval = 28800000
    # A settlement on the exit boundary belongs to the departing position.
    payments = get("fundingRate", symbol, startTime=begin+1, endTime=end+999, limit=20)
    expected = range(begin//interval+1, end//interval+1)
    if len(payments) != len(expected):
        raise ValueError("Incomplete funding history")
    transfers = []
    for index, r in zip(expected, payments):
        mark, rate = float(r["markPrice"]), float(r["fundingRate"])
        if (r["symbol"] != symbol or not 0 <= r["fundingTime"]-index*interval < 1000
                or not 0 < mark < float("inf") or not np.isfinite(rate)):
            raise ValueError("Invalid funding receipt")
        transfers.append(mark*rate)
    result = {}
    for family, side in sample["signals"].items():
        if side not in (-1, 0, 1):
            raise ValueError("Invalid direction")
        entry = sample["ask" if side > 0 else "bid"]
        paid = sum(min(-side*v, -2*side*v) for v in transfers)
        result[family] = 100*(side*(px-entry)+paid-.002*(px+entry))/entry if side else 0.
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--forecasts", type=Path)
    mode.add_argument("--score", type=Path)
    args = parser.parse_args()
    if args.score:
        original = json.loads(args.score.read_text())
        if set(original) != set(HOLD | REPLICA) or any("unavailable" in v for v in original.values()):
            parser.error("Incomplete original sample")
        now = pd.Timestamp.now(tz="UTC")
        result = {s: outcome(s, x, now) for s, x in original.items()}
    else:
        result = watch(json.loads(args.forecasts.read_text()) if args.forecasts else {})
    with args.output.open("x") as out:
        json.dump(result, out, allow_nan=False, indent=2)
