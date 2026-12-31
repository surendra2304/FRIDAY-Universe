"""Fixed-opportunity public demo replay. No account access or orders."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import gzip
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np
import requests

from demo_signal_parity import END, FEEDS, FOUR, HERE, PANEL, RULES, matrices
from lot_replay import eligible, rules
from strategy_ichimoku_trend_raw import atr14

HOUR = 3600000
BEGIN = END - 336 * FOUR


def capture(root):
    def read(kind, **params):
        for attempt in range(3):
            try:
                r = requests.get(
                    FEEDS["demo"] + "/fapi/v1/" + kind, params=params, allow_redirects=False, timeout=20
                )
                r.raise_for_status()
                return r.json()
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(3 * (attempt + 1))

    root.mkdir(exist_ok=True, parents=True)

    def one(s):
        path = root / (s + ".json.gz")
        if not path.exists():
            data = []
            t = BEGIN
            while t < END:
                rates = read("fundingRate", symbol=s, startTime=t, endTime=END - 1, limit=1000)
                if not isinstance(rates, list) or (rates and rates[0]["fundingTime"] < t):
                    raise ValueError("bad page")
                data.extend(rates)
                if len(rates) < 1000:
                    break
                t = rates[-1]["fundingTime"] + 1
            marks = []
            if any(x.get("markPrice") in (None, "", "0") for x in data):
                marks = read(
                    "markPriceKlines", symbol=s, startTime=BEGIN, endTime=END - 1, interval="1h", limit=1344
                )
            raw = json.dumps(dict(rates=data, marks=marks), separators=(",", ":")).encode()
            with path.open("xb") as fh:
                fh.write(gzip.compress(raw, mtime=0))
        return s, hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()

    info = read("exchangeInfo")["symbols"]
    filters = {
        r["symbol"]: dict(
            status=r["status"],
            filters=[
                x for x in r["filters"] if x["filterType"] in ("MIN_NOTIONAL", "MARKET_LOT_SIZE", "LOT_SIZE")
            ],
        )
        for r in info
        if r["symbol"] in PANEL and r["contractType"] == "PERPETUAL"
    }
    with ThreadPoolExecutor(4) as pool:
        hashes = dict(pool.map(one, PANEL))
    with (root / "pins.json").open("x") as f:
        json.dump(dict(hashes=hashes, filters=filters), f, indent=2, sort_keys=True)
        f.write("\n")


def payments(s, rows, marks, begin, end):
    expected = set(range(begin + (-begin) % (8 * HOUR), end, 8 * HOUR))
    out = {}
    for x in rows:
        ts = x["fundingTime"]
        if type(ts) is not int or not begin <= ts < end or ts % HOUR >= 1000 or x["symbol"] != s:
            raise ValueError("bad funding identity")
        ts = ts // HOUR * HOUR
        val = x.get("markPrice")
        mark = float(marks.get(ts, 0)) if val in (None, "", "0") else float(val)
        rate = float(x["fundingRate"])
        if ts in out or not (math.isfinite(mark) and mark > 0 and abs(rate) < 1):
            raise ValueError("duplicate or missing payment input")
        out[ts] = mark * rate
    if not expected.issubset(out):
        raise ValueError("incomplete settlement history")
    return out


def offer(choices, reserved):
    candidates = [row for row in choices if row[0] not in reserved and row[1]]
    if not candidates:
        return None
    s, d, r, _ = min(candidates, key=lambda x: (-x[3], x[0]))
    return s, d, d == r


def dataset(root, settlements):
    raw = {}
    pins = json.loads((HERE / "agreement_files.json").read_text())
    list(matrices(root, raw))
    panel = {}
    for s in PANEL:
        payload = gzip.decompress((settlements / (s + ".json.gz")).read_bytes())
        if hashlib.sha256(payload).hexdigest() != pins["hashes"][s]:
            raise ValueError("changed funding source")
        data = json.loads(payload)
        m = data["marks"]
        if m and [x[0] for x in m] != list(range(BEGIN, END, HOUR)):
            raise ValueError("wrong marks")
        pay = payments(s, data["rates"], {x[0]: x[1] for x in m}, BEGIN, END)
        if any(t % FOUR for t in pay):
            raise ValueError("cannot resolve intrabar settlement")
        d, mask = raw[s, "demo"]
        candles = d.tail(336).copy()
        candles["time"] = list(range(BEGIN, END, FOUR))
        candles["funding"] = [pay.get(t, 0.0) for t in candles.time]
        candles["atr"] = atr14(d).iloc[-336:].to_numpy()
        if not (candles.volume > 0).all():
            raise ValueError("no trades on demo")
        panel[s] = dict(
            spec=rules(pins["filters"][s]),
            bars=list(candles.itertuples(index=False)),
            demo=mask,
            reference=raw[s, "reference"][1],
        )
    return panel


def schedule(panel, k, extra):
    locks = {}
    offers = {}
    for i in range(336 - 18 - 2 - extra):
        t = i + 2 + extra
        choices = []
        for s, p in panel.items():
            b = p["bars"][i]
            choices.append((s, int(p["demo"][k][i]), int(p["reference"][k][i]), b.atr / b.close))
        picked = offer(choices, {s for s in locks if t <= locks[s]})
        if not picked:
            continue
        s, side, confirmed = picked
        p = panel[s]
        spec = p["spec"]
        dist = 2 * p["bars"][i].atr
        entry = p["bars"][t].open
        if 2 * dist >= entry or dist <= 0:
            continue
        size = min(125 / entry, 5 / (dist + 0.002 * (2 * entry + dist)))
        units = Decimal(str(size)) // spec["step"] * spec["step"]
        if eligible(spec, units, entry):
            offers[t] = dict(sym=s, qty=side * float(units), entry=entry, dist=dist, confirmed=confirmed)
            locks[s] = t + 18
    return offers


def step(pos, age, b, stress):
    qty, entry, dist = pos["qty"], pos["entry"], pos["dist"]
    if age:
        f = -qty * b.funding
        pos["funding"] += f * (2 if stress and f < 0 else 1)
    side = 1 if qty > 0 else -1
    stop = entry - side * dist
    target = entry + side * pos.get("reward", 2) * dist
    bad, good = (b.low, b.high) if side == 1 else (b.high, b.low)
    why = None
    price = b.close
    if side * (b.open - stop) <= 0:
        bad = good = price = b.open
        why = "stop"
    elif side * (b.open - target) >= 0:
        bad = good = price = target
        why = "target"
    elif age == 18:
        bad = good = price = b.open
        why = "cap"
    else:
        if side * (good - target) >= 0:
            good = price = target
            why = "target"
        if side * (bad - stop) <= 0:
            bad = price = stop
            why = "stop"
    fee = 0.002 if stress else 0.001

    def mark(px):
        return (px - entry) * qty + pos["funding"] - abs(qty) * (entry + px) * fee

    return (
        mark(bad),
        mark(good),
        dict(net=mark(price), gross=(price - entry) * qty, cost=abs(qty) * (entry + price) * fee, reason=why),
    )


def simulate(panel, orders, kind, stress, *, begin=BEGIN):
    from funding_pressure import Risk
    import datetime

    risk = Risk()
    cash = 5000.0
    rows = []
    active = {}
    for t in range(336):
        if t in orders:
            info = orders[t]
            if kind == "all" or info["confirmed"] == (kind == "confirmed"):
                if any(x["sym"] == info["sym"] for x in active.values()) or len(active) >= 19:
                    raise ValueError("reserved market or risk cap")
                active[t] = dict(info, funding=0.0)
        worst = best = close = cash
        tmp = {}
        for a, pos in active.items():
            low, high, r = step(pos, t - a, panel[pos["sym"]]["bars"][t], stress)
            worst += low
            best += high
            close += r["net"]
            tmp[a] = r
        day = datetime.datetime.fromtimestamp((begin + t * FOUR) / 1000, datetime.UTC).date()
        halt = risk.update(day, close, best, worst)
        for a, r in tmp.items():
            if r["reason"] or halt:
                if not r["reason"]:
                    r["reason"] = "halt"
                pos = active.pop(a)
                rows.append(dict(start=a, end=t, **pos, **r))
                cash += r["net"]
        if halt:
            break
    if active or abs(cash - risk.previous) > 1e-7:
        raise ValueError("cash or inventory disagreement")
    net = [x["net"] for x in rows]
    loss = -sum(x for x in net if x < 0)
    return dict(
        count=len(rows),
        net=sum(net),
        pf=sum(max(v, 0) for v in net) / loss if loss else None,
        halt=risk.halt,
        dd=risk.dd,
        daily=risk.worst_day,
        minus_two=sum(sorted(net)[:-2]),
        halves=[sum(r["net"] for r in rows if r["start"] // 168 == k) for k in (0, 1)],
        **{k: sum(r[k] for r in rows) for k in ("gross", "funding", "cost")},
    ), rows


def check(all_rows, good, bad):
    if len(good) + len(bad) != len(all_rows) or sorted(good + bad, key=lambda r: r["start"]) != sorted(
        all_rows, key=lambda r: r["start"]
    ):
        raise ValueError("changed opportunity or cash path")
    for row in all_rows:
        if abs(row["net"] - row["gross"] - row["funding"] + row["cost"]) > 1e-9:
            raise ValueError("trade cash mismatch")


def passes(cases):
    for r in cases.values():
        v = r["confirmed"]
        if (
            any(x["halt"] for x in r.values())
            or v["count"] < 100
            or (v["pf"] or 0) < 1.2
            or min(v["minus_two"], *v["halves"]) <= 0
            or v["net"] <= max(0, r["all"]["net"], r["discarded"]["net"])
        ):
            return False
    return len(cases) == 4


def study(panel):
    report = {}
    ledger = {}
    for k in RULES:
        scenarios = {}
        for lag in (0, 1):
            orders = schedule(panel, k, lag)
            for stress in (False, True):
                tag = f"lag{lag}_" + ("stress" if stress else "base")
                cases = {}
                logs = {}
                for kind in ("all", "confirmed", "discarded"):
                    cases[kind], logs[kind] = simulate(panel, orders, kind, stress)
                if not any(x["halt"] for x in cases.values()):
                    check(logs["all"], logs["confirmed"], logs["discarded"])
                ledger[k + "_" + tag] = logs
                scenarios[tag] = cases
        report[k] = dict(qualified=passes(scenarios), cases=scenarios)
    return report, ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("funding", type=Path)
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    if args.capture:
        capture(args.funding)
    else:
        report, records = study(dataset(args.root, args.funding))
        if args.ledger:
            args.ledger.write_text(json.dumps(records, allow_nan=False) + "\n")
        print(json.dumps(report, allow_nan=False, indent=2))
