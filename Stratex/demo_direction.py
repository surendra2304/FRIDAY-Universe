"""Offline paired demo entry diagnosis. No order functions or credentials."""

import argparse
from collections import Counter, defaultdict
import json
from math import isfinite
from pathlib import Path
from statistics import fmean

HOUR = 3_600_000
GATES = {"V43_GATE2_PROOF", "V43_GATE3_PROOF"}


def finite(raw):
    v = float(raw)
    if not isfinite(v):
        raise ValueError("nonfinite quote")
    return v


def validate(symbol, candles, rates, start, end):
    if not (0 < start < end and start % (8 * HOUR) == end % (8 * HOUR) == 0):
        raise ValueError("unsupported window")
    prices = {}
    for row in candles:
        t, o, h, l, c, _, last = row[:7]
        o, h, l, c = map(finite, (o, h, l, c))
        if type(t) is not int or t in prices or last != t + HOUR - 1 or not 0 < l <= min(o, c) <= max(o, c) <= h:
            raise ValueError("bad candle")
        prices[t] = o
    if sorted(prices) != list(range(start, end + 1, HOUR)):
        raise ValueError("incomplete candles")
    payments = {}
    for r in rates:
        stamp = r["fundingTime"]
        mark = finite(r["markPrice"])
        t = stamp - stamp % HOUR
        if type(stamp) is not int or stamp - t >= 1000 or r["symbol"] != symbol or t in payments or mark <= 0:
            raise ValueError("unsupported settlement")
        payments[t] = finite(mark * finite(r["fundingRate"]))
    if sorted(payments) != list(range(start, end + 1, 8 * HOUR)):
        raise ValueError("incomplete settlement calendar")
    return prices, payments


def observe(a, prices, payments, hours, delay, stress):
    t, side = a["time"], a["side"]
    if (
        type(t) is not int
        or t <= 0
        or type(side) is not int
        or side not in (-1, 1)
        or not a["owner"]
        or a["owner"] == "unattributed"
        or hours not in (4, 24, 72)
        or delay not in (0, 1)
    ):
        raise ValueError("invalid entry")
    opening = (t // HOUR + 1 + delay) * HOUR
    end = opening + hours * HOUR
    if opening not in prices or end not in prices:
        raise ValueError("immature observation")
    a0, a1 = prices[opening], prices[end]
    gross = side * 10000 * (a1 / a0 - 1)
    cost = (20 if stress else 10) * (1 + a1 / a0)

    def funding(direction):
        charges = (-direction * amount for stamp, amount in payments.items() if opening < stamp <= end)
        return 10000 * sum(v + int(stress) * min(v, 0) for v in charges) / a0

    f, b = funding(side), funding(-side)
    return dict(
        symbol=a["symbol"],
        owner=a["owner"],
        day=t // (24 * HOUR),
        gross=gross,
        cost=cost,
        original_funding=f,
        inverse_funding=b,
        original=gross + f - cost,
        inverse=-gross + b - cost,
    )


def summarize(rows, side):
    def groups(key):
        result = defaultdict(list)
        for row in rows:
            result[row[key]].append(row[side])
        return result

    def without(key):
        items = groups(key)
        if len(items) < 2:
            return None
        return min(fmean(r[side] for r in rows if r[key] != k) for k in items)

    mean = fmean(r[side] for r in rows)
    date_mean = fmean(fmean(v) for v in groups("day").values())
    drop_date, drop_market = without("day"), without("symbol")
    return dict(
        mean=mean,
        date_mean=date_mean,
        worst_date_removed=drop_date,
        worst_market_removed=drop_market,
        winners=sum(r[side] > 0 for r in rows),
        funding=fmean(r.get(side + "_funding", 0) for r in rows),
        robust=all(v is not None and v > 0 for v in (mean, date_mean, drop_date, drop_market)),
    )


def compare(signals, root, start, end):
    obs = [r for r in signals if r["owner"] not in GATES]
    if not obs or len(set((r["time"], r["symbol"]) for r in obs)) != len(obs):
        raise ValueError("duplicate or missing entries")
    prices = {}
    for s in sorted({r["symbol"] for r in obs}):
        if not s.isalnum() or not s.endswith("USDT"):
            raise ValueError("invalid contract")
        prices[s] = validate(
            s,
            *[json.loads((root / f"{s}-{name}.json").read_text()) for name in ("klines", "fundingRate")],
            start,
            end,
        )
    counts = Counter(t["owner"] for t in obs)
    if "portfolio" in counts:
        raise ValueError("reserved owner")
    output = {}
    for owner in ["portfolio", *sorted(counts)]:
        cohort = obs if owner == "portfolio" else [x for x in obs if x["owner"] == owner]
        cases = []
        for stress in (False, True):
            for delay in (0, 1):
                for hours in (4, 24, 72):
                    rows = [observe(t, *prices[t["symbol"]], hours, delay, stress) for t in cohort]
                    cases.append(
                        dict(
                            stress=stress,
                            delay=delay,
                            hours=hours,
                            original=summarize(rows, "original"),
                            inverse=summarize(rows, "inverse"),
                            gross=fmean(t["gross"] for t in rows),
                            cost=fmean(t["cost"] for t in rows),
                        )
                    )
        output[owner] = dict(
            observations=len(cohort),
            markets=len({r["symbol"] for r in cohort}),
            dates=len({r["time"] // (24 * HOUR) for r in cohort}),
            cases=cases,
            screen={
                side: all(c[side]["robust"] for c in cases if c["stress"]) for side in ("original", "inverse")
            },
        )
    return dict(entries_authorized=False, excluded=len(signals) - len(obs), groups=output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("signals", type=Path)
    cli.add_argument("public_history", type=Path)
    cli.add_argument("start", type=int)
    cli.add_argument("end", type=int)
    cli.add_argument("report", type=Path)
    cfg = cli.parse_args()
    result = compare(json.loads(cfg.signals.read_text()), cfg.public_history, cfg.start, cfg.end)
    with cfg.report.open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False)
