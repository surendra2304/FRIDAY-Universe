"""Historical sizing diagnostic. Limit each weekly leg without changing the underlying signal."""

import argparse
from decimal import Decimal as D
import json
from pathlib import Path

import numpy as np

from funding_diversified import combined, separate
from lot_replay import eligible
from past_only_ranking import experiment, forecasts, peers, schedule, size, study

HERE = Path(__file__).parent


def shrink(dataset, start, indices):
    if len(set(indices)) != 6 or len(indices) != 6:
        raise ValueError("six distinct markets required")
    original = size(dataset, start, indices)
    if original is not None:
        return original
    _, _, specs, (p, *_) = dataset
    px = [D(str(p[start, j])) for j in indices]
    rules = [specs[j] for j in indices]
    initial = []
    for spec, v in zip(rules, px, strict=True):
        step = spec["step"]
        qty = (D(50) / v) // step * step
        if not eligible(spec, qty, v):
            return None
        initial.append(qty)
    values = [x * y for x, y in zip(px, initial, strict=True)]
    long, short = sum(values[:3]), sum(values[3:])
    if abs(long - short) <= 5:
        raise ValueError("inconsistent first sizing pass")
    scale = min(long, short) / max(long, short)
    net = D(0)
    final = []
    for j, (q, rule, v) in enumerate(zip(initial, rules, px, strict=True)):
        step = rule["step"]
        qty = q * scale // step * step if (j < 3) == (long > short) else q
        if qty > q or qty * v > 50 or not eligible(rule, qty, v):
            return None
        signed = qty if j < 3 else -qty
        net += signed * v
        final.append(float(signed))
    return None if abs(net) > 5 else np.array(final)


def attribution(original, extended):
    before = {v["start"]: v for v in original}
    after = {v["start"]: v for v in extended}
    if len(before) != len(original) or len(after) != len(extended):
        raise ValueError("duplicate trade")
    removed = before.keys() - after.keys()
    added = after.keys() - before.keys()
    if removed and (not extended or not extended[-1]["halt"] or min(removed) <= extended[-1]["start"]):
        raise ValueError("unexplained missing trade")
    paired = 0
    truncations = []
    for t in sorted(before.keys() & after.keys()):
        a, b = before[t], after[t]
        if a["markets"] != b["markets"] or a["qty"] != b["qty"]:
            raise ValueError("changed original position")
        if a["end"] != b["end"]:
            earlier = a if a["end"] < b["end"] else b
            if not earlier["halt"] or earlier["exit"] != "breaker":
                raise ValueError("changed trade horizon")
            truncations.append(t)
            continue
        if any(a[k] != b[k] for k in ("gross", "funding", "cost", "net")):
            raise ValueError("revised prior cash")
        paired += 1
    a = sum(after[t]["net"] for t in sorted(added))
    r = sum(before[t]["net"] for t in sorted(removed))
    adjustment = sum(after[t]["net"] - before[t]["net"] for t in truncations)
    delta = sum(x["net"] for x in extended) - sum(x["net"] for x in original)
    if abs(delta - a + r - adjustment) > 1e-8:
        raise ValueError("unallocated difference")
    return dict(
        added=len(added),
        removed=len(removed),
        paired=paired,
        added_net=a,
        removed_net=r,
        different_horizons=truncations,
        halt_effect=adjustment,
    )


def compare_plans(dataset, weights, lag):
    old, _ = schedule(dataset, weights, lag)
    expanded, _ = schedule(dataset, weights, lag, sizing=shrink)
    for t, arms in old.items():
        for k, (idx, units) in arms.items():
            if t not in expanded or idx != expanded[t][k][0] or not np.array_equal(units, expanded[t][k][1]):
                raise ValueError("changed eligible schedule")
    for t, arms in expanded.items():
        for idx, units in arms.values():
            total = D(0)
            for j, x in zip(idx, units, strict=True):
                spec = dataset[2][j]
                price = D(str(dataset[3][0][t, j]))
                q = D(str(x))
                if abs(price * q) > 50 or not eligible(spec, abs(q), price):
                    raise ValueError("changed sizing constraint")
                total += q * price
            if abs(total) > 5:
                raise ValueError("imbalanced hedge")
    return dict(previous=len(old), current=len(expanded), added=len(expanded) - len(old))


def run(first, other):
    old, ledger = experiment(first, other)
    frozen = json.loads((HERE / "research/pair_stress/rank.json").read_bytes())
    if old != frozen:
        raise ValueError("original results failed reproduction")
    dev, rep = peers(first), peers(other)
    weights = forecasts(dev[0], dev[3])
    if [r["weights"] for r in ledger["weights"]] != [x.tolist() for x in weights.values()]:
        raise ValueError("fit mismatch")
    results = {}
    rows = {}
    for tag, data in (("development", dev), ("replication", rep)):
        plans = {str(i): compare_plans(data, weights, i) for i in (1, 2)}
        output, detail = study(data, weights, sizing=shrink)
        changes = {k: attribution(ledger[tag][k], v) for k, v in detail.items()}
        results[tag] = dict(**output, plans=plans, contribution=changes)
        rows[tag] = detail
    results["qualified"] = all(results[k]["panel_pass"] for k in ("development", "replication"))
    results["orders"] = 0
    return results, rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "external", "separate", "ledger"):
        parser.add_argument(name, type=Path)
    cli = parser.parse_args()
    result, rows = run(combined(cli.root, cli.external), separate(cli.separate))
    with cli.ledger.open("x") as f:
        json.dump(rows, f, allow_nan=False)
        f.write("\n")
    print(json.dumps(result, indent=2, allow_nan=False))
