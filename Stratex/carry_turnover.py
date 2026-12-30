"""Offline comparison of matched funding exits and year-by-year cost attribution."""

import argparse
import json
from math import isclose
from pathlib import Path

from concurrent_carry import DEV, HOLD, REPLICA, frame, replay, policies, verdict
from concurrent_minutes import Archive


HERE = Path(__file__).parent
COMPONENTS = ("basis", "funding", "extra_debit", "fees", "slippage")


def attribute(frames, rows, annual, stress):
    """Difference year-end liquidation values. Use only exchange payments while held."""
    out = {y: dict.fromkeys(COMPONENTS, 0.0) for y in annual}
    slip = 0.0009 if stress else 0.0002
    for r in rows:
        d = frames[r["symbol"]]
        start, end, q = r["start"], r["end"], r["units"]
        if not (
            0 <= start < end < len(d)
            and q > 0
            and d.spot_open.iat[start] == r["spot"]
            and d.open.iat[start] == r["future"]
        ):
            raise ValueError("invalid hedge")
        prev = dict.fromkeys(COMPONENTS, 0.0)
        ts = d.timestamp.iloc[start : end + 1]
        for year, series in ts.groupby(ts.dt.year):
            i = start + len(ts.loc[: series.index[-1]]) - 1
            if i == end:
                a, b = d.spot_open.iat[i], d.open.iat[i]
            else:
                a, b = d.spot_close.iat[i], d.close.iat[i]
            payments = d.funding_per_unit.iloc[start + 1 : i + 1]
            spot = r["spot"] + a
            linear = r["future"] + b
            current = dict(
                basis=q * (a - r["spot"] + r["future"] - b),
                funding=q * payments.sum(),
                extra_debit=q * payments.clip(upper=0).sum() if stress else 0.0,
                fees=-q * (0.001 * spot + 0.0005 * linear),
                slippage=-slip * q * (spot + linear),
            )
            for key, n in current.items():
                out[str(year)][key] += float(n - prev[key])
            prev = current
        if not isclose(sum(prev.values()), r["net"], abs_tol=1e-7, rel_tol=0):
            raise ValueError("episode cash mismatch")
    for year, parts in out.items():
        if not isclose(sum(parts.values()), annual[year], abs_tol=1e-7, rel_tol=0):
            raise ValueError("year cash mismatch")
    return out


def compare(root, source):
    original = json.loads((HERE / "small_carry_results.json").read_text())["results"]
    report = {}
    ledger = []
    for group, symbols in (("development", DEV | HOLD), ("replication", REPLICA)):
        frames = {s: frame(root, s) for s in sorted(symbols)}
        panel = report[group] = {}
        for policy in policies(True):
            books = panel[policy] = {}
            for stress, label in ((False, "base"), (True, "stress")):
                for delay in (0, 1):
                    key = label + str(delay)
                    case = books[key] = {}
                    for aware, name in ((False, "baseline"), (True, "cost_aware")):
                        if policy == "passive" and aware:
                            continue
                        stats, rows = replay(
                            frames, policy, stress, delay, source=source, small=True, cost_aware=aware
                        )
                        if not aware and stats != original[group][policy][key]:
                            raise ValueError("prior replay changed")
                        components = attribute(frames, rows, stats["annual"], stress)
                        case[name] = dict(stats, components=components)
                        ledger.extend(dict(group=group, case=key, policy=policy, exit=name, **row) for row in rows)

    def passes(panel, policy, k):
        new = panel[policy][k]["cost_aware"]
        return verdict(new, panel["passive"][k]["baseline"]) and new["net"] > panel[policy][k]["baseline"]["net"]

    screen = {
        p: all(passes(panel, p, k) for panel in report.values() for k in ("stress0", "stress1"))
        for p in policies(True)[:-1]
    }
    return dict(results=report, screen=screen, entries_authorized=False), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("prices", type=Path)
    cli.add_argument("minutes", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    pin = HERE / "turnover_minute_files.json"
    args.minutes.mkdir(parents=True, exist_ok=True)
    src = Archive(args.minutes, None if args.capture else json.loads(pin.read_text()))
    report, ledger = compare(args.prices, src)
    if args.capture:
        with pin.open("x") as f:
            json.dump(src.seen, f, indent=2, sort_keys=True)
            f.write("\n")
    elif src.pinned != src.seen:
        raise ValueError("minute coverage changed")
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    args.output.with_suffix(".jsonl").write_text("".join(json.dumps(t, allow_nan=False) + "\n" for t in ledger))
