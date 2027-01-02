"""Matched mark/last-price triggers and quiet-window breakout research."""

import argparse
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path

from crowded_trend import (
    HOLD,
    RULE,
    evaluate,
    schedule,
    dataset,
    load,
    HERE,
    eligible,
    directions,
    one,
    frame,
    FOUR,
)
from mark_source import parse, ENDS


def breakout(m, traded):
    if len(m) < 22:
        return None
    prior = m[-22:-7]
    atr = sum(max(b.high, a.close) - min(b.low, a.close) for a, b in zip(prior, prior[1:])) / 14
    hi = max(x.high for x in m[-7:-1])
    lo = min(x.low for x in m[-7:-1])
    c = m[-1].close
    if atr <= 0 or hi - lo > 2 * atr or abs(traded - c) > 0.002 * c:
        return None
    if min(c, traded) > hi:
        return (c - hi) / atr, 1, atr
    if max(c, traded) < lo:
        return (lo - c) / atr, -1, atr
    return None


def plan(panel, lag):
    locks = {}
    orders = {}
    for i in range(336 - HOLD - 2 - lag):
        t = i + 2 + lag
        locks = {s: k for s, k in locks.items() if k >= t}
        if len(locks) >= 6:
            continue
        viable = []
        for s, data in panel.items():
            if s in locks:
                continue
            choice = breakout(data["marks"][i : i + 22], data["bars"][i].close)
            if choice:
                rank, direction, atr = choice
                viable.append((-rank, s, direction, 2 * atr))
        if not viable:
            continue
        _, s, direction, width = min(viable)
        p = panel[s]
        price = p["bars"][t].open
        if not 0 < 2 * width < price:
            continue
        spec = p["spec"]
        size = min(125 / price, 5 / (width + 0.002 * (2 * price + width)))
        qty = Decimal(str(size)) // spec["step"] * spec["step"]
        if eligible(spec, qty, price):
            orders[t] = dict(sym=s, qty=direction * float(qty), entry=price, dist=width)
            locks[s] = t + HOLD
    return orders


def step(pos, age, b, m, stress, adverse, *, exit_bps=None, target_bps=None):
    q, e, width = pos["qty"], pos["entry"], pos["dist"]
    sign = 1 if q > 0 else -1
    if age:
        payment = -q * b.funding
        pos["funding"] += min(payment, 2 * payment) if stress else payment
    stop = e - sign * width
    target = e + sign * 2 * width
    worse = min if q > 0 else max
    bad, good = (m.low, m.high) if q > 0 else (m.high, m.low)
    px = m.close
    reason = None
    if sign * (m.open - stop) <= 0:
        px, reason = worse(b.open, stop, m.open), "stop"
    elif sign * (m.open - target) >= 0:
        px, reason = worse(b.open, target), "target"
    elif age == HOLD:
        px, reason = b.open, "cap"
    elif sign * (bad - stop) <= 0:
        px, reason = stop, "stop"
    elif sign * (good - target) >= 0:
        px, reason = target, "target"
    if adverse and reason in ("stop", "target"):
        px = worse(px, b.low if q > 0 else b.high)
    fee = 0.002 if stress else 0.001

    def cost(x):
        if exit_bps is not None:
            charge = target_bps if reason == "target" and target_bps is not None else exit_bps
            return abs(q) * (e * fee + x * charge / 10000)
        return abs(q) * (e + x) * fee

    def net(x):
        return q * (x - e) + pos["funding"] - cost(x)

    # Bound risk by the whole mark bar even if the order exits intrabar.
    # An exit known at the open has no exposure later in the bar.
    bounds = [net(px), net(m.open)]
    if age != HOLD and stop != m.open and min(target, stop) < m.open < max(target, stop):
        bounds.extend([net(bad), net(good)])
    return min(bounds), max(bounds), dict(net=net(px), gross=q * (px - e), cost=cost(px), reason=reason)


