"""Historical shared-capital replay. No credentials, submissions or approvals."""

import argparse
import json
from pathlib import Path
import numpy as np

from carry_external import universe, load_market, verify_cash
from concurrent_carry import DEV, HOLD, REPLICA, SPOT, FUT, frame, replay, verdict
from concurrent_minutes import Archive
from carry_turnover import attribute

HERE = Path(__file__).parent


def reserved(window):
    if np.shape(window) != (180,) or not np.isfinite(window).all():
        raise ValueError("expected exactly 180 finite observations")
    x = np.asarray(window, dtype=float)
    capped = np.minimum(x, 0.0001) + np.minimum(x, 0.0)
    path = np.cumsum(np.r_[0.0, capped])
    worst = np.max(np.maximum.accumulate(path) - path)
    return float(2 * path[-1] - worst)


def market_data(prior, external):
    original = set(DEV | HOLD)
    replication = set(REPLICA)
    filters = json.loads((HERE / "carry_external_filters.json").read_text())
    pins = json.loads((HERE / "carry_external_files.json").read_text())
    other = set(universe(external, filters))
    combined = original | replication | other
    if other != set(pins) or (len(original), len(replication), len(other), len(combined)) != (10, 8, 12, 30):
        raise ValueError("changed panel or overlapping symbols")
    data = {}
    specs = {}
    for s in sorted(combined):
        if s in other:
            data[s] = load_market(external, s, pins[s])
            specs[s] = filters[s]
        else:
            data[s] = frame(prior, s)
            specs[s] = dict(spot=SPOT[s], perp=FUT[s])
    sets = dict(
        all=combined,
        without_development=combined - original,
        without_replication=combined - replication,
        without_external=combined - other,
    )
    return data, specs, sets


def study(prior, external, archive):
    data, specs, sets = market_data(prior, external)
    results = {}
    events = []
    for name, syms in sets.items():
        frames = {s: data[s] for s in sorted(syms)}
        panel = results[name] = {}
        for stress in (False, True):
            for delay in (0, 1):
                case = ("stress" if stress else "base") + str(delay)
                book = panel[case] = {}
                for rule in ("funding", "passive", "reserved"):
                    try:
                        stats, rows = replay(
                            frames,
                            rule,
                            stress,
                            delay,
                            source=archive,
                            small=True,
                            cost_aware=True,
                            catalog=specs,
                            reserve=reserved if rule == "reserved" else None,
                        )
                    except ValueError as ex:
                        if str(ex) != "margin breach":
                            raise
                        book[rule] = dict(halt="margin")
                        continue
                    verify_cash(frames, rows, stress, stats["net"])
                    stats["components"] = attribute(frames, rows, stats["annual"], stress)
                    stats["by_market"] = {
                        s: sum(r["net"] for r in rows if r["symbol"] == s) for s in sorted(frames)
                    }
                    if abs(sum(stats["by_market"].values()) - stats["net"]) > 1e-7:
                        raise ValueError("unallocated market result")
                    book[rule] = stats
                    events.extend(dict(group=name, case=case, policy=rule, **r) for r in rows)
                book["passed"] = all(verdict(book["reserved"], book[k]) for k in ("funding", "passive"))
    passed = all(v[k]["passed"] for v in results.values() for k in ("stress0", "stress1"))
    return dict(orders=0, passed=passed, results=results), events


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("prior", "external", "minutes", "output"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    manifest = HERE / "reserved_minutes.json"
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
