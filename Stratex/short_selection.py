"""Retrospective check of short-market selection against matched cyclic controls."""

import argparse
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path

from market_breadth import inputs, measure, plan, run
from lot_replay import eligible, rules
from holdout_carry import inputs as holdout
from holdout_source import prices

HERE = Path(__file__).parent


def remap(panel, choices, lag, offset):
    names = sorted(panel)
    if not 0 < offset < len(names):
        raise ValueError("nonidentity rotation required")
    result = {}
    for t, o in choices.items():
        s = names[(names.index(o["sym"]) + offset) % len(names)]
        data = panel[s]
        width = measure(data["a"], t - lag)[2] * 1.5
        e = data["bars"][t].open
        if not 0 < 2 * width < e:
            continue
        spec = data["spec"]
        cap = min(125 / e, 5 / (width + 0.002 * e + 0.008 * (e + width)))
        q = Decimal(str(cap)) // spec["step"] * spec["step"]
        if eligible(spec, q, e):
            result[t] = dict(sym=s, entry=e, dist=width, qty=-float(q))
    return result


def transfer(root):
    catalog = json.loads((HERE / "carry_external_filters.json").read_text())
    pins = json.loads((HERE / "holdout_sources.json").read_text())
    frames, _ = holdout(root)
    out = {}
    for s, d in frames.items():
        name = f"{s}-mark.json.gz"
        raw = gzip.decompress((root / name).read_bytes())
        if hashlib.sha256(raw).hexdigest() != pins[name]:
            raise ValueError("mark digest")
        marks = prices(json.loads(raw))
        b = d[["open", "high", "low", "close", "funding_per_unit"]].rename(
            columns=dict(funding_per_unit="funding")
        )
        out[s] = dict(
            spec=rules(catalog[s]["perp"]),
            a=d[["close", "high", "low"]].to_numpy(),
            bars=list(b.itertuples(index=False)),
            marks=list(marks[["open", "high", "low", "close"]].itertuples(index=False)),
        )
    if len(out) != 6:
        raise ValueError("different transfer panel")
    return out


def study(prior, external, extra, output):
    data, groups = inputs(prior, external)
    other = transfer(extra)
    if data.keys() & other.keys():
        raise ValueError("panels overlap")
    data.update(other)
    groups["transfer"] = sorted(other)
    checks = json.loads((HERE / "short_slots.json").read_text())
    results = {}
    for name, syms in groups.items():
        panel = {s: data[s] for s in syms}
        cases = results[name] = {}
        for lag in (0, 1):
            slots = {t: o for t, o in plan(panel, lag, False).items() if o["qty"] < 0}
            if name != "transfer":
                entries = sorted((t, x["sym"], x["qty"], x["entry"], x["dist"]) for t, x in slots.items())
                if hashlib.sha256(json.dumps(entries).encode()).hexdigest() != checks[name + str(lag)]:
                    raise ValueError("earlier slots changed")
            paths = [slots] + [remap(panel, slots, lag, k) for k in range(1, len(panel))]
            for mode in ("base", "mixed", "severe"):
                case = mode + str(lag)
                stats = []
                for offset, orders in enumerate(paths):
                    m, rows = run(panel, orders, mode != "base", False, mixed=mode == "mixed")
                    m["offered"] = len(orders)
                    stats.append(m)
                    print(
                        json.dumps(dict(panel=name, case=case, offset=offset, rows=rows), allow_nan=False),
                        file=output,
                    )
                a = stats[0]
                rivals = stats[1:]
                fraction = sum(x["net"] < a["net"] for x in rivals) / len(rivals)
                floor = min(x["offered"] for x in rivals) / len(slots) if slots else 0
                ok = (
                    not any(x["halt"] for x in stats)
                    and fraction >= 0.9
                    and floor >= 0.95
                    and a["count"] >= 100
                    and (a["pf"] is None or a["pf"] >= 1.2)
                    and a["dd"] < 5
                    and a["daily"] < 3
                    and min(a["minus_two"], a["without_one"], *a["annual"].values()) > 0
                )
                cases[case] = dict(
                    candidate=a, controls=rivals, better_fraction=fraction, min_coverage=floor, passed=ok
                )
    return dict(
        orders=0, qualified=all(x["passed"] for g in results.values() for x in g.values()), groups=results
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("prior", "external", "extra", "ledger"):
        cli.add_argument(key, type=Path)
    args = cli.parse_args()
    with args.ledger.open("x") as out:
        report = study(args.prior, args.external, args.extra, out)
    print(json.dumps(report, indent=2, allow_nan=False))
