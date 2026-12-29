"""Reprice the immutable Dec 28 family observation from public receipts only."""

from decimal import Decimal
from pathlib import Path
import hashlib
import json
import math
from statistics import mean

import pandas as pd
from family_screen import HOLD, REPLICA, FAMILIES

PIN = "396ff8072139587e2a6734dcff9af3fccd39fe1d65479b7a106c1ad83afc2c61"


def calculate(symbol, sample, raw, now):
    opened = pd.Timestamp(sample["observed"])
    end = (opened + pd.Timedelta(days=1)).ceil("min")
    bar = raw["klines"]
    if (
        sample["order_authorized"] is not False
        or opened.tzinfo is None
        or now < end + pd.Timedelta(minutes=1)
        or len(bar) != 1
        or bar[0][0] != end.value // 10**6
    ):
        raise ValueError("wrong or premature observation")
    bid, ask, exit_px = [Decimal(str(x)) for x in (sample["bid"], sample["ask"], bar[0][1])]
    if not all(x.is_finite() and x > 0 for x in (bid, ask, exit_px)) or bid >= ask:
        raise ValueError("invalid quotes")
    schedule = pd.date_range(opened.floor("8h") + pd.Timedelta(hours=8), end, freq="8h")
    payments = []
    for due, row in zip(schedule, raw["fundingRate"], strict=True):
        price, rate = Decimal(str(row["markPrice"])), Decimal(str(row["fundingRate"]))
        if (
            row["symbol"] != symbol
            or not 0 <= row["fundingTime"] - due.value // 10**6 < 1000
            or not price.is_finite()
            or price <= 0
            or not rate.is_finite()
        ):
            raise ValueError("bad settlement")
        payments.append(price * rate)
    scores = {}
    for name, side in sample["signals"].items():
        if type(side) is not int or side not in (-1, 0, 1):
            raise ValueError("invalid direction")
        if not side:
            scores[name] = 0.0
            continue
        entry = ask if side == 1 else bid
        pnl = side * (exit_px - entry) - Decimal(".002") * (entry + exit_px)
        for charge in payments:
            cash = -side * charge
            pnl += cash if cash >= 0 else 2 * cash
        scores[name] = float(100 * pnl / entry)
    return scores


def verify(root):
    raw = (root / "watch.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("changed initial observation")
    samples = json.loads(raw)
    saved = json.loads((root / "outcomes.json").read_bytes())
    if any(set(x) != set(HOLD | REPLICA) for x in (samples, saved["receipts"], saved["scores"])):
        raise ValueError("wrong universe")
    values = {n: [] for n in FAMILIES}
    for s, row in samples.items():
        scores = calculate(s, row, saved["receipts"][s], pd.Timestamp(saved["observed"]))
        if set(scores) != set(FAMILIES) or set(saved["scores"][s]) != set(FAMILIES):
            raise ValueError("wrong family")
        for k, v in scores.items():
            if not math.isclose(v, saved["scores"][s][k], rel_tol=1.0e-12, abs_tol=1.0e-10):
                raise ValueError("score mismatch")
            if row["signals"][k]:
                values[k].append(v)
    return {
        k: dict(count=len(x), positive=sum(y > 0 for y in x), mean_pct=mean(x) if x else None)
        for k, x in values.items()
    }


if __name__ == "__main__":
    print(json.dumps(verify(Path(__file__).parent / "research" / "dec28_forward"), indent=2))
