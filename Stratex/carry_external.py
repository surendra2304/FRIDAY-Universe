"""Independent historical market panel, no account or order interface."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

import pandas as pd

from concurrent_carry import replay, verdict
from carry_turnover import attribute
from concurrent_minutes import Archive
from carry_stress import prices
from funding_pool import spot_year
from funding_replay import attach_funding

HERE = Path(__file__).parent
GRID = pd.date_range("2024-01-01", "2026-12-01", freq="4h", inclusive="left", tz="UTC")
STAMPS = tuple(t.value // 10**6 for t in GRID[::2])


def cohort(symbols, read, expected=STAMPS):
    picked = []
    exclusions = {}
    for s in sorted(symbols):
        stamps = read(s)
        mismatch = next(
            (i for i, (a, b) in enumerate(zip(expected, stamps)) if type(b) is not int or not 0 <= b - a < 1000),
            None,
        )
        if mismatch is None and len(stamps) == len(expected):
            picked.append(s)
            if len(picked) == 12:
                break
        else:
            i = min(len(stamps), len(expected)) if mismatch is None else mismatch
            exclusions[s] = dict(
                index=i,
                expected=expected[i] if i < len(expected) else None,
                observed=stamps[i] if i < len(stamps) else None,
                total=len(stamps),
            )
    return picked, exclusions


def accepted(cases, count):
    if count < 8:
        return False
    for k in ("stress0", "stress1"):
        r = cases[k]
        if not all(verdict(r["reduced"], r[key]) for key in ("passive", "original")):
            return False
    return True


def checked(path, digest):
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError("invalid archive digest")
    return blob


def universe(root, meta):
    import gzip

    calendar = json.loads((HERE / "carry_external_calendar.json").read_text())
    seen = set()

    def stamps(s):
        file = s + ".json.gz"
        seen.add(file)
        return json.loads(gzip.decompress(checked(root / "calendar" / file, calendar["files"][file])))

    chosen, excluded = cohort(meta, stamps)
    if chosen != calendar["picked"] or excluded != calendar["excluded"] or seen != set(calendar["files"]):
        raise ValueError("changed selection")
    return chosen


def load_market(root, s, f):
    if set(f) != {"klines", "spot", "fundingRate", "markPriceKlines"}:
        raise ValueError("missing price leg")
    for k, files in f.items():
        if any(not n.startswith(s + "-") or Path(n).name != n for n in files):
            raise ValueError("archive identity mismatch")
    d = prices(root / "klines", f["klines"], GRID)
    marks = prices(root / "markPriceKlines", f["markPriceKlines"], GRID)
    rates = []
    for file, digest in sorted(f["fundingRate"].items()):
        path = root / "fundingRate" / file
        checked(path, digest)
        rates.append(pd.read_csv(path))
    d = attach_funding(d, marks, pd.concat(rates, ignore_index=True))
    d["mark_open"] = marks.open
    d["mark_high"] = marks.high
    spot = pd.concat(
        [
            spot_year(
                root / "spot", {n: h for n, h in f["spot"].items() if f"-{year}-" in n}, GRID[GRID.year == year], s
            )
            for year in (2024, 2025, 2026)
        ],
        ignore_index=True,
    )
    for k in ("open", "close", "high", "low"):
        d["spot_" + k] = spot[k]
    return d


def verify_cash(frames, rows, stress, expected):
    """Reprice from raw per-unit cash flows, separately from the float engine."""

    def val(x):
        n = Decimal(str(x))
        if not n.is_finite():
            raise ValueError("invalid amount")
        return n

    def matches(value, recorded):
        return abs(value - val(recorded)) <= Decimal("0.0000001")

    spot_fee = val(".0019" if stress else ".0012")
    perp_fee = val(".0014" if stress else ".0007")
    total = Decimal(0)
    busy = {}
    for row in sorted(rows, key=lambda r: r["start"]):
        s, first, last = row["symbol"], row["start"], row["end"]
        d = frames[s]
        if not 0 <= first < last < len(d):
            raise ValueError("invalid episode times")
        busy = {sym: expiry for sym, expiry in busy.items() if expiry > first}
        if s in busy or len(busy) >= 8:
            raise ValueError("overlap or slot limit")
        busy[s] = last
        q = val(row["units"])
        a, b = val(d.spot_open.iat[first]), val(d.open.iat[first])
        c, e = val(d.spot_open.iat[last]), val(d.open.iat[last])
        if not 0 < q * max(a, b) <= Decimal("75.00000001") or a != val(row["spot"]) or b != val(row["future"]):
            raise ValueError("invalid opening exposure")
        funding = Decimal(0)
        for v in d.funding_per_unit.iloc[first + 1 : last + 1]:
            paid = q * val(v)
            funding += paid * 2 if stress and paid < 0 else paid
        basis = q * ((c - a) + (b - e))
        costs = q * (spot_fee * (a + c) + perp_fee * (b + e))
        net = basis - costs + funding
        check = dict(funding=funding, basis=basis, costs=costs, net=net)
        if not all(matches(value, row[name]) for name, value in check.items()):
            raise ValueError("cash flow mismatch")
        total += net
    if not matches(total, expected):
        raise ValueError("total mismatch")


def study(root, source):
    meta = json.loads((HERE / "carry_external_filters.json").read_text())
    chosen = universe(root, meta)
    pins = json.loads((HERE / "carry_external_files.json").read_text())
    if set(chosen) != set(pins):
        raise ValueError("missing market")
    frames = {s: load_market(root, s, pins[s]) for s in chosen}
    cases = {}
    ledger = []
    for stress, label in ((False, "base"), (True, "stress")):
        for delay in (0, 1):
            case = label + str(delay)
            result = cases[case] = {}
            for arm, rule, aware in (
                ("reduced", "funding", True),
                ("original", "funding", False),
                ("passive", "passive", False),
            ):
                try:
                    stats, rows = replay(
                        frames, rule, stress, delay, source=source, small=True, cost_aware=aware, catalog=meta
                    )
                except ValueError as exc:
                    if str(exc) != "margin breach":
                        raise
                    result[arm] = {"halt": "margin"}
                    continue
                verify_cash(frames, rows, stress, stats["net"])
                result[arm] = dict(stats, components=attribute(frames, rows, stats["annual"], stress))
                ledger.extend(dict(case=case, arm=arm, **r) for r in rows)
    return dict(
        markets=chosen, passed=accepted(cases, len(chosen)), entries_authorized=False, results=cases
    ), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("data", type=Path)
    cli.add_argument("minutes", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    args.minutes.mkdir(exist_ok=True, parents=True)
    pin = HERE / "carry_external_minutes.json"
    src = Archive(args.minutes, None if args.capture else json.loads(pin.read_text()))
    result, rows = study(args.data, src)
    if args.capture:
        with pin.open("x") as f:
            json.dump(src.seen, f, sort_keys=True, indent=2)
            f.write("\n")
    elif src.seen != src.pinned:
        raise ValueError("changed minute coverage")
    args.output.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    args.output.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in rows))
