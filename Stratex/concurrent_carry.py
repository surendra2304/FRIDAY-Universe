"""Fully funded spot and perpetual carry research. No order or account access."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from family_screen import DEV, HOLD, REPLICA, load_data
from funding_pool import FUT, spot_year
from lot_replay import eligible, number, rules

HERE = Path(__file__).parent
SPOT = json.loads((HERE / "concurrent_spot.json").read_text())["symbols"]
POLICIES = ("funding", "basis", "persistence", "passive")


def frame(root, s):
    d = load_data(root, s)
    pin = (
        "carry_spot"
        if s in ("BTCUSDT", "ETHUSDT", "SOLUSDT")
        else "carry_replication"
        if s in DEV
        else "carry_panel_spot"
    )
    files = json.loads((HERE / (pin + ".json")).read_text())[s]["spot"]
    t = pd.DatetimeIndex(d.timestamp)
    spot = pd.concat(
        [
            spot_year(root / "spot", {k: v for k, v in files.items() if f"-{year}-" in k}, t[t.year == year], s)
            for year in (2024, 2025, 2026)
        ],
        ignore_index=True,
    )
    d["spot_low"], d["spot_high"] = spot.low.to_numpy(), spot.high.to_numpy()
    for key in ("open", "close"):
        if "spot_" + key in d and not np.array_equal(d["spot_" + key], spot[key]):
            raise ValueError("spot join mismatch")
        d["spot_" + key] = spot[key].to_numpy()
    if "mark_high" not in d:
        from carry_stress import prices

        file = "family_holdout.json" if s in HOLD else "family_replica.json"
        entries = json.loads((HERE / file).read_text())[s]["markPriceKlines"]
        d["mark_high"] = prices(root / "markPriceKlines", entries, t).high.to_numpy()
    return d


def forecast(rate, i, premium, *, small=False, reserve=None):
    if i < 181 or i > len(rate) or not np.isfinite(premium):
        raise ValueError("invalid forecast window")
    past = rate[i - 181 : i - 1]
    if not np.isfinite(past).all():
        raise ValueError("invalid payment")
    adverse = past + np.minimum(past, 0.0)
    monthly = float(adverse.sum()) * 2
    week = float(adverse[-42:].sum())
    basis = max(-0.003, min(0.003, premium))
    scores = dict(
        funding=monthly,
        basis=monthly + basis,
        persistence=min(monthly, week * 60 / 7) + basis,
        week=week,
        passive=0.0,
    )

    if small:
        scores["weekly"] = float(adverse[-168:].reshape(4, 42).sum(axis=1).min()) * 60 / 7
        scores["premium"] = scores["persistence"] if premium >= 0.002 else 0.0
    if reserve is not None:
        scores["reserved"] = reserve(past.copy())
    return scores


def amount(s, spot, future, *, cap=175, catalog=None):
    f = rules(FUT[s] if catalog is None else catalog[s]["perp"])
    info = SPOT[s] if catalog is None else catalog[s]["spot"]
    spec = {r["filterType"]: r for r in info["filters"]}
    if info["status"] != "TRADING" or len(spec) != 3:
        raise ValueError("spot unavailable")
    a, b = number(spot), number(future)
    lot, market, notional = (spec[k] for k in ("LOT_SIZE", "MARKET_LOT_SIZE", "NOTIONAL"))
    increments = [f["step"], number(lot["stepSize"])]
    market_step = Decimal(market["stepSize"])
    if market_step < 0:
        raise ValueError("invalid step")
    if market_step:
        increments.append(market_step)
    unit = max(increments)
    if any(unit % k for k in increments):
        raise ValueError("incompatible steps")
    units = (Decimal(cap) / max(a, b) // unit) * unit
    if not eligible(f, units, b):
        return 0.0
    if not all(Decimal(r["minQty"]) <= units <= number(r["maxQty"]) for r in (lot, market)):
        return 0.0
    if not number(notional["minNotional"]) <= units * a <= number(notional["maxNotional"]):
        return 0.0
    return float(units)


def policies(small):
    return (*POLICIES[:-1], "weekly", "premium", "passive") if small else POLICIES


def funding_exit(scores, cost_aware):
    if cost_aware:
        # "funding" is twice the stressed 30-day total, preserving its sign.
        return scores["week"] <= -0.0033 or scores["funding"] <= 0
    return scores["week"] <= 0


def replay(
    frames, policy, stress, delay, *, source=None, small=False, cost_aware=False, catalog=None, entry_gate=None,
    reserve=None,
):
    if cost_aware and not small:
        raise ValueError("cost-aware exits require the smaller book")
    slots, budget, cap = (8, 550, 75) if small else (6, 700, 175)
    extra = ("reserved",) if small and reserve is not None else ()
    if policy not in (*policies(small), *extra) or delay not in (0, 1):
        raise ValueError("unknown simulation")
    times = pd.DatetimeIndex(next(iter(frames.values())).timestamp)
    if len(times) < 190 or not times.equals(pd.date_range(times[0], periods=len(times), freq="4h", tz="UTC")):
        raise ValueError("unaligned timeline")
    bars = {}
    rates = {}
    for s, d in frames.items():
        cols = [
            "spot_open",
            "spot_high",
            "spot_low",
            "spot_close",
            "open",
            "close",
            "high",
            "low",
            "mark_open",
            "mark_high",
        ]
        values = d[cols].to_numpy()
        if (
            not times.equals(pd.DatetimeIndex(d.timestamp))
            or not np.isfinite(values).all()
            or values.min() <= 0
            or (d.mark_open > d.mark_high).any()
            or not np.isfinite(d.funding_per_unit).all()
        ):
            raise ValueError("invalid frame")
        for p in ("", "spot_"):
            if (d[p + "low"] > d[[p + "open", p + "close"]].min(axis=1)).any() or (
                d[p + "high"] < d[[p + "open", p + "close"]].max(axis=1)
            ).any():
                raise ValueError("inverted bar")
        bars[s] = list(d[cols + ["funding_per_unit"]].itertuples(index=False))
        rates[s] = (d.funding_per_unit / d.mark_open).to_numpy()
    slip = 0.0009 if stress else 0.0002
    sc, fc = 0.001 + slip, 0.0005 + slip
    cash = peak = prior = day_start = year_start = 5000.0
    current_day = current_year = halt = None
    annual = {}
    worst = daily = 0.0
    held = {}
    trades = []
    refined = []
    max_active = 0
    passive_started = False
    for j, t in enumerate(times):
        if current_day != t.date():
            current_day, day_start = t.date(), prior
        if current_year != t.year:
            current_year, year_start = t.year, prior
        i = j - delay
        decision = i >= 181 and times[i].hour == 0
        scores = {}
        for s in frames if decision else ():
            last = bars[s][i - 2]
            premium = last.close / last.spot_close - 1
            scores[s] = forecast(rates[s], i, premium, small=small, reserve=reserve)
        departed = set()
        final = j == len(times) - 1
        for s, h in list(held.items()):
            bar = bars[s][j]
            pay = h["units"] * bar.funding_per_unit
            h["funding"] += pay + int(stress) * min(0.0, pay)
            reason = halt or ("end" if final else "collateral" if h["unwind"] else "")
            if decision and policy != "passive" and not reason:
                if bars[s][i - 2].close / bars[s][i - 2].spot_close <= 0.996:
                    reason = "discount"
                elif j - h["start"] >= 42 and funding_exit(scores[s], cost_aware):
                    reason = "funding"
            if not reason:
                continue
            check_buffer(bar.mark_open, h, fc, budget=budget)
            q = h["units"]
            costs = h["opening"] + q * (sc * bar.spot_open + fc * bar.open)
            basis = q * (bar.spot_open - h["spot"] + h["future"] - bar.open)
            net = basis + h["funding"] - costs
            cash += net
            trades.append(dict(**h, end=j, symbol=s, costs=costs, basis=basis, net=net, reason=reason))
            del held[s]
            departed.add(s)
        if decision and not final and not halt and (policy != "passive" or not passive_started):
            for s in sorted(scores, key=lambda s: (-scores[s][policy], s)):
                if len(held) >= slots or cash < budget * (len(held) + 1):
                    break
                if s in held or s in departed:
                    continue
                if policy != "passive" and (scores[s][policy] <= 0.0066 or scores[s]["week"] <= 0):
                    continue
                if entry_gate is not None and not entry_gate(bars[s][i - 181 : i - 1]):
                    continue
                bar = bars[s][j]
                q = amount(s, bar.spot_open, bar.open, cap=cap, catalog=catalog)
                if not q:
                    continue
                held[s] = dict(
                    units=q,
                    spot=bar.spot_open,
                    future=bar.open,
                    start=j,
                    funding=0.0,
                    opening=q * (bar.spot_open * sc + bar.open * fc),
                    unwind=False,
                )
            passive_started = True
        max_active = max(max_active, len(held))
        hi = lo = close = opened = cash
        for s, h in held.items():
            bar = bars[s][j]
            check_buffer(bar.mark_high, h, fc, budget=budget)
            h["unwind"] = bar.mark_high >= 2 * h["future"]

            def liquidation(spot, future):
                return (
                    h["units"] * (spot * (1 - sc) - h["spot"] + h["future"] - future * (1 + fc))
                    + h["funding"]
                    - h["opening"]
                )

            opened += liquidation(bar.spot_open, bar.open)
            hi += liquidation(bar.spot_high, bar.low)
            lo += liquidation(bar.spot_low, bar.high)
            close += liquidation(bar.spot_close, bar.close)
        if (
            source is not None
            and held
            and (hi - lo >= 200 or lo <= 0.97 * day_start or lo <= 0.95 * max(peak, hi))
        ):
            from concurrent_minutes import bounds

            old_high, old_low = hi, lo
            stamp = t.value // 10**6
            hi, lo = bounds(cash, held, stamp, {s: bars[s][j] for s in held}, sc, fc, source)
            if (
                hi > old_high + 1e-7
                or lo < old_low - 1e-7
                or lo > min(close, opened) + 1e-7
                or hi < max(close, opened) - 1e-7
            ):
                raise ValueError("invalid refinement")
            refined.append(dict(bar=j, markets=sorted(held), before=old_high - old_low, after=hi - lo))
        peak = max(peak, hi, opened, close)
        worst = max(worst, 100 * (peak - lo) / peak)
        daily = max(daily, 100 * (day_start - lo) / day_start)
        if not halt:
            if lo <= 0.97 * day_start:
                halt = "daily"
            elif lo <= 0.95 * peak:
                halt = "drawdown"
        prior = close
        annual[str(current_year)] = close - year_start
        if halt and not held:
            break
    nets = [r["net"] for r in trades]
    loss = -sum(v for v in nets if v < 0)
    if held or abs(5000 + sum(nets) - cash) > 1e-7 or abs(sum(annual.values()) - sum(nets)) > 1e-7:
        raise ValueError("cash mismatch")
    return dict(
        **({"refined": refined} if source is not None else {}),
        count=len(trades),
        net=sum(nets),
        annual=annual,
        peak_active=max_active,
        pf=sum(v for v in nets if v > 0) / loss if loss else None,
        halt=halt,
        drawdown=worst,
        daily=daily,
        excluding_top_two=sum(sorted(nets)[:-2]),
        **{k: sum(r[k] for r in trades) for k in ("costs", "funding", "basis")},
    ), trades


def check_buffer(mark, h, fc, *, budget=700):
    available = budget - h["units"] * h["spot"] - h["opening"] + h["funding"]
    if available + h["units"] * (h["future"] - mark * (1.01 + fc)) <= 0:
        raise ValueError("margin breach")


def verdict(result, control):
    return (
        not result["halt"]
        and not control["halt"]
        and result["count"] >= 100
        and result["net"] > max(0, control["net"])
        and result["excluding_top_two"] > 0
        and (result["pf"] or 0) >= 1.2
        and result["drawdown"] < 5
        and result["daily"] < 3
        and set(result["annual"]) == {"2024", "2025", "2026"}
        and min(result["annual"].values()) > 0
    )


def study(root, *, source=None, small=False):
    results = {}
    ledger = []
    for name, universe in (("development", DEV | HOLD), ("replication", REPLICA)):
        frames = {s: frame(root, s) for s in sorted(universe)}
        panel = results[name] = {}
        for policy in policies(small):
            panel[policy] = {}
            for stress, label in ((False, "base"), (True, "stress")):
                for delay in (0, 1):
                    key = label + str(delay)
                    try:
                        stats, entries = replay(frames, policy, stress, delay, source=source, small=small)
                    except ValueError as exc:
                        if str(exc) != "margin breach":
                            raise
                        stats, entries = {"halt": "margin"}, []
                    panel[policy][key] = stats
                    ledger.extend(dict(group=name, rule=policy, case=key, **row) for row in entries)
    passed = {
        p: all(
            verdict(panel[p][k], panel["passive"][k]) for panel in results.values() for k in ("stress0", "stress1")
        )
        for p in policies(small)[:-1]
    }
    return dict(screen=passed, orders=0, results=results), ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    report, events = study(args.root)
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    args.out.with_suffix(".jsonl").write_text("".join(json.dumps(e, allow_nan=False) + "\n" for e in events))
