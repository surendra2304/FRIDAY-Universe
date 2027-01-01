"""Offline cross-market entry concentration study with paired executions."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path

from demo_agreement import END, FOUR, HERE, dataset, eligible, step
from demo_cross_fade import PANELS, load
from demo_fade_validation import HISTORY
from demo_signal_parity import directions, frame, one
from funding_pressure import Risk

RULE = "ha_trend_one_candle_4h"
HOLD = 8


def choose(obs, reserved):
    plus = sum(d == 1 for _, d, _ in obs)
    minus = sum(d == -1 for _, d, _ in obs)
    if max(plus, minus) < max(3, 2 * min(plus, minus)):
        return None
    direction = 1 if plus > minus else -1
    choices = [(-ratio, s) for s, d, ratio in obs if d == direction and s not in reserved]
    return (min(choices)[1], direction) if choices else None


def schedule(panel, lag):
    if not panel or lag not in (0, 1):
        raise ValueError("invalid schedule")
    orders = {}
    locks = {}
    for i in range(336 - HOLD - 2 - lag):
        t = i + 2 + lag
        locks = {s: k for s, k in locks.items() if k >= t}
        if len(locks) >= 6:
            continue
        obs = []
        for s, data in panel.items():
            b = data["bars"][i]
            obs.append((s, int(data["signals"][i]), b.atr / b.close))
        chosen = choose(obs, locks)
        if not chosen:
            continue
        s, side = chosen
        data = panel[s]
        spec = data["spec"]
        width = 2 * data["bars"][i].atr
        price = data["bars"][t].open
        if not 0 < 2 * width < price:
            continue
        size = min(125 / price, 5 / (width + 0.002 * (2 * price + width)))
        q = Decimal(str(size)) // spec["step"] * spec["step"]
        if not eligible(spec, q, price):
            continue
        orders[t] = dict(sym=s, qty=side * float(q), entry=price, dist=width)
        locks[s] = t + HOLD
    return orders


def evaluate(panel, orders, end, against, stress, *, execution=None):
    cash = 5000.0
    risk = Risk()
    active = {}
    rows = []
    for t in range(336):
        if t in orders:
            x = orders[t]
            if len(active) >= 6 or any(p["sym"] == x["sym"] for p in active.values()):
                raise ValueError("exposure")
            active[t] = dict(x, qty=-x["qty"] if against else x["qty"], funding=0.0)
        worst = best = close = cash
        marks = {}
        for start, pos in active.items():
            b = panel[pos["sym"]]["bars"][t]
            age = t - start
            # Frozen FU-X174 uses 18 as its time-exit sentinel. It charges
            # the current bar once and checks gaps before the timed exit.
            if execution is None:
                low, high, row = step(pos, 18 if age == HOLD else age, b, stress)
            else:
                low, high, row = execution(pos, age, b, stress, t)
            worst += low
            best += high
            close += row["net"]
            marks[start] = row
        day = datetime.fromtimestamp((end - (336 - t) * FOUR) / 1000, timezone.utc).date()
        halt = risk.update(day, close, best, worst)
        for start, row in marks.items():
            if not row["reason"] and not halt:
                continue
            row["reason"] = row["reason"] or "halt"
            p = active.pop(start)
            q = p["qty"]
            transfers = [-q * bar.funding for bar in panel[p["sym"]]["bars"][start + 1 : t + 1]]
            expected = sum(min(x, 2 * x) if stress else x for x in transfers)
            if (
                t - start > HOLD
                or abs(expected - p["funding"]) > 1e-9
                or abs(row["net"] - row["gross"] + row["cost"] - expected) > 1e-9
            ):
                raise ValueError("cash discrepancy")
            cash += row["net"]
            rows.append(dict(start=start, end=t, **p, **row))
        if halt:
            break
    if active or abs(cash - risk.previous) > 1e-7 or (not risk.halt and len(rows) != len(orders)):
        raise ValueError("incomplete path")
    wins = sorted((r["net"] for r in rows if r["net"] > 0), reverse=True)
    losses = -sum(min(r["net"], 0) for r in rows)
    net = sum(wins) - losses
    return dict(
        count=len(rows),
        net=net,
        pf=sum(wins) / losses if losses else None,
        dd=risk.dd,
        daily=risk.worst_day,
        halt=risk.halt,
        minus_two=net - sum(wins[:2]),
        halves=[sum(r["net"] for r in rows if r["start"] // 168 == j) for j in (0, 1)],
        without_one=min(sum(r["net"] for r in rows if r["sym"] != s) for s in panel),
        **{k: sum(r[k] for r in rows) for k in ("cost", "gross", "funding")},
    ), rows


def study(panel, end):
    cases = {}
    ledgers = {}
    passed = True
    for lag in (0, 1):
        plan = schedule(panel, lag)
        for stress in (False, True):
            key = f"lag{lag}_" + ("stress" if stress else "base")
            a, left = evaluate(panel, plan, end, True, stress)
            b, right = evaluate(panel, plan, end, False, stress)
            if not a["halt"] and not b["halt"]:

                def positions(rows, sign):
                    return sorted((x["start"], x["sym"], x["entry"], x["qty"] * sign) for x in rows)

                if positions(left, 1) != positions(right, -1):
                    raise ValueError("unmatched control")
            cases[key] = dict(fade=a, trend=b)
            ledgers[key] = dict(fade=left, trend=right)
            if (
                a["halt"]
                or b["halt"]
                or a["count"] < 100
                or (a["pf"] or 0) < 1.2
                or min(a["minus_two"], a["without_one"], a["net"] - b["net"], *a["halves"]) <= 0
            ):
                passed = False
    return dict(cases=cases, panel_pass=passed, markets=len(panel)), ledgers


def run(candles, funding, transfer, history):
    p = dataset(candles, funding)
    for x in p.values():
        x["signals"] = x["demo"][RULE]
    result = {}
    ledger = {}
    result["recent"], ledger["recent"] = study(p, END)
    for name, end in {**PANELS, **HISTORY}.items():
        old = name in HISTORY
        root = history if old else transfer
        meta = json.loads((HERE / ("fade_history_files.json" if old else "cross_fade_files.json")).read_bytes())
        panel, missing = load(root, name, meta=meta, end=end)
        if missing:
            result[name] = dict(missing=missing, panel_pass=False)
            continue
        for s, x in panel.items():
            key = name + "-" + s + ".json.gz"
            raw = gzip.decompress((root / key).read_bytes())
            if hashlib.sha256(raw).hexdigest() != meta["hashes"][key]:
                raise ValueError("changed evidence")
            d = frame(json.dumps(json.loads(raw)["bars"]), start=end - 934 * FOUR)
            mask = directions(one, d)[-336:]
            for i in (0, 167, 335):
                if mask[i] != directions(one, d.iloc[i : i + 599])[-1]:
                    raise ValueError("window discrepancy")
            x["signals"] = mask
        result[name], ledger[name] = study(panel, end)
    return dict(orders=0, qualified=all(r["panel_pass"] for r in result.values()), groups=result), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("candles", "funding", "transfer", "history", "ledger"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    results, trades = run(args.candles, args.funding, args.transfer, args.history)
    with args.ledger.open("x") as out:
        json.dump(trades, out, allow_nan=False)
        out.write("\n")
    print(json.dumps(results, indent=2, allow_nan=False))
