"""Weekly simulated hedges on previously observed archives. No exchange access."""

import argparse
from decimal import Decimal as D
import json
from pathlib import Path

import numpy as np

from funding_diversified import combined, separate
from lot_replay import eligible

BTC = "BTCUSDT"
CASES = dict(base=(1, False), stress=(1, True), delay=(2, True))
ARMS = ("laggards", "winners", "reverse")


def sides(p, names, t):
    if not 546 <= t < len(p) or len(names) < 11 or names.count(BTC) != 1:
        raise ValueError("history or cohort")
    k = names.index(BTC)
    perf = p[t - 42] / p[t - 546] - 1
    order = sorted((j for j in range(len(names)) if j != k), key=lambda j: (perf[j], names[j]))
    if perf[order[4]] == perf[order[5]] or perf[order[-5]] == perf[order[-6]]:
        return None
    return [k, *order[:5]], [k, *order[:-6:-1]]


def lots(px, specs):
    if len(px) != 6 or len(specs) != 6:
        raise ValueError("six legs required")
    positions = []
    net = D(0)
    target = D(150)
    for j, (x, spec) in enumerate(zip(px, specs, strict=True)):
        price = D(str(x))
        step = spec["step"]
        q = (target / price) // step * step
        if not eligible(spec, q, price):
            return None
        if not j:
            target = q * price / 5
        else:
            q = -q
        net += q * price
        positions.append(float(q))
    return None if abs(net) > 5 else np.array(positions)


def crosscheck(arrays, a, b, q, stress, values):
    """Audit the six cash ledgers at actual simulated entry and exit indices."""
    p, _, _, f = arrays
    gross = cost = paid = D(0)
    for j, units in enumerate(q):
        size = D(str(units))
        start, end = D(str(p[a, j])), D(str(p[b, j]))
        gross += size * (end - start)
        cost += abs(size) * (start + end) * D(".002" if stress else ".001")
        for x in f[a + 1 : b + 1, j]:
            payment = -size * D(str(x))
            paid += payment * (2 if stress and payment < 0 else 1)
    for name, value in dict(gross=gross, cost=cost, funding=paid, net=gross + paid - cost).items():
        if abs(values[name] - float(value)) > 1e-8:
            raise ValueError("cash mismatch")


def episode(grid, arrays, start, q, stress, cash, peak):
    p, lo, hi, f = arrays
    fee = 0.002 if stress else 0.001
    daily = cash
    dd = worst = funding = 0.0
    pending = halt = None
    initial = p[start]
    long = q > 0
    units = abs(q)
    for t in range(start, start + 37):
        gross = float((p[t] - initial) @ q)
        cost = float((p[t] + initial) @ units) * fee
        if grid[t].hour == 0:
            daily = cash + gross + funding - cost
        if t > start:
            transfers = -q * f[t]
            funding += float((transfers + np.minimum(0, transfers) * int(stress)).sum())
        net = gross + funding - cost
        exit_now = pending or t == start + 36
        adverse = favorable = cash + net
        if not exit_now:
            for mark in (np.where(long, lo[t], hi[t]), np.where(long, hi[t], lo[t])):
                value = float(cash + (mark - initial) @ q + funding - (mark + initial) @ units * fee)
                adverse = min(value, adverse)
                favorable = max(value, favorable)
        peak = max(peak, favorable)
        dd = max(dd, 100 * (1 - adverse / peak))
        worst = max(worst, 100 * (1 - adverse / daily))
        if dd >= 5 or worst >= 3:
            halt = "drawdown" if dd >= 5 else "daily"
        if exit_now:
            row = dict(
                start=start,
                end=t,
                exit=pending or "cap",
                gross=gross,
                cost=cost,
                funding=funding,
                net=net,
                dd=dd,
                daily=worst,
                peak=peak,
                halt=halt,
            )
            crosscheck(arrays, start, t, q, stress, row)
            return row
        if halt or adverse <= cash - 15:
            pending = "breaker" if halt else "guard"
    raise ValueError("unclosed position")