def prepare(label, roots):
    candles, funding, transfer, marks = roots
    end = ENDS[label]
    pins = json.loads((HERE / "mark_files.json").read_text())
    if label == "recent":
        panel = dataset(candles, funding)
        for x in panel.values():
            x["signals"] = x["demo"][RULE]
    else:
        panel, missing = load(transfer, label)
        if missing:
            raise ValueError("incomplete panel")
        meta = json.loads((HERE / "cross_fade_files.json").read_text())
        for s, x in panel.items():
            key = f"{label}-{s}.json.gz"
            raw = gzip.decompress((transfer / key).read_bytes())
            if hashlib.sha256(raw).hexdigest() != meta["hashes"][key]:
                raise ValueError("changed bars")
            d = frame(json.dumps(json.loads(raw)["bars"]), start=end - 934 * FOUR)
            x["signals"] = directions(one, d)[-336:]
    for s, x in panel.items():
        key = f"{label}-{s}.json.gz"
        raw = gzip.decompress((marks / key).read_bytes())
        if hashlib.sha256(raw).hexdigest() != pins[key]:
            raise ValueError("changed marks")
        x["marks"] = parse(raw, end)
        if any(a.time != b.time for a, b in zip(x["bars"], x["marks"][21:])):
            raise ValueError("clock")
    return panel


def passes(a, b):
    return (
        not a["halt"]
        and not b["halt"]
        and a["count"] >= 100
        and (a["pf"] is None or a["pf"] >= 1.2)
        and a["net"] > b["net"]
        and min(a["minus_two"], a["without_one"], *a["halves"]) > 0
        and a["dd"] < 5
        and a["daily"] < 3
    )


def study(panel, end, label):
    def execution(adverse):
        def run(pos, age, b, stress, t):
            return step(pos, age, b, panel[pos["sym"]]["marks"][21 + t], stress, adverse)

        return run

    results = {}
    ledger = {}
    original = json.loads((HERE / "crowded_trend_results.json").read_text())["groups"][label]["cases"]
    for lag in (0, 1):
        orders = schedule(panel, lag)
        baseline, left = evaluate(panel, orders, end, False, True)
        if baseline != original[f"lag{lag}_stress"]["trend"]:
            raise ValueError("changed baseline")
        observed, right = evaluate(panel, orders, end, False, True, execution=execution(False))

        def lookup(rows):
            return {(r["sym"], r["start"]): (r["end"], r["reason"]) for r in rows}

        old, new = lookup(left), lookup(right)
        common = old.keys() & new.keys()
        key = f"lag{lag}_control"
        results[key] = dict(
            traded=baseline,
            marked=observed,
            paired=len(common),
            unpaired=len(old.keys() ^ new.keys()),
            changed=sum(old[i] != new[i] for i in common),
        )
        ledger[key] = dict(traded=left, marked=right)
        offers = plan(panel, lag)
        for mode in ("base", "stress", "adverse"):
            key = f"lag{lag}_{mode}"
            opts = dict(stress=mode != "base", execution=execution(mode == "adverse"))
            a, left = evaluate(panel, offers, end, False, **opts)
            b, right = evaluate(panel, offers, end, True, **opts)
            results[key] = dict(candidate=a, reverse=b, passed=passes(a, b))
            ledger[key] = dict(candidate=left, reverse=right)
    return results, ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("roots", type=Path, nargs=4)
    cli.add_argument("ledger", type=Path)
    args = cli.parse_args()
    groups, rows = {}, {}
    for name, end in ENDS.items():
        groups[name], rows[name] = study(prepare(name, args.roots), end, name)
    with args.ledger.open("x") as f:
        print(json.dumps(rows, allow_nan=False), file=f)
    ok = all(v["passed"] for group in groups.values() for v in group.values() if "passed" in v)
    print(json.dumps(dict(orders=0, qualified=ok, groups=groups), indent=2, allow_nan=False))
