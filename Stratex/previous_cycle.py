"""Walk an earlier period with the registered short schedules and BTC veto."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np

from concurrent_carry import REPLICA, FUT
from funding_replay import attach_funding
from holdout_source import BEGIN, prices, mismatch
from previous_source import EARLY
from short_selection import remap
from market_breadth import plan, run, inputs
from lot_replay import rules
import pandas as pd

HERE = Path(__file__).parent


def bearish(btc, i):
    if i < 536 or i > len(btc):
        raise ValueError("90-day close horizon")
    observations = btc[i - 536 : i - 1 : 6]
    if len(observations) != 90 or not np.isfinite(observations).all() or min(observations) <= 0:
        raise ValueError("invalid BTC history")
    return bool(observations[-1] < observations.mean())


def filtered(slots, btc, lag, gate):
    return {
        t: x
        for t, x in slots.items()
        if x["qty"] < 0 and t - lag >= 540 and (not gate or bearish(btc, t - lag))
    }


def source(root):
    manifest = json.loads((HERE / "previous_files.json").read_text())
    seen = set()

    def read(s, k):
        key = f"{s}-{k}.json.gz"
        raw = gzip.decompress((root / key).read_bytes())
        if hashlib.sha256(raw).hexdigest() != manifest[key]:
            raise ValueError("changed archive")
        seen.add(key)
        return json.loads(raw)

    def series(s, k):
        return prices(read(s, k), start=EARLY, stop=BEGIN)

    out = {}
    for s in sorted(REPLICA):
        rates = read(s, "rates")
        if mismatch(s, rates, start=EARLY, stop=BEGIN):
            raise ValueError(s + " funding clock")
        marks = series(s, "mark")
        receipt = pd.DataFrame(
            dict(
                calc_time=[r["fundingTime"] for r in rates],
                last_funding_rate=[float(r["fundingRate"]) for r in rates],
                funding_interval_hours=8,
            )
        )
        d = attach_funding(series(s, "future"), marks, receipt)
        b = d[["open", "high", "low", "close", "funding_per_unit"]].rename(
            columns=dict(funding_per_unit="funding")
        )
        out[s] = dict(
            spec=rules(FUT[s]),
            a=d[["close", "high", "low"]].to_numpy(),
            bars=list(b.itertuples(index=False)),
            marks=list(marks[["open", "high", "low", "close"]].itertuples(index=False)),
        )
    btc = series("BTCUSDT", "future").close.to_numpy()
    if set(manifest) != seen:
        raise ValueError("unexpected archive")
    return out, btc


def test_panel(panel, btc, start, sink):
    result = {}
    for lag in (0, 1):
        slots = plan(panel, lag, False)
        for gate in (False, True):
            offers = filtered(slots, btc, lag, gate)
            paths = [offers] + [remap(panel, offers, lag, k) for k in range(1, len(panel))]
            for mode in ("base", "mixed", "severe"):
                case = mode + str(lag)
                name = "veto" if gate else "original"
                stats = []
                for k, orders in enumerate(paths):
                    x, rows = run(panel, orders, mode != "base", False, mixed=mode == "mixed", begin=start)
                    stats.append(x)
                    print(
                        json.dumps(
                            dict(begin=start, case=case, policy=name, rotation=k, rows=rows), allow_nan=False
                        ),
                        file=sink,
                    )
                a = stats[0]
                better = sum(x["net"] < a["net"] for x in stats[1:]) / (len(stats) - 1)
                cover = min(map(len, paths)) / len(offers) if offers else 0.0
                bucket = result.setdefault(case, {})
                ok = (
                    a["count"] >= 100
                    and a["dd"] < 5
                    and a["daily"] < 3
                    and (a["pf"] is None or a["pf"] >= 1.2)
                    and min(*a["annual"].values(), a["without_one"], a["minus_two"]) > 0
                    and not any(x["halt"] for x in stats)
                    and better >= 0.9
                    and cover >= 0.95
                    and (not gate or a["net"] > bucket["original"]["summary"]["net"])
                )
                bucket[name] = dict(
                    summary=a,
                    control_net=[x["net"] for x in stats[1:]],
                    offered=len(offers),
                    control_halts=sum(bool(x["halt"]) for x in stats[1:]),
                    better=better,
                    coverage=cover,
                    passed=ok,
                )
    return result


def study(earlier, prior, external, out):
    early, btc = source(earlier)
    data, groups = inputs(prior, external)
    current = {k: data[k] for k in groups["replication"]}
    if set(early) != set(current):
        raise ValueError("different market set")
    results = dict(
        early=test_panel(early, btc, EARLY, out),
        original=test_panel(current, data["BTCUSDT"]["a"][:, 0], BEGIN, out),
    )
    passed = {
        key: all(case[key]["passed"] for sample in results.values() for case in sample.values())
        for key in ("original", "veto")
    }
    return dict(orders=0, qualified=passed, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("earlier", "prior", "external", "out"):
        parser.add_argument(k, type=Path)
    args = parser.parse_args()
    with gzip.open(args.out, "xt") as f:
        report = study(args.earlier, args.prior, args.external, f)
    print(json.dumps(report, allow_nan=False, indent=2))