def matched(dataset, lag):
    grid, names, specs, (p, lo, hi, f) = dataset
    if (
        len(names) != len(set(names))
        or p.shape != (len(grid), len(names))
        or not ((grid[1:] - grid[:-1]).total_seconds() == 14400).all()
        or any(a.shape != p.shape or not np.isfinite(a).all() for a in (p, lo, hi, f))
        or (lo <= 0).any()
        or (p < lo).any()
        or (p > hi).any()
    ):
        raise ValueError("incomplete prices")
    orders = {}
    skipped = 0
    for t in range(546, len(grid) - 36 - lag):
        if grid[t].weekday() != 0 or grid[t].hour:
            continue
        picks = sides(p, names, t)
        if picks is None:
            skipped += 1
            continue
        start = t + lag
        arms = {}
        for key, idx in zip(ARMS[:2], picks, strict=True):
            q = lots(p[start, idx], [specs[j] for j in idx])
            if q is not None:
                arms[key] = (idx, q)
        if len(arms) != 2:
            skipped += 1
            continue
        ids, qty = arms["laggards"]
        arms["reverse"] = ids, -qty
        orders[start] = arms
    return orders, skipped


def book(dataset, orders, arm, stress):
    grid, names, _, arrays = dataset
    cash = peak = 5000.0
    rows = []
    annual = {str(x): 0.0 for x in sorted(set(grid.year))}
    for start, pack in orders.items():
        idx, q = pack[arm]
        row = episode(grid, tuple(a[:, idx] for a in arrays), start, q, stress, cash, peak)
        rows.append(
            dict(
                row,
                markets=[names[x] for x in idx],
                qty=q.tolist(),
                entry=str(grid[start]),
                closed=str(grid[row["end"]]),
            )
        )
        annual[str(grid[start].year)] += row["net"]
        cash += row["net"]
        peak = row["peak"]
        if row["halt"]:
            break
    pnl = [r["net"] for r in rows]
    loss = -sum(min(x, 0) for x in pnl)
    if abs(cash - 5000 - sum(pnl)) > 1e-8:
        raise ValueError("cash imbalance")
    leave = {s: sum(r["net"] for r in rows if s not in r["markets"]) for s in names if s != BTC}
    return dict(
        count=len(rows),
        net=sum(pnl),
        pf=sum(max(x, 0) for x in pnl) / loss if loss else None,
        minus_two=sum(sorted(pnl)[:-2]),
        without_one=min(leave.values()),
        most_dependent=min(leave, key=leave.get),
        annual=annual,
        dd=max((r["dd"] for r in rows), default=0),
        daily=max((r["daily"] for r in rows), default=0),
        halt=rows[-1]["halt"] if rows else None,
        **{k: sum(r[k] for r in rows) for k in ("gross", "funding", "cost")},
    ), rows


def passes(cases):
    if set(cases) != set(CASES):
        return False
    for c in cases.values():
        x = c["laggards"]
        if (
            any(c[k]["halt"] or c[k]["count"] != x["count"] for k in ARMS)
            or x["count"] < 100
            or (x["pf"] or 0) < 1.2
            or x["daily"] >= 3
            or x["dd"] >= 5
            or x["net"] <= max(c[k]["net"] for k in ARMS[1:])
            or min(*x["annual"].values(), x["minus_two"], x["without_one"]) <= 0
        ):
            return False
    return True


def study(dataset):
    cases = {}
    ledger = {}
    for name, (lag, stress) in CASES.items():
        orders, skipped = matched(dataset, lag)
        cases[name] = dict(skipped=skipped)
        for arm in ARMS:
            cases[name][arm], ledger[name + "_" + arm] = book(dataset, orders, arm, stress)
    return dict(panel_pass=passes(cases), cases=cases), ledger


def attach(data, basis):
    grid, names, specs, arrays = data
    t, symbols, filters, main = basis
    if not grid.equals(t) or set(names) & set(symbols):
        raise ValueError("overlapping peer group or time misalignment")
    k = symbols.index(BTC)
    return (
        grid,
        [BTC] + names,
        [filters[k]] + specs,
        tuple(np.column_stack((a[:, k], b)) for a, b in zip(main, arrays, strict=True)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("original", "external", "peers", "ledger"):
        parser.add_argument(name, type=Path)
    cli = parser.parse_args()
    first = combined(cli.original, cli.external)
    other = attach(separate(cli.peers), first)
    result = {}
    ledger = {}
    for k, d in (("development", first), ("replication", other)):
        result[k], ledger[k] = study(d)
    with cli.ledger.open("x") as f:
        json.dump(ledger, f, allow_nan=False)
        f.write("\n")
    print(json.dumps(result, allow_nan=False, indent=2))
