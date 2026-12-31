"""Fixed-cap diversification test for a persistent funding gap. Historical markets only."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_external import GRID, HERE, STAMPS, checked
from carry_stress import prices
from funding_difference import external, picks
from lot_replay import eligible, rules
from response_lab import panel, CAPITAL

FOUR = 14400000


def aligned_calendar(ticks, anchors):
    if not ticks or not anchors or any(type(x) is not int or x % FOUR >= 1000 for x in ticks):
        return False
    rounded = [x // FOUR * FOUR for x in ticks]
    return (
        rounded == sorted(set(rounded))
        and rounded[-1] <= anchors[-1] + FOUR
        and [x for x in rounded if x % (2 * FOUR) == 0] == list(anchors)
    )


def rank(prices, funding, t, reserved):
    free = [i for i in range(prices.shape[1]) if i not in reserved]
    if len(free) < 2:
        return None
    if t < 181 or t > len(prices):
        raise ValueError("need 30 complete days")
    pair = picks(prices[t - 181 : t, free], funding[t - 181 : t, free], 181).get("covered")
    return (free[pair[0]], free[pair[1]]) if pair else None


def separate(root):
    meta = json.loads((HERE / "diversified_calendar.json").read_text())
    digest = json.loads((HERE / "diversified_files.json").read_text())
    names = meta["picked"]
    accepted = [s for s in sorted(meta["checks"]) if meta["checks"][s]["aligned"]]
    if len(names) != 24 or names != accepted or set(digest) != set(names):
        raise ValueError("changed cohort")
    if sorted(meta["eligible"])[: len(meta["checks"])] != sorted(meta["checks"]):
        raise ValueError("changed selection order")
    frames = []
    for s in names:
        data = digest[s]
        for k, files in data.items():
            label = s + "-" + ("fundingRate" if k == "fundingRate" else "4h") + "-"
            if any(not n.startswith(label) or Path(n).name != n for n in files):
                raise ValueError("identity")
        candles = prices(root / "klines", data["klines"], GRID)
        marks = prices(root / "markPriceKlines", data["markPriceKlines"], GRID)
        rates = []
        for n, h in sorted(data["fundingRate"].items()):
            path = root / "fundingRate" / n
            checked(path, h)
            rates.append(pd.read_csv(path))
        rates = pd.concat(rates, ignore_index=True)
        ticks = rates.calc_time.tolist()
        seal = hashlib.sha256(json.dumps(ticks, separators=(",", ":")).encode()).hexdigest()
        if not aligned_calendar(ticks, STAMPS) or seal != meta["checks"][s]["digest"]:
            raise ValueError("settlement disagreement for " + s)
        if not (np.isfinite(marks.open).all() and (marks.open > 0).all()):
            raise ValueError("bad mark")
        rate = pd.Series(rates.last_funding_rate.to_numpy(), index=rates.calc_time // FOUR * FOUR)
        candles["funding_per_unit"] = (
            marks.open.to_numpy() * rate.reindex(candles.open_time, fill_value=0).to_numpy()
        )
        frames.append(candles)
    arrays = tuple(
        np.column_stack([d[k].to_numpy(float) for d in frames])
        for k in ("open", "low", "high", "funding_per_unit")
    )
    return GRID, names, [rules(meta["eligible"][s]["limits"]) for s in names], arrays


def combined(old, more):
    parts = [panel(old, group) for group in ("later", "transfer")] + [external(more)]
    if any(not d[0].equals(GRID) for d in parts):
        raise ValueError("unaligned panels")
    names = sum([d[1] for d in parts], [])
    if len(set(names)) != 42 or len(names) != 42:
        raise ValueError("changed development markets")
    arrays = tuple(np.column_stack([d[3][k] for d in parts]) for k in range(4))
    return GRID, names, sum([d[2] for d in parts], []), arrays


def schedule(dataset, slots, lag):
    grid, names, specs, (p, lo, hi, f) = dataset
    if (
        slots not in (1, 3)
        or lag not in (1, 2)
        or min(p.shape) < 2
        or not np.isfinite(p + lo + hi + f).all()
        or (lo <= 0).any()
        or (lo > p).any()
        or (hi < p).any()
    ):
        raise ValueError("invalid market panel")
    locks = []
    orders = {}
    for t in range(186, len(grid) - lag - 30, 6):
        start = t + lag
        locks = [(until, pair) for until, pair in locks if until >= start]
        if len(locks) >= slots:
            continue
        pair = rank(p, f, t, {j for _, used in locks for j in used})
        if not pair:
            continue
        units = []
        for j, sign in zip(pair, (1, -1), strict=True):
            spec = specs[j]
            raw = Decimal(125) / slots / Decimal(str(p[start, j]))
            qty = raw // spec["step"] * spec["step"]
            if not eligible(spec, qty, p[start, j]):
                break
            units.append(sign * float(qty))
        if len(units) != 2 or abs(p[start, list(pair)] @ units) > 10 / slots:
            continue
        locks.append((start + 30, pair))
        orders[start] = (list(pair), np.array(units))
    return orders


def flows(pos, x, fee):
    delta = x - pos["entry"]
    qty = pos["qty"]
    gross = float(delta @ qty)
    cost = float((x + pos["entry"]) @ np.abs(qty)) * fee
    return gross - cost + pos["funding"], gross, cost


def portfolio(dataset, orders, slots, stress, reverse):
    grid, names, _, (p, lo, hi, f) = dataset
    fee = 0.002 if stress else 0.001
    cash = peak = CAPITAL
    dd = worst = 0.0
    active = []
    rows = []
    halt = None
    for t, stamp in enumerate(grid):
        if stamp.hour == 0:
            daily = cash + sum(flows(pos, p[t, pos["pair"]], fee)[0] for pos in active)
        for pos in active.copy():
            j = pos["pair"]
            cashflow = -f[t, j] * pos["qty"]
            pos["funding"] += float((cashflow + int(stress) * np.minimum(cashflow, 0)).sum())
            if halt or pos["guard"] or t - pos["start"] == 30:
                net, gross, cost = flows(pos, p[t, j], fee)
                cash += net
                reason = "halt" if halt else "guard" if pos["guard"] else "cap"
                rows.append(
                    dict(
                        start=pos["start"],
                        end=t,
                        markets=[names[x] for x in j],
                        qty=pos["qty"].tolist(),
                        reason=reason,
                        net=net,
                        gross=gross,
                        cost=cost,
                        funding=pos["funding"],
                    )
                )
                active.remove(pos)
        if not halt and t in orders:
            j, qty = orders[t]
            if len(active) >= slots or any(set(j) & set(u["pair"]) for u in active):
                raise ValueError("overlap")
            active.append(
                dict(pair=j, entry=p[t, j], qty=-qty if reverse else qty, start=t, funding=0.0, guard=False)
            )
        adverse = favorable = cash
        for pos in active:
            j = pos["pair"]
            long = pos["qty"] > 0
            loss = flows(pos, np.where(long, lo[t, j], hi[t, j]), fee)[0]
            gain = flows(pos, np.where(long, hi[t, j], lo[t, j]), fee)[0]
            adverse += loss
            favorable += gain
            if loss <= -10 / slots:
                pos["guard"] = True
        peak = max(peak, favorable)
        dd = max(dd, 100 * (1 - adverse / peak))
        worst = max(worst, 100 * (1 - adverse / daily))
        if not halt and (dd >= 5 or worst >= 3):
            halt = "drawdown" if dd >= 5 else "daily"
        if halt and not active:
            break
    if active or not np.isclose(cash - CAPITAL, sum(r["net"] for r in rows), atol=1e-8, rtol=0):
        raise ValueError("inventory or cash mismatch")
    nets = [r["net"] for r in rows]
    loss = -sum(x for x in nets if x < 0)
    annual = {
        str(y): sum(r["net"] for r in rows if grid[r["start"]].year == y) for y in sorted(set(grid.year))
    }
    leave = {s: sum(r["net"] for r in rows if s not in r["markets"]) for s in names}
    return dict(
        count=len(rows),
        net=sum(nets),
        pf=sum(max(0, v) for v in nets) / loss if loss else None,
        annual=annual,
        minus_two=sum(sorted(nets)[:-2]),
        without_worst_case=min(leave.values()),
        most_dependent=min(leave, key=leave.get),
        dd=dd,
        daily=worst,
        halt=halt,
        **{k: sum(r[k] for r in rows) for k in ("cost", "funding", "gross")},
    ), rows


def audit(dataset, orders, slots, stress, reverse, summary, rows):
    """Rebuild liquidation envelopes by trade, independently of portfolio order."""
    grid, names, _, (p, lo, hi, f) = dataset
    begin = np.full(len(grid), CAPITAL)
    floor = begin.copy()
    ceiling = begin.copy()
    reserved = {}
    first_halt = len(grid)
    fee = Decimal(".002" if stress else ".001")
    guard = -Decimal(10) / slots

    def value(x):
        return Decimal(str(x))

    for row in sorted(rows, key=lambda r: r["start"]):
        a, b = row["start"], row["end"]
        js = [names.index(s) for s in row["markets"]]
        if not (
            a in orders
            and a < b <= a + 30
            and js == orders[a][0]
            and np.array_equal(row["qty"], orders[a][1] * (-1 if reverse else 1))
        ):
            raise ValueError("unexpected entry")
        q = list(map(value, row["qty"]))
        entry = [value(p[a, k]) for k in js]
        sizes = [x * y for x, y in zip(q, entry, strict=True)]
        if (
            max(map(abs, sizes)) > Decimal(125) / slots
            or abs(sum(sizes)) > Decimal(10) / slots
            or any(s in reserved and reserved[s] >= a for s in js)
            or sum(v >= a for v in reserved.values()) >= 2 * slots
        ):
            raise ValueError("exposure mismatch")
        reserved.update({s: a + 30 for s in js})
        paid = Decimal(0)
        touched = False
        for t in range(a, b + 1):
            gross = cost = adverse = favorable = transfer = Decimal(0)
            for k, v, e in zip(js, q, entry, strict=True):
                opening = value(p[t, k])
                x, y = (lo, hi) if v > 0 else (hi, lo)
                gross += v * (opening - e)
                cost += fee * abs(v) * (e + opening)
                bad, good = value(x[t, k]), value(y[t, k])
                adverse += v * (bad - e) - fee * abs(v) * (e + bad)
                favorable += v * (good - e) - fee * abs(v) * (e + good)
                payment = -v * value(f[t, k])
                transfer += payment * (2 if payment < 0 and stress else 1)
            if t > a:
                begin[t] += float(gross - cost + paid)
                paid += transfer
            if t < b:
                floor[t] += float(adverse + paid)
                ceiling[t] += float(favorable + paid)
                if adverse + paid <= guard:
                    if t + 1 != b:
                        raise ValueError("missed protective exit")
                    touched = True
        if row["reason"] != "halt" and (
            (row["reason"] == "guard") != touched or (not touched and b - a != 30)
        ):
            raise ValueError("early exit")
        net = gross - cost + paid
        for k, v in dict(net=net, cost=cost, funding=paid, gross=gross).items():
            if abs(float(v) - row[k]) > 1e-8:
                raise ValueError("trade cash disagreement")
        begin[b + 1 :] += float(net)
        floor[b:] += float(net)
        ceiling[b:] += float(net)
    drawdowns = 100 * (1 - floor / np.maximum(CAPITAL, np.maximum.accumulate(ceiling)))
    daily = 100 * (1 - floor / np.repeat(begin[::6], 6)[: len(grid)])
    hits = np.flatnonzero((drawdowns >= 5) | (daily >= 3))
    if hits.size:
        first_halt = int(hits[0])
    if (
        bool(hits.size) != bool(summary["halt"])
        or abs(max(0.0, max(drawdowns)) - summary["dd"]) > 1e-7
        or abs(max(0.0, max(daily)) - summary["daily"]) > 1e-7
        or sorted(row["start"] for row in rows) != [i for i in sorted(orders) if i <= first_halt]
        or any(
            row["end"] > first_halt + 1 or (row["reason"] == "halt" and row["end"] != first_halt + 1)
            for row in rows
        )
    ):
        raise ValueError("risk path mismatch")


def passes(cases):
    for modes in cases.values():
        r = modes["three"]
        if (
            r["halt"]
            or r["count"] < 100
            or (r["pf"] or 0) < 1.2
            or min(r["minus_two"], r["without_worst_case"], *r["annual"].values()) <= 0
            or r["net"] <= max(modes[k]["net"] for k in ("one", "three_reverse", "one_reverse"))
        ):
            return False
    return set(cases) == {"base", "stress", "delay"}


def study(dataset):
    cases = {}
    ledger = {}
    for label, lag, stress in (("base", 1, False), ("stress", 1, True), ("delay", 2, True)):
        cases[label] = {}
        for slots, tag in ((1, "one"), (3, "three")):
            orders = schedule(dataset, slots, lag)
            for rev in (False, True):
                name = tag + ("_reverse" if rev else "")
                args = dataset, orders, slots, stress, rev
                report, rows = portfolio(*args)
                audit(*args, report, rows)
                cases[label][name] = report
                ledger[label + "_" + name] = rows
    return dict(qualified=passes(cases), cases=cases), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument(
        "--external", type=Path, help="Use 42 development markets with FU-X164 here and FU-X130 in root"
    )
    cli.add_argument("--ledger", type=Path)
    args = cli.parse_args()
    data = combined(args.root, args.external) if args.external else separate(args.root)
    output, trades = study(data)
    if args.ledger:
        args.ledger.write_text(json.dumps(trades, allow_nan=False) + "\n")
    print(json.dumps(output, allow_nan=False, indent=2))
