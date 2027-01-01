"""Historical comparison of discount vetoes. Never executes account operations."""

import argparse
import json
import math
from pathlib import Path
from concurrent_carry import replay, verdict
from concurrent_minutes import Archive
from carry_turnover import attribute
from carry_external import verify_cash
from reserved_funding import market_data, reserved

HERE = Path(__file__).parent


def eligible(window, days):
    if len(window) != 180 or days not in (1, 7):
        raise ValueError("decision clock")
    ok = True
    for i in range(days):
        b = window[-1 - 6 * i]
        if not all(math.isfinite(x) and x > 0 for x in (b.close, b.spot_close)):
            raise ValueError("invalid observation")
        if b.close / b.spot_close <= 0.996:
            ok = False
    return ok


def excluded(frame, start, delay, days):
    j = start - delay - 2
    if j < 179 or j >= len(frame) or delay not in (0, 1) or days not in (1, 7):
        raise ValueError("witness range")
    ratios = [
        float(frame.close.iat[t]) / float(frame.spot_close.iat[t])
        for t in range(j - 6 * (days - 1), j + 1, 6)
    ]
    if not all(math.isfinite(x) and x > 0 for x in ratios):
        raise ValueError("invalid decision price")
    return min(ratios) <= 0.996


def study(prior, external, archive):
    data, specs, sets = market_data(prior, external)
    frozen = json.loads((HERE / "reserved_results.json").read_text())["results"]
    events = []
    results = {}
    for name, syms in sets.items():
        frames = {s: data[s] for s in sorted(syms)}
        panel = results[name] = {}
        for stress in (False, True):
            for delay in (0, 1):
                case = ("stress" if stress else "base") + str(delay)
                ref = frozen[name][case]
                book = panel[case] = {}
                for rule, days in (("reserved", 0), ("current", 1), ("week", 7)):
                    try:
                        stats, rows = replay(
                            frames,
                            "reserved",
                            stress,
                            delay,
                            source=archive,
                            small=True,
                            cost_aware=True,
                            catalog=specs,
                            reserve=reserved,
                            entry_gate=(lambda window, n=days: eligible(window, n)) if days else None,
                        )
                    except ValueError as ex:
                        if str(ex) != "margin breach" or not days:
                            raise
                        book[rule] = dict(halt="margin", passed=False)
                        continue
                    verify_cash(frames, rows, stress, stats["net"])
                    stats["components"] = attribute(frames, rows, stats["annual"], stress)
                    stats["by_market"] = {
                        s: sum(r["net"] for r in rows if r["symbol"] == s) for s in sorted(frames)
                    }
                    if not days and stats != ref["reserved"]:
                        raise ValueError("baseline drift")
                    for r in rows:
                        d = frames[r["symbol"]]
                        r["blocked_now"] = excluded(d, r["start"], delay, 1)
                        r["blocked_week"] = excluded(d, r["start"], delay, 7)
                        if (days and r["blocked_now"]) or (days == 7 and r["blocked_week"]):
                            raise ValueError("invalid admission")
                    stats["blocked_now"] = sum(r["blocked_now"] for r in rows)
                    stats["blocked_week"] = sum(r["blocked_week"] for r in rows)
                    stats["discount_exits"] = sum(r["reason"] == "discount" for r in rows)
                    if days:
                        stats["passed"] = all(
                            verdict(stats, ref[k]) for k in ("funding", "passive", "reserved")
                        )
                    book[rule] = stats
                    events.extend(dict(group=name, case=case, policy=rule, **r) for r in rows)
    checks = {
        k: all(v[c][k]["passed"] for v in results.values() for c in ("stress0", "stress1"))
        for k in ("current", "week")
    }
    return dict(orders=0, checks=checks, results=results), events


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("prior", "external", "minutes", "output"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    manifest = HERE / "discount_minutes.json"
    if args.capture and manifest.exists():
        raise ValueError("manifest exists")
    src = Archive(args.minutes, None if args.capture else json.loads(manifest.read_text()))
    report, events = study(args.prior, args.external, src)
    if args.capture:
        with manifest.open("x") as out:
            print(json.dumps(src.seen, sort_keys=True, indent=2), file=out)
    elif src.pinned != src.seen:
        raise ValueError("changed minute coverage")
    with args.output.open("x") as out:
        print(json.dumps(report, indent=2, allow_nan=False), file=out)
    with args.output.with_suffix(".jsonl").open("x") as out:
        for event in events:
            print(json.dumps(event, allow_nan=False), file=out)
