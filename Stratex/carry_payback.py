"""Test realized trailing hedge economics. Public archives, zero order methods."""

import argparse
import json
import math
from pathlib import Path

from carry_external import universe, load_market, verify_cash
from concurrent_carry import DEV, HOLD, REPLICA, frame, replay, verdict
from concurrent_minutes import Archive
from carry_turnover import attribute

HERE = Path(__file__).parent


def gate(rows, i, mode):
    if i < 181 or i > len(rows) + 1 or mode not in ("month", "halves"):
        raise ValueError("invalid payback clock or rule")
    window = rows[i - 181 : i - 1]
    first, mid, last = window[0], window[89], window[-1]
    signals = [(first.spot_open, first.open), (mid.spot_close, mid.close), (last.spot_close, last.close)]
    if any(not math.isfinite(p) or p <= 0 for pair in signals for p in pair):
        raise ValueError("invalid price")
    costs = 0.0019 * (first.spot_open + last.spot_close) + 0.0014 * (first.open + last.close)

    def cash(j, observations):
        (a, b), (c, d) = signals[j : j + 2]
        amounts = [r.funding_per_unit for r in observations]
        if not all(map(math.isfinite, amounts)):
            raise ValueError("invalid settlement")
        return (c - a) + (b - d) + math.fsum(min(r, r * 2) for r in amounts)

    left, right = cash(0, window[1:90]), cash(1, window[90:])
    return left + right > costs and (mode == "month" or min(left, right) > costs / 2)


def references(group, case):
    if group == "external":
        v = json.loads((HERE / "carry_external_results.json").read_text())["results"][case]
        return v["reduced"], v["passive"]
    panel = json.loads((HERE / "turnover_results.json").read_text())["results"][group]
    return panel["funding"][case]["cost_aware"], panel["passive"][case]["baseline"]


def study(prices, external, source):
    cases = {}
    events = []
    for group, symbols in (("development", DEV | HOLD), ("replication", REPLICA), ("external", None)):
        catalog = None
        if symbols is not None:
            frames = {s: frame(prices, s) for s in sorted(symbols)}
        else:
            catalog = json.loads((HERE / "carry_external_filters.json").read_text())
            files = json.loads((HERE / "carry_external_files.json").read_text())
            frames = {s: load_market(external, s, files[s]) for s in universe(external, catalog)}
        panel = cases[group] = {}
        for stress, label in ((False, "base"), (True, "stress")):
            for delay in (0, 1):
                case = label + str(delay)
                prior, passive = references(group, case)
                book = panel[case] = {}
                for key in ("baseline", "month", "halves"):

                    def test(window, rule=key):
                        if len(window) != 180:
                            raise ValueError("short history")
                        return gate(window, 181, rule)

                    try:
                        stats, rows = replay(
                            frames,
                            "funding",
                            stress,
                            delay,
                            source=source,
                            small=True,
                            cost_aware=True,
                            catalog=catalog,
                            entry_gate=None if key == "baseline" else test,
                        )
                    except ValueError as exc:
                        if key == "baseline" or str(exc) != "margin breach":
                            raise
                        book[key] = dict(halt="margin")
                        continue
                    verify_cash(frames, rows, stress, stats["net"])
                    stats["components"] = attribute(frames, rows, stats["annual"], stress)
                    if key == "baseline" and stats != prior:
                        raise ValueError("baseline changed")
                    book[key] = stats
                    events.extend(dict(panel=group, case=case, arm=key, **r) for r in rows)
                book["passive_net"] = passive["net"]

    def ok(group, case, arm):
        return all(verdict(cases[group][case][arm], ref) for ref in references(group, case))

    checks = {
        arm: {group: all(ok(group, case, arm) for case in ("stress0", "stress1")) for group in cases}
        for arm in ("month", "halves")
    }
    return dict(approved_for_orders=False, checks=checks, results=cases), events


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("prior", type=Path)
    cli.add_argument("external", type=Path)
    cli.add_argument("minutes", type=Path)
    cli.add_argument("report", type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    args.minutes.mkdir(exist_ok=True, parents=True)
    pin = HERE / "carry_payback_minutes.json"
    source = Archive(args.minutes, None if args.capture else json.loads(pin.read_text()))
    result, events = study(args.prior, args.external, source)
    if args.capture:
        with pin.open("x") as f:
            json.dump(source.seen, f, sort_keys=True, indent=2)
            f.write("\n")
    elif source.pinned != source.seen:
        raise ValueError("unexpected minute coverage")
    args.report.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    args.report.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in events))
