"""Matched public perpetual hedges on separate collateral balances, historical only."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from carry_stress import prices
from concurrent_carry import DEV, HOLD, REPLICA, FUT, frame
from lot_replay import eligible, number, rules
from perpetual_source import divergence, NAMES, START, END, BAR

HERE = Path(__file__).parent
LENGTH = 168


def checked(rows):
    if len(rows) != (END - START) // BAR or any(int(r[0]) != START + i * BAR for i, r in enumerate(rows)):
        raise ValueError("missing candle or clock discrepancy")
    a = np.array([r[1:5] for r in rows], float)
    o, h, l, c = a.T
    if (
        not np.isfinite(a).all()
        or min(l) <= 0
        or (h < np.maximum(o, c)).any()
        or (l > np.minimum(o, c)).any()
    ):
        raise ValueError("price error")
    return a


def load(prior, root):
    pins = json.loads((HERE / "perpetual_files.json").read_text())
    if sorted(pins) != NAMES:
        raise ValueError("changed list")
    market = {}
    rates = {}
    limits = {}
    missing = {}
    for s in NAMES:
        raw = gzip.decompress((root / (s + ".gz")).read_bytes())
        if hashlib.sha256(raw).hexdigest() != pins[s]:
            raise ValueError("changed market")
        obj = json.loads(raw)
        diff = divergence(s, obj["rates"])
        if diff:
            missing[s] = diff
            continue
        a = frame(prior, s)
        info = obj["info"]
        if (
            info["symbol"] != s
            or info["contractType"] != "LinearPerpetual"
            or info["status"] != "Trading"
            or info["baseCoin"] + "USDT" != s
            or info["quoteCoin"] != "USDT"
            or info["settleCoin"] != "USDT"
        ):
            raise ValueError("unmatched contracts")
        limits[s] = rules(FUT[s]), info["lotSizeFilter"]
        if not np.array_equal(a.open_time.to_numpy(), np.arange(START, END, BAR)):
            raise ValueError("wrong history")
        b = checked(obj["kline"])
        marks = checked(obj["mark-price-kline"])
        f = np.zeros(len(a))
        f[::2] = [float(r["fundingRate"]) for r in obj["rates"]]
        rates[s] = np.vstack([(a.funding_per_unit / a.mark_open).to_numpy(), f])
        if not np.isfinite(rates[s]).all() or abs(rates[s]).max() >= 1:
            raise ValueError("invalid transfer")
        data = a[["open", "high", "low", "close", "funding_per_unit"]].to_numpy(copy=True)
        # Check both trade and mark extremes on both venues.
        (entry,) = [
            m[s]
            for stem in ("family_holdout", "family_replica", "funding_replay", "carry_replication")
            for m in [json.loads((HERE / (stem + ".json")).read_text())]
            if s in m
        ]
        if s in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
            for year in (2024, 2025):
                entry["markPriceKlines"].update(
                    json.loads((HERE / f"compression_{year}.json").read_text())[s]["markPriceKlines"]
                )
        first = prices(prior / "markPriceKlines", entry["markPriceKlines"], a.timestamp)
        if not np.array_equal(first.open, a.mark_open) or not np.array_equal(first.high, a.mark_high):
            raise ValueError("mark grid changed")
        data[:, 2] = np.minimum(data[:, 2], first.low)
        data[:, 1] = np.maximum(data[:, 1], a.mark_high)
        b[:, 1] = np.maximum(b[:, 1], marks[:, 1])
        b[:, 2] = np.minimum(b[:, 2], marks[:, 2])
        market[s] = np.stack([data, np.column_stack((b, f * marks[:, 0]))])
    return market, rates, limits, missing


def forecast(rates, i, a, b):
    if not 85 <= i <= rates.shape[1] or min(a, b) <= 0:
        raise ValueError("decision window")
    w = rates[0, i - 85 : i - 1] - rates[1, i - 85 : i - 1]
    if not np.isfinite(w).all():
        raise ValueError("invalid forecast")
    net = math.fsum(w)
    side = -1 if net > 0 else 1
    if not net or -side * math.fsum(w[-42:]) <= 0:
        return None
    premium = (a / b if side == -1 else b / a) - 1
    return 2 * abs(net) + max(-0.003, min(0.003, premium)), side


def amount(limits, a, b):
    left, right = limits
    step = number(right["qtyStep"])
    scale = 10 ** max(0, -step.as_tuple().exponent, -left["step"].as_tuple().exponent)
    common = Decimal(math.lcm(int(step * scale), int(left["step"] * scale))) / scale
    q = Decimal(125) / max(number(a), number(b)) // common * common
    if not eligible(left, q, a) or not number(right["minOrderQty"]) <= q <= number(right["maxMktOrderQty"]):
        return 0.0
    if q * number(b) < number(right["minNotionalValue"]) or q % step:
        return 0.0
    return float(q)


def plan(panel, rates, limits, lag):
    n = next(iter(panel.values())).shape[1]
    locks = {}
    out = {}
    for i in range(90, n - LENGTH - lag, 6):
        j = i + lag
        locks = {s: t for s, t in locks.items() if t >= j}
        if len(locks) >= 4:
            continue
        ranked = []
        for s, d in panel.items():
            if s in locks:
                continue
            result = forecast(rates[s], i, *d[:, i - 2, 3])
            if result is not None and result[0] > 0.006:
                ranked.append((-result[0], s, result[1]))
        if not ranked:
            continue
        _, s, direction = min(ranked)
        q = amount(limits[s], *panel[s][:, j, 0])
        if q:
            out[j] = (s, direction * q)
            locks[s] = j + LENGTH
    return out


def simulate(panel, orders, stress, flip):
    cash = np.array([2500.0, 2500.0])
    peak = previous = year_start = daily_start = 5000.0
    active = {}
    rows = []
    annual = {}
    year = None
    dd = daily = 0.0
    halt = None
    fee = 0.0015 if stress else 0.001
    size = next(iter(panel.values())).shape[1]
    if any(x.shape != (2, size, 5) for x in panel.values()):
        raise ValueError("shape")
    for i in range(size):
        y = str(datetime.fromtimestamp((START + i * BAR) / 1000, timezone.utc).year)
        if y != year:
            year, year_start = y, previous
        if i % 6 == 0:
            daily_start = previous
        if not halt and i in orders:
            s, q = orders[i]
            if s in active or len(active) >= 4 or q == 0:
                raise ValueError("plan")
            if min(cash) < 500 * (len(active) + 1):
                halt = "cash"
            else:
                a = panel[s][:, i, 0]
                if max(a) * abs(q) > 125.000001:
                    raise ValueError("size")
                active[s] = dict(
                    q=np.array([q, -q]) * (-1 if flip else 1), entry=a, start=i, pay=np.zeros(2), cut=False
                )
        bounds = np.zeros((3, 2))
        margin = False
        for s, h in list(active.items()):
            q = h["q"]
            entry = h["entry"]
            b = panel[s][:, i, :]
            if i > h["start"]:
                pay = -q * b[:, 4]
                h["pay"] += pay + (0.25 * np.minimum(pay, 0.0) if stress else 0)

            def proceeds(px):
                return q * (px - entry) + h["pay"] - fee * abs(q) * (entry + px)

            if halt or h["cut"] or i - h["start"] == LENGTH:
                fill = b[:, 0]
                legs = proceeds(fill)
                cash += legs
                margin |= bool(np.any(500 + legs <= 0.01 * abs(q) * fill))
                rates = panel[s][:, h["start"] + 1 : i + 1, 4]
                independent = []
                for j in (0, 1):
                    transfers = [-q[j] * x for x in rates[j]]
                    funding = math.fsum(min(v, 1.25 * v) if stress else v for v in transfers)
                    independent.append(
                        funding + q[j] * (fill[j] - entry[j]) - fee * abs(q[j]) * (entry[j] + fill[j])
                    )
                if not np.allclose(legs, independent, atol=1e-9, rtol=0):
                    raise ValueError("cash reconciliation")
                rows.append(
                    dict(
                        symbol=s,
                        start=h["start"],
                        end=i,
                        qty=float(q[0]),
                        legs=legs.tolist(),
                        funding=float(sum(h["pay"])),
                        fees=float(fee * abs(q) @ (entry + fill)),
                        net=float(sum(legs)),
                        reason=halt or ("cut" if h["cut"] else "time"),
                    )
                )
                del active[s]
                continue
            bad = np.where(q > 0, b[:, 2], b[:, 1])
            low = proceeds(bad)
            close = proceeds(b[:, 3])
            bounds += np.stack([low, proceeds(np.where(q > 0, b[:, 1], b[:, 2])), close])
            margin |= bool(np.any(500 + low <= 0.01 * abs(q) * bad))
            h["cut"] = bool(min(close) <= -50)
        low, high, previous = (float(sum(cash) + sum(z)) for z in bounds)
        annual[y] = previous - year_start
        peak = max(peak, high)
        dd = max(dd, 100 * (1 - low / peak))
        daily = max(daily, 100 * (1 - low / daily_start))
        if not halt:
            if margin:
                halt = "margin"
            elif low <= 0.97 * daily_start:
                halt = "daily"
            elif low <= 0.95 * peak:
                halt = "drawdown"
        if halt and not active:
            break
    nets = sorted(r["net"] for r in rows)
    total = math.fsum(nets)
    if (
        active
        or abs(total - sum(annual.values())) > 1e-7
        or any(abs(sum(r["legs"][j] for r in rows) + 2500 - cash[j]) > 1e-7 for j in (0, 1))
    ):
        raise ValueError("inventory or cash delta")
    loss = -sum(x for x in nets if x < 0)
    return dict(
        count=len(nets),
        net=total,
        annual=annual,
        pf=sum(x for x in nets if x > 0) / loss if loss else None,
        balances=cash.tolist(),
        halt=halt,
        dd=dd,
        daily=daily,
        without_two=sum(nets[:-2]),
        without_market=min(sum(r["net"] for r in rows if r["symbol"] != s) for s in panel),
        funding=sum(r["funding"] for r in rows),
        fees=sum(r["fees"] for r in rows),
    ), rows


def run(prior, root):
    data, rates, limits, missing = load(prior, root)
    results = {}
    ledgers = []
    for group, syms in [("development", DEV | HOLD), ("replication", REPLICA)]:
        panel = {s: data[s] for s in sorted(syms) if s in data}
        results[group] = dict(names=sorted(panel), cases={})
        if not panel:
            continue
        for delay in (0, 1):
            plan_rows = plan(panel, rates, limits, delay)
            for stress in (False, True):
                key = ("stress" if stress else "base") + str(delay)
                a, left = simulate(panel, plan_rows, stress, False)
                b, right = simulate(panel, plan_rows, stress, True)
                passed = (
                    len(panel) >= 6
                    and not a["halt"]
                    and not b["halt"]
                    and a["net"] > max(0, b["net"])
                    and a["count"] >= 100
                    and (a["pf"] is None or a["pf"] >= 1.2)
                    and min(a["without_two"], a["without_market"], *a["annual"].values()) > 0
                    and a["dd"] < 5
                    and a["daily"] < 3
                )
                results[group]["cases"][key] = dict(candidate=a, reverse=b, passed=passed)
                for label, rows in [("candidate", left), ("reverse", right)]:
                    ledgers.extend(dict(group=group, case=key, rule=label, **x) for x in rows)
    qualified = all(
        len(r["cases"]) == 4 and all(v["passed"] for v in r["cases"].values()) for r in results.values()
    )
    return dict(orders=0, qualified=qualified, missing=missing, groups=results), ledgers


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("prior", "root", "ledger"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    result, rows = run(args.prior, args.root)
    with args.ledger.open("x") as f:
        for x in rows:
            print(json.dumps(x, allow_nan=False), file=f)
    print(json.dumps(result, allow_nan=False, indent=2))
