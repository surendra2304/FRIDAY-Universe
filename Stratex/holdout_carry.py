"""Test predeclared carry rules on separate symbols from frozen public responses."""
import argparse

import gzip
import hashlib
import json
from pathlib import Path
import pandas as pd
from holdout_source import mismatch, prices, symbols
from concurrent_carry import replay, verdict
from concurrent_minutes import Archive
from carry_turnover import attribute
from carry_external import verify_cash
from funding_replay import attach_funding
from reserved_funding import reserved
from discount_screen import eligible, excluded

HERE = Path(__file__).parent


def inputs(root):
    pins = json.loads((HERE / "holdout_sources.json").read_text())
    seen = set()

    def read(s, k):
        name = f"{s}-{k}.json.gz"
        raw = gzip.decompress((root / name).read_bytes())
        if hashlib.sha256(raw).hexdigest() != pins[name]:
            raise ValueError("source drift")
        seen.add(name)
        return json.loads(raw)

    frames = {}
    skipped = {}
    for s in symbols():
        rates = read(s, "rates")
        error = mismatch(s, rates)
        if error:
            skipped[s] = error
            continue
        f, m, p = (prices(read(s, k)) for k in ("future", "mark", "spot"))
        payments = pd.DataFrame(
            dict(
                calc_time=[x["fundingTime"] for x in rates],
                funding_interval_hours=8,
                last_funding_rate=[float(x["fundingRate"]) for x in rates],
            )
        )
        d = attach_funding(f, m, payments)
        d["mark_open"] = m.open
        d["mark_high"] = m.high
        for col in ["open", "high", "low", "close"]:
            d["spot_" + col] = p[col]
        frames[s] = d
    if seen != set(pins) or not frames:
        raise ValueError("changed coverage")
    return frames, skipped


def study(root, archive):
    frames, skipped = inputs(root)
    catalog = json.loads((HERE / "carry_external_filters.json").read_text())
    events = []
    cases = {}
    for stress in (False, True):
        for delay in (0, 1):
            label = ("stress" if stress else "base") + str(delay)
            book = cases[label] = {}
            for rule in ("passive", "funding", "reserved", "week"):
                try:
                    stats, rows = replay(
                        frames,
                        "reserved" if rule == "week" else rule,
                        stress,
                        delay,
                        source=archive,
                        small=True,
                        cost_aware=True,
                        catalog=catalog,
                        entry_gate=(lambda w: eligible(w, 7)) if rule == "week" else None,
                        reserve=reserved if rule in ("reserved", "week") else None,
                    )
                except ValueError as e:
                    if str(e) != "margin breach":
                        raise
                    book[rule] = dict(halt="margin")
                    continue
                if rule == "week" and any(excluded(frames[r["symbol"]], r["start"], delay, 7) for r in rows):
                    raise ValueError("screen mismatch")
                verify_cash(frames, rows, stress, stats["net"])
                stats["components"] = attribute(frames, rows, stats["annual"], stress)
                book[rule] = stats
                events.extend(dict(case=label, policy=rule, **r) for r in rows)
    checks = {
        rule: len(frames) >= 8
        and all(
            verdict(cases[k][rule], cases[k][ref])
            for k in ("stress0", "stress1")
            for ref in (("passive", "funding", "reserved") if rule == "week" else ("passive", "funding"))
        )
        for rule in ("reserved", "week")
    }
    return dict(orders=0, qualified=checks, names=sorted(frames), excluded=skipped, results=cases), events


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "minutes", "output"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    manifest = HERE / "holdout_minutes.json"
    if args.capture and manifest.exists():
        raise ValueError("manifest exists")
    src = Archive(args.minutes, None if args.capture else json.loads(manifest.read_text()))
    report, events = study(args.root, src)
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
