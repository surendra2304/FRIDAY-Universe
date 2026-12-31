"""Historical relative funding differences. No order or account access."""

import argparse
import json
from pathlib import Path

import numpy as np

from carry_external import GRID, HERE, load_market
from lot_replay import rules
from ratio_audit import verify
from ratio_stability import size_pair
from response_lab import book, panel, CAPITAL


def picks(prices, funding, t):
    if t < 181 or t > len(prices) or prices.shape != funding.shape:
        raise ValueError("need 30 completed days")
    history = prices[t - 181 : t]
    if not np.isfinite(history).all() or (history <= 0).any() or not np.isfinite(funding[t - 30 : t]).all():
        raise ValueError("invalid history")
    r = np.diff(np.log(history), axis=0)
    flow = funding[t - 30 : t] / history[-30:]
    first = flow[:12].sum(axis=0)
    second = flow[12:].sum(axis=0)
    x = r - r.mean(axis=0)
    scale = np.linalg.norm(x, axis=0)
    valid = scale > 1e-12
    x = x / np.where(valid, scale, 1.0)
    corr = x.T @ x
    a, b = np.where((first[:, None] < first) & (second[:, None] < second) & (corr >= 0.6))
    if len(a) == 0:
        return {}
    total = first + second
    diff = total[b] - total[a]
    k = int(np.argmax(diff))
    if np.sum(np.isclose(diff, diff[k], rtol=1e-12, atol=1e-14)) != 1:
        return {}
    pair = (int(a[k]), int(b[k]))
    result = dict(rank=pair)
    if diff[k] > 0.004:
        result["covered"] = pair
    return result


def external(root):
    def read(name):
        return json.loads((HERE / name).read_text())

    names = read("carry_external_calendar.json")["picked"]
    files = read("carry_external_files.json")
    limits = read("carry_external_filters.json")
    frames = [load_market(root, s, files[s]) for s in names]
    matrices = tuple(
        np.column_stack([d[k].to_numpy(float) for d in frames])
        for k in ("open", "low", "high", "funding_per_unit")
    )
    return GRID, names, [rules(limits[s]["perp"]) for s in names], matrices, None, None


def simulate(dataset, events, rule, scenario, delay, stress, reverse):
    grid, names, limits, arrays, _, _ = dataset
    cash = high = CAPITAL
    ranges = {}
    free = 0
    dd = daily = 0.0
    rows = []
    halted = None
    tag = rule + ("_reverse" if reverse else "")
    for t, signals in events:
        start = t + delay
        if start < free or start + 30 >= len(grid) or rule not in signals:
            continue
        pair = list(signals[rule])
        if reverse:
            pair.reverse()
        window = [a[start : start + 31, pair] for a in arrays]
        qty = size_pair(window[0][0], [limits[k] for k in pair])
        if qty is None:
            continue
        trade = book(*window, np.array(qty), stress)
        end = start + trade["bars"]
        free = start + 31
        peak = cash + max(0.0, trade["maximum"])
        trough = cash + min(0.0, trade["minimum"])
        high = max(high, peak)
        dd = max(dd, 100 * (1 - trough / high))
        for day in range(start // 6, end // 6 + 1):
            change, floor = ranges.get(day, (0.0, cash))
            change += peak - trough
            floor = min(floor, trough)
            ranges[day] = change, floor
            daily = max(daily, 100 * change / max(floor, 1.0e-6))
        cash += trade["net"]
        rows.append(
            dict(
                rule=tag,
                scenario=scenario,
                detected=str(grid[t]),
                start=str(grid[start]),
                end=str(grid[end]),
                markets=[names[k] for k in pair],
                qty=qty,
                **trade,
            )
        )
        if dd >= 5 or daily >= 3:
            halted = "drawdown" if dd >= 5 else "daily_bound"
            break
    net = [r["net"] for r in rows]
    loss = -sum(x for x in net if x < 0)
    annual = {
        str(y): sum(r["net"] for r in rows if r["start"].startswith(str(y))) for y in sorted(set(grid.year))
    }
    return dict(
        count=len(rows),
        net=sum(net),
        pf=sum(max(x, 0) for x in net) / loss if loss else None,
        annual=annual,
        minus_two=sum(sorted(net)[:-2]),
        dd=dd,
        daily=daily,
        halt=halted,
        **{k: sum(r[k] for r in rows) for k in ("guard", "funding", "cost")},
    ), rows


def compare(a, b):
    for x, y in zip(a, b):
        if (
            x["start"] != y["start"]
            or x["markets"] != y["markets"][::-1]
            or x["qty"] != [-v for v in y["qty"][::-1]]
        ):
            raise ValueError("control mismatch")
    return sum(x["net"] - y["net"] for x, y in zip(a, b))


def qualifies(rows, minimum):
    return set(rows) == {"base", "stress", "delay"} and all(
        not r["halt"]
        and r["count"] >= minimum
        and (r["pf"] or 0) >= 1.2
        and r["matched"] == r["count"]
        and min(r["paired_advantage"], r["minus_two"], *r["annual"].values()) > 0
        for r in rows.values()
    )


def run(dataset, minimum):
    grid, _, _, arrays, _, _ = dataset
    events = [(i, picks(arrays[0], arrays[3], i)) for i in range(186, len(grid), 6)]
    data = {}
    ledger = []
    for rule in ("rank", "covered"):
        fwd, rev = {}, {}
        for scenario, delay, stress in (("base", 1, False), ("stress", 1, True), ("delay", 2, True)):
            args = (dataset, events, rule, scenario, delay, stress)
            a, x = simulate(*args, False)
            b, y = simulate(*args, True)
            if len(x) != len(y) and not (a["halt"] or b["halt"]):
                raise ValueError("unexplained change of sample")
            delta = compare(x, y)
            both = min(len(x), len(y))
            fwd[scenario] = dict(**a, paired_advantage=delta, matched=both)
            rev[scenario] = dict(**b, paired_advantage=-delta, matched=both)
            ledger.extend(x + y)
        for name, cases in ((rule, fwd), (rule + "_reverse", rev)):
            data[name] = dict(qualified=qualifies(cases, minimum), cases=cases)
    verify(dataset, ledger)
    return data, ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=("formation", "history", "transfer", "later", "external"))
    parser.add_argument("--ledger", type=Path)
    args = parser.parse_args()
    dataset = external(args.root) if args.split == "external" else panel(args.root, args.split)
    data, rows = run(dataset, 1 if args.split in ("formation", "history") else 100)
    if args.ledger:
        args.ledger.write_text(json.dumps(rows, allow_nan=False) + "\n")
    print(json.dumps(data, indent=2, allow_nan=False))
