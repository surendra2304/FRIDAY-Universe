"""Offline walk-forward suspension using completed observations only."""

import argparse
import gzip
import json
import math
from pathlib import Path

from market_breadth import HOLD, inputs, plan, run
from mark_trigger import step
from previous_cycle import BEGIN, EARLY, source
from short_selection import transfer


def gate(rows, i, side):
    # End is the open index of the exit candle. Its close is end + 1.
    sample = sorted(
        (r for r in rows if i - 1080 <= r["end"] <= i - 2 and r["qty"] * side > 0),
        key=lambda r: (r["end"], r["start"]),
    )[-30:]
    pnl = [r["net"] for r in sample]
    if not all(map(math.isfinite, pnl)):
        raise ValueError("nonfinite settlement")
    gain = math.fsum(x for x in pnl if x > 0)
    loss = -math.fsum(x for x in pnl if x < 0)
    other = math.fsum(sorted(pnl)[:-1])
    return dict(
        count=len(pnl), net=gain - loss, without_best=other, pf=gain / loss if loss else None,
        allow=len(pnl) == 30 and gain >= 1.2 * loss and other > 0,
    )


def shadow(panel, orders):
    rows = []
    for t, order in sorted(orders.items()):
        p = dict(order, funding=0.0, start=t)
        data = panel[p["sym"]]
        if t + HOLD >= len(data["bars"]) or p["entry"] != data["bars"][t].open:
            raise ValueError("incomplete or shifted shadow")
        for i in range(t, t + HOLD + 1):
            tag = 8 if i == t + HOLD else int(i > t)
            _, _, row = step(
                p, tag, data["bars"][i], data["marks"][i], True, False,
                exit_bps=20, target_bps=80,
            )
            if row["reason"]:
                break
        else:
            raise ValueError("unsettled shadow")
        receipts = [-p["qty"] * b.funding for b in data["bars"][t + 1:i + 1]]
        expected = math.fsum(min(x, 2 * x) for x in receipts)
        if abs(row["net"] - (row["gross"] + expected - row["cost"])) > 1e-9:
            raise ValueError("payment drift")
        rows.append(dict(**p, end=i, **row))
    return rows


def study_panel(panel, begin, output, group):
    results = {}
    for lag in (0, 1):
        full = plan(panel, lag, False)
        history = shadow(panel, full)
        scored = {t: x for t, x in full.items() if t - lag >= 1080}
        decisions = {t: gate(history, t - lag, x["qty"]) for t, x in scored.items()}
        chosen = {t: x for t, x in scored.items() if decisions[t]["allow"]}
        short = {t: x for t, x in scored.items() if x["qty"] < 0}
        skipped = [r["net"] for r in history if r["start"] in scored and r["start"] not in chosen]
        print(json.dumps(dict(group=group, lag=lag, history=history, decisions=decisions),
                         allow_nan=False), file=output)
        for mode in ("base", "mixed", "severe"):
            case = mode + str(lag)
            stats = {}
            for rule, slots in (("all", scored), ("short", short), ("adaptive", chosen)):
                stat, rows = run(panel, slots, mode != "base", False, mixed=mode == "mixed", begin=begin)
                if mode == "mixed":
                    # A breaker can close an active position on the halt bar.
                    by_start = {r["start"]: r for r in history}
                    for r in rows:
                        if r["reason"] != "halt" and r != by_start[r["start"]]:
                            raise ValueError("shadow parity")
                    if not stat["halt"] and {r["start"] for r in rows} != set(slots):
                        raise ValueError("missing settlement")
                print(json.dumps(dict(group=group, case=case, rule=rule, rows=rows),
                                 allow_nan=False), file=output)
                stats[rule] = stat
            a = stats["adaptive"]
            results[case] = dict(
                stats=stats,
                long_slots=sum(o["qty"] > 0 for o in chosen.values()),
                short_slots=sum(o["qty"] < 0 for o in chosen.values()),
                thin=sum(x["count"] < 30 for x in decisions.values()),
                rejected=len(skipped),
                mixed_missed=math.fsum(x for x in skipped if x > 0),
                mixed_avoided=-math.fsum(x for x in skipped if x < 0),
                passed=bool(
                    not a["halt"] and a["count"] >= 100 and a["dd"] < 5 and a["daily"] < 3
                    and (a["pf"] is None or a["pf"] >= 1.2)
                    and min(a["minus_two"], a["without_one"], *a["annual"].values()) > 0
                    and a["net"] > max(0, stats["all"]["net"], stats["short"]["net"])
                ),
            )
    return results


def study(earlier, prior, external, extra, output):
    past, _ = source(earlier)
    current, groups = inputs(prior, external)
    last = transfer(extra)
    if set(past) != set(groups["replication"]) or current.keys() & last.keys():
        raise ValueError("unexpected panel composition")
    data = dict(earlier=study_panel(past, EARLY, output, "earlier"))
    for name, symbols in groups.items():
        data[name] = study_panel({s: current[s] for s in symbols}, BEGIN, output, name)
    data["transfer"] = study_panel(last, BEGIN, output, "transfer")
    return dict(orders=0, qualified=all(x["passed"] for p in data.values() for x in p.values()), results=data)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("earlier", "prior", "external", "extra", "out"):
        cli.add_argument(key, type=Path)
    args = cli.parse_args()
    with gzip.open(args.out, "xt") as handle:
        report = study(args.earlier, args.prior, args.external, args.extra, handle)
    print(json.dumps(report, allow_nan=False, indent=2))
