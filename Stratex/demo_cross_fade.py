"""Raw crossover inversion. Replays public demo observations only."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
import time

import requests

from demo_agreement import (
    BEGIN,
    END,
    FEEDS,
    FOUR,
    HERE,
    PANEL,
    atr14,
    dataset,
    eligible,
    payments,
    rules,
    schedule,
    simulate,
)
from demo_signal_parity import frame, raw, directions

KEY = "ichimoku_trend_raw"
PANELS = {"earlier": BEGIN, "additional": END}


def members(label):
    if label == "earlier":
        return PANEL
    if label == "additional":
        return json.loads((HERE / "diversified_calendar.json").read_text())["picked"]
    raise ValueError("unknown check")


def capture(root, *, windows=None):
    windows = PANELS if windows is None else windows
    root.mkdir(parents=True, exist_ok=True)

    def read(kind, **params):
        for attempt in range(3):
            try:
                res = requests.get(
                    FEEDS["demo"] + "/fapi/v1/" + kind, params=params, timeout=18, allow_redirects=False
                )
                if res.status_code == 400 and res.json().get("code") == -1121:
                    return []
                res.raise_for_status()
                return res.json()
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(3 * (attempt + 1))

    def collect(job):
        label, s = job
        name = label + "-" + s + ".json.gz"
        path = root / name
        if not path.exists():
            end = windows[label]
            bars = read(
                "klines", symbol=s, startTime=end - 934 * FOUR, endTime=end - 1, interval="4h", limit=934
            )
            rates = read("fundingRate", symbol=s, startTime=end - 336 * FOUR, endTime=end - 1, limit=1000)
            payload = json.dumps(dict(bars=bars, rates=rates), separators=(",", ":")).encode()
            with path.open("xb") as f:
                f.write(gzip.compress(payload, mtime=0))
        return name, hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()

    jobs = [(label, s) for label in windows for s in (members(label) if label in PANELS else PANEL)]
    names = {s for label, s in jobs}
    info = read("exchangeInfo")["symbols"]
    filters = {
        r["symbol"]: dict(
            status=r["status"],
            filters=[
                x for x in r["filters"] if x["filterType"] in ("MIN_NOTIONAL", "MARKET_LOT_SIZE", "LOT_SIZE")
            ],
        )
        for r in info
        if r["symbol"] in names and r["contractType"] == "PERPETUAL"
    }
    with ThreadPoolExecutor(4) as pool:
        hashes = dict(pool.map(collect, jobs))
    with (root / "pins.json").open("x") as f:
        json.dump(dict(hashes=hashes, filters=filters), f, indent=2, sort_keys=True)
        f.write("\n")


def load(root, label, *, meta=None, end=None):
    if meta is None:
        meta = json.loads((HERE / "cross_fade_files.json").read_text())
    panel = {}
    unavailable = {}
    if end is None:
        end = PANELS[label]
    start = end - 336 * FOUR
    for s in (members(label) if label in PANELS else PANEL):
        name = label + "-" + s + ".json.gz"
        payload = gzip.decompress((root / name).read_bytes())
        if hashlib.sha256(payload).hexdigest() != meta["hashes"][name]:
            raise ValueError("changed evidence")
        item = json.loads(payload)
        if s not in meta["filters"] or meta["filters"][s]["status"] != "TRADING":
            unavailable[s] = "no active demo contract"
            continue
        spec = rules(meta["filters"][s])
        if len(item["bars"]) != 934:
            unavailable[s] = "incomplete candles"
            continue
        d = frame(json.dumps(item["bars"]), start=end - 934 * FOUR)
        try:
            paid = payments(s, item["rates"], {}, start, end)
        except ValueError as e:
            unavailable[s] = str(e)
            continue
        if len(paid) >= 1000 or any(t % FOUR for t in paid):
            unavailable[s] = "unresolved payment interval"
            continue
        bars = d.tail(336).copy()
        if (bars.volume <= 0).any():
            unavailable[s] = "no trade in at least one evaluation bar"
            continue
        bars["time"] = list(range(start, end, FOUR))
        bars["funding"] = [paid.get(t, 0.0) for t in bars.time]
        bars["atr"] = atr14(d).iloc[-336:].to_numpy()
        # Confirmation is unused. No separate market data is substituted here.
        mask = directions(raw, d)[-336:]
        panel[s] = dict(
            spec=spec, bars=list(bars.itertuples(index=False)), demo={KEY: mask}, reference={KEY: [0] * 336}
        )
    return panel, unavailable


def resize(info, spec):
    p = info["entry"]
    dist = info["dist"] * 2
    size = min(abs(info["qty"]), 125 / p, 5 / (dist + 0.002 * (2 * p + dist)))
    units = Decimal(str(size)) // spec["step"] * spec["step"]
    if not eligible(spec, units, p):
        return None
    qty = float(units) * (1 if info["qty"] > 0 else -1)
    return dict(
        raw=dict(info, qty=qty),
        opposite=dict(info, qty=-qty),
        mirror=dict(info, qty=-qty, dist=dist, reward=0.5),
    )


def qualifies(cases, arm):
    for mode in cases.values():
        v = mode[arm]
        control = mode["raw"]
        if (
            v["halt"]
            or control["halt"]
            or v["count"] < 100
            or (v["pf"] or 0) < 1.2
            or min(v["minus_two"], v["without_one"], v["net"] - control["net"], *v["halves"]) <= 0
        ):
            return False
    return len(cases) == 4


def study(panel, unavailable, end):
    scenarios = {}
    ledger = {}
    for lag in (0, 1):
        original = schedule(panel, KEY, lag)
        offers = {k: {} for k in ("raw", "opposite", "mirror")}
        for t, info in original.items():
            z = resize(info, panel[info["sym"]]["spec"])
            if z:
                for k in offers:
                    offers[k][t] = z[k]
        for stress in (False, True):
            tag = f"lag{lag}_" + ("stress" if stress else "base")
            cases = {}
            logs = {}
            for kind, orders in offers.items():
                result, trades = simulate(panel, orders, "all", stress, begin=end - 336 * FOUR)
                leave = [sum(row["net"] for row in trades if row["sym"] != s) for s in panel]
                result["without_one"] = min(leave, default=0)
                result["too_small"] = len(original) - len(orders)
                if not result["halt"] and sorted(r["start"] for r in trades) != list(orders):
                    raise ValueError("incomplete path")
                if abs(result["net"] - result["gross"] - result["funding"] + result["cost"]) > 1e-7:
                    raise ValueError("inconsistent costs")
                cases[kind] = result
                logs[kind] = trades
            ledger[tag] = logs
            scenarios[tag] = cases
    return dict(
        markets=len(panel),
        unavailable=unavailable,
        cases=scenarios,
        passed={k: not unavailable and qualifies(scenarios, k) for k in ("opposite", "mirror")},
    ), ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("settlements", type=Path)
    cli.add_argument("transfer", type=Path)
    cli.add_argument("--ledger", type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    if args.capture:
        capture(args.transfer)
    else:
        ledger = {}
        output = {}
        output["discovery"], ledger["discovery"] = study(dataset(args.root, args.settlements), {}, END)
        for label, end in PANELS.items():
            output[label], ledger[label] = study(*load(args.transfer, label), end)
        if args.ledger:
            args.ledger.write_text(json.dumps(ledger, allow_nan=False) + "\n")
        print(json.dumps(output, indent=2, allow_nan=False))
