"""Cross-sectional participation filter with allocated and reconciled cash."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
import math
from pathlib import Path
import numpy as np
from carry_stress import prices
from funding_pressure import Risk
from mark_trigger import step
from lot_replay import rules, eligible
from reserved_funding import market_data
from perpetual_source import START, BAR

HERE = Path(__file__).parent
HOLD = 42


def measure(a, i):
    # Columns are close, high, low. Candle i-1 is deliberately unavailable.
    k = i - 2
    if k < 168 or k >= len(a):
        raise ValueError("history")
    days = a[k - 83 : k + 1].reshape(14, 6, 3)
    prior = a[k - 84 : k : 6, 0]
    tr = np.maximum(days[:, :, 1].max(axis=1), prior) - np.minimum(days[:, :, 2].min(axis=1), prior)
    return float(a[k, 0] / a[k - 168, 0] - 1), float(a[k, 0] / a[k - 42, 0] - 1), float(tr.mean())


def pick(cross, occupied, breadth):
    positive = sum(x[0] > 0 for x in cross.values())
    negative = sum(x[0] < 0 for x in cross.values())
    choices = []
    for s, (r, week, atr, c) in cross.items():
        if s in occupied or atr <= 0 or r * week <= 0:
            continue
        good, bad = (positive, negative) if r > 0 else (negative, positive)
        if breadth and (good * 3 < len(cross) * 2 or good < 2 * bad):
            continue
        choices.append((-abs(r) * c / atr, s, 1 if r > 0 else -1, atr))
    return min(choices)[1:] if choices else None


def inputs(prior, external):
    frames, meta, _ = market_data(prior, external)
    files = {}
    for stem in (
        "family_holdout",
        "family_replica",
        "funding_replay",
        "carry_replication",
        "compression_2024",
        "compression_2025",
        "carry_external_files",
    ):
        for s, m in json.loads((HERE / f"{stem}.json").read_text()).items():
            files.setdefault(s, {}).update(m["markPriceKlines"])
    transfer = set(json.loads((HERE / "carry_external_files.json").read_text()))
    data = {}
    for s, a in frames.items():
        root = external if s in transfer else prior
        mark = prices(root / "markPriceKlines", files[s], a.timestamp)
        if not np.array_equal(a.mark_open, mark.open) or not np.array_equal(a.mark_high, mark.high):
            raise ValueError("misaligned marks")
        b = a[["open", "high", "low", "close", "funding_per_unit"]].rename(
            columns=dict(funding_per_unit="funding")
        )
        data[s] = dict(
            a=a[["close", "high", "low"]].to_numpy(),
            bars=list(b.itertuples(index=False)),
            marks=list(mark[["open", "high", "low", "close"]].itertuples(index=False)),
            spec=rules(meta[s]["perp"]),
        )
    from concurrent_carry import DEV, HOLD as OLD, REPLICA

    return data, dict(development=sorted(DEV | OLD), replication=sorted(REPLICA), external=sorted(transfer))


def plan(panel, lag, breadth):
    n = len(next(iter(panel.values()))["bars"])
    locked = {}
    orders = {}
    for i in range(174, n - HOLD - lag, 6):
        t = i + lag
        locked = {s: k for s, k in locked.items() if k >= t}
        if len(locked) >= 4:
            continue
        obs = {s: (*measure(p["a"], i), p["a"][i - 2, 0]) for s, p in panel.items()}
        chosen = pick(obs, locked, breadth)
        if not chosen:
            continue
        s, sign, atr = chosen
        width = 1.5 * atr
        price = panel[s]["bars"][t].open
        if 2 * width >= price:
            continue
        spec = panel[s]["spec"]
        size = min(125 / price, 5 / (width + 0.002 * price + 0.008 * (price + width)))
        q = Decimal(str(size)) // spec["step"] * spec["step"]
        if eligible(spec, q, price):
            orders[t] = dict(sym=s, qty=sign * float(q), entry=price, dist=width)
            locked[s] = t + HOLD
    return orders


def run(panel, orders, stress, reverse, *, mixed=False, begin=START):
    n = len(next(iter(panel.values()))["bars"])
    risk = Risk()
    rows = []
    held = {}
    cash = base = 5000.0
    year = None
    annual = {}
    for i in range(n):
        instant = datetime.fromtimestamp((begin + i * BAR) / 1000, timezone.utc)
        if instant.year != year:
            year, base = instant.year, risk.previous
        if i in orders:
            o = orders[i]
            s = o["sym"]
            if s in held or len(held) >= 4:
                raise ValueError("overlap")
            held[s] = dict(o, qty=o["qty"] * (-1 if reverse else 1), funding=0.0, start=i)
        worst = best = close = cash
        valuations = {}
        for s, p in held.items():
            age = i - p["start"]
            if age > HOLD:
                raise ValueError("late exit")
            # The shared trigger engine uses the value eight as its time
            # sentinel and only distinguishes entry from later bars.
            tag = 8 if age == HOLD else int(age > 0)
            a, b, row = step(
                p,
                tag,
                panel[s]["bars"][i],
                panel[s]["marks"][i],
                stress,
                False,
                exit_bps=20 if mixed else (80 if stress else 10),
                target_bps=80 if mixed else None,
            )
            worst += a
            best += b
            close += row["net"]
            valuations[s] = row
        halt = risk.update(instant.date(), close, best, worst)
        annual[str(year)] = close - base
        for s, row in valuations.items():
            if not row["reason"] and not halt:
                continue
            p = held.pop(s)
            pay = [-p["qty"] * r.funding for r in panel[s]["bars"][p["start"] + 1 : i + 1]]
            expected = math.fsum(min(y, 2 * y) if stress else y for y in pay)
            if (
                abs(expected - p["funding"]) > 1e-9
                or abs(row["net"] - row["gross"] + row["cost"] - expected) > 1e-9
            ):
                raise ValueError("cash discrepancy")
            row["reason"] = row["reason"] or "halt"
            rows.append(dict(**p, end=i, **row))
            cash += row["net"]
        if halt:
            break
    if held or abs(cash - 5000 - sum(annual.values())) > 1e-7 or abs(cash - risk.previous) > 1e-7:
        raise ValueError("year or inventory mismatch")
    gain = sum(max(x["net"], 0) for x in rows)
    loss = -sum(min(x["net"], 0) for x in rows)
    return dict(
        count=len(rows),
        net=gain - loss,
        pf=gain / loss if loss else None,
        dd=risk.dd,
        daily=risk.worst_day,
        halt=risk.halt,
        annual=annual,
        minus_two=sum(sorted(x["net"] for x in rows)[:-2]),
        without_one=min(sum(x["net"] for x in rows if x["sym"] != s) for s in panel),
        **{k: sum(r[k] for r in rows) for k in ("gross", "funding", "cost")},
    ), rows


def study(data, groups):
    results = {}
    ledgers = []
    for name, syms in groups.items():
        panel = {s: data[s] for s in syms}
        cases = results[name] = {}
        for lag in (0, 1):
            orders = plan(panel, lag, True)
            control = plan(panel, lag, False)
            for stress in (False, True):
                key = ("stress" if stress else "base") + str(lag)
                cases[key] = book = {}
                for label in ("continuation", "fade", "unfiltered"):
                    stats, rows = run(
                        panel, control if label == "unfiltered" else orders, stress, label == "fade"
                    )
                    book[label] = stats
                    ledgers.extend(dict(group=name, case=key, rule=label, **r) for r in rows)
                a, b, c = book.values()
                book["passed"] = bool(
                    not any(x["halt"] for x in (a, b, c))
                    and a["count"] >= 100
                    and (a["pf"] is None or a["pf"] >= 1.2)
                    and a["net"] > max(0, b["net"], c["net"])
                    and min(a["minus_two"], a["without_one"], *a["annual"].values()) > 0
                    and a["dd"] < 5
                    and a["daily"] < 3
                )
    return dict(
        orders=0, qualified=all(x["passed"] for v in results.values() for x in v.values()), groups=results
    ), ledgers


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("prior", "external", "ledger"):
        cli.add_argument(key, type=Path)
    args = cli.parse_args()
    result, rows = study(*inputs(args.prior, args.external))
    with args.ledger.open("x") as f:
        for r in rows:
            print(json.dumps(r, allow_nan=False), file=f)
    print(json.dumps(result, indent=2, allow_nan=False))
