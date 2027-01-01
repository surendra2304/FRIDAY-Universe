"""Pinned public observations. Freeze entry quotes, score only after maturity."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

import pandas as pd

from family_watch import get
from family_screen import HOLD, REPLICA
from forward_cash_check import calculate

PIN = "4afe1effa7c6082524951fdfe6543e300cd28d15ca08b7b07290a0165f3e4c14"


WINDOWS = {
    "dec29": PIN,
    "dec30": "98ab4324f05d7d9c600a27b8601245e7b8edf3502606f686010179b1769fc27c",
    "dec31": "c26f4ebf8aabf3e064e6bb36836729ab5421d0d114d6a5583f656cbeab2a0fdc",
    "jan01": "8e5371f51a5384a9d7a96bfd42491c6a5ad4ce414c40ddc0ea04c7be15db482d",
}


def source(window):
    if window not in WINDOWS:
        raise ValueError("unregistered observation")
    return Path(__file__).parent / "research" / (window + "_forward") / "watch.json", WINDOWS[window]


def _now():
    return pd.Timestamp.now(tz="UTC")


def controls(row):
    signals = row["signals"]
    side = signals["momentum"]
    if (
        row["order_authorized"] is not False
        or type(side) is not int
        or side not in (-1, 0, 1)
        or set(signals) & {"countertrend", "long_only"}
    ):
        raise ValueError("invalid source")
    return dict(row, signals=dict(signals, countertrend=-side, long_only=1))


def readiness(rows):
    return max((pd.Timestamp(x["observed"]) + pd.Timedelta(days=1)).ceil("min") for x in rows) + pd.Timedelta(
        minutes=1
    )


def capture(symbol, row):
    t = pd.Timestamp(row["observed"])
    end = (t + pd.Timedelta(days=1)).ceil("min").value // 10**6
    return dict(
        klines=get("klines", symbol, interval="1m", startTime=end, endTime=end + 59999, limit=1),
        fundingRate=get("fundingRate", symbol, startTime=t.value // 10**6 + 1, endTime=end + 999, limit=20),
    )


def evaluate(samples, receipts, now, *, window="dec29"):
    if now < readiness(samples.values()) or set(receipts) != set(samples):
        raise ValueError("missing or early observation")
    scores = {s: calculate(s, controls(row), receipts[s], now) for s, row in samples.items()}
    means = {key: mean(r[key] for r in scores.values()) for key in ("momentum", "countertrend", "long_only")}
    return dict(
        source_sha256=source(window)[1],
        orders=0,
        scores=scores,
        means=means,
        excess_over_long_only=means["countertrend"] - means["long_only"],
        above_all_controls=means["countertrend"] > max(0, means["momentum"], means["long_only"]),
    )


def run(output=None, replay=None, window="dec29"):
    path, digest = source(window)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("changed observation")
    samples = json.loads(raw)
    if set(samples) != set(HOLD | REPLICA):
        raise ValueError("changed universe")
    due = readiness(samples.values())
    if output is None and replay is None:
        return dict(ready_at=due.isoformat(), markets=len(samples), orders=0)
    now = _now()
    if now < due:
        raise ValueError("paper outcomes pending until " + due.isoformat())
    if replay:
        saved = json.loads(replay.read_bytes())
        observed = pd.Timestamp(saved["observed"])
        if observed > now:
            raise ValueError("future timestamp")
        result = evaluate(samples, saved["receipts"], observed, window=window)
        if result != saved["result"]:
            raise ValueError("altered result")
        return result
    receipts = {s: capture(s, row) for s, row in samples.items()}
    result = evaluate(samples, receipts, now, window=window)
    with output.open("x") as f:
        json.dump(dict(observed=now.isoformat(), receipts=receipts, result=result), f, allow_nan=False, indent=2)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", choices=WINDOWS, default="dec29")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path)
    mode.add_argument("--replay", type=Path)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
