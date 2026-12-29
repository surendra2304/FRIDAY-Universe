"""Dec 29 public observations. Freeze entry quotes, score only after maturity."""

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
    return max((pd.Timestamp(x["observed"]) + pd.Timedelta(days=1)).ceil("min") for x in rows) + pd.Timedelta(minutes=1)


def capture(symbol, row):
    t = pd.Timestamp(row["observed"])
    end = (t + pd.Timedelta(days=1)).ceil("min").value // 10**6
    return dict(
        klines=get("klines", symbol, interval="1m", startTime=end, endTime=end + 59999, limit=1),
        fundingRate=get("fundingRate", symbol, startTime=t.value // 10**6 + 1, endTime=end + 999, limit=20),
    )


def evaluate(samples, receipts, now):
    if now < readiness(samples.values()) or set(receipts) != set(samples):
        raise ValueError("missing or early observation")
    scores = {s: calculate(s, controls(row), receipts[s], now) for s, row in samples.items()}
    means = {key: mean(r[key] for r in scores.values()) for key in ("momentum", "countertrend", "long_only")}
    return dict(
        source_sha256=PIN,
        orders=0,
        scores=scores,
        means=means,
        excess_over_long_only=means["countertrend"] - means["long_only"],
        above_all_controls=means["countertrend"] > max(0, means["momentum"], means["long_only"]),
    )


def run(output=None, replay=None):
    raw = (Path(__file__).parent / "research" / "dec29_forward" / "watch.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("changed observation")
    samples = json.loads(raw)
    if set(samples) != set(HOLD | REPLICA):
        raise ValueError("changed universe")
    due = readiness(samples.values())
    if output is None and replay is None:
        return dict(ready_at=due.isoformat(), markets=len(samples), orders=0)
    now = pd.Timestamp.now(tz="UTC")
    if now < due:
        raise ValueError("paper outcomes pending until " + due.isoformat())
    if replay:
        saved = json.loads(replay.read_bytes())
        observed = pd.Timestamp(saved["observed"])
        if observed > now:
            raise ValueError("future timestamp")
        result = evaluate(samples, saved["receipts"], observed)
        if result != saved["result"]:
            raise ValueError("altered result")
        return result
    receipts = {s: capture(s, row) for s, row in samples.items()}
    result = evaluate(samples, receipts, now)
    with output.open("x") as f:
        json.dump(dict(observed=now.isoformat(), receipts=receipts, result=result), f, allow_nan=False, indent=2)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path)
    mode.add_argument("--replay", type=Path)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
