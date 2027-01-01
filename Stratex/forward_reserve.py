"""One prospective paired-depth observation. Public demo market data only."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import time

from carry_depth import _book, _vwap
from carry_forward import _times
from demo_pair_watch import VENUES, amount, capture, public, receipt_sum
from paper_funding import DAY, history_window
from reserved_funding import reserved
from concurrent_carry import DEV, HOLD, REPLICA

HERE = Path(__file__).parent
OPEN_DAY = 1798761600000
OPEN_HASH = "97cfcc5883841ed7f66c0e229a15d37be39e2b97fcec4672f4c55ccfe00896d1"


def names():
    base = set(DEV | HOLD) | set(REPLICA)
    other = json.loads((HERE / "carry_external_calendar.json").read_text())["picked"]
    new = json.loads((HERE / "holdout_results.json").read_text())["names"]
    all_names = sorted(base | set(other) | set(new))
    if len(all_names) != 36:
        raise ValueError("changed universe")
    return all_names


def forecast(s, day, rows):
    lo, hi = history_window(day)
    receipt_sum(s, lo, hi, rows, 1)
    buckets = [0.0] * 180
    for r in rows:
        t = r["fundingTime"]
        if type(t) != int:
            raise ValueError("invalid funding time")
        buckets[(t - lo) // (DAY // 6)] = float(r["fundingRate"])
    projection = 10000 * reserved(buckets)
    week = 10000 * sum(min(x, 2 * x) for x in buckets[-42:])
    return dict(forecast_bps=projection, week_bps=week, eligible=projection > 66 and week > 0)


def select(records):
    return sorted(
        [
            s
            for s, v in records.items()
            if v.get("eligible") and v.get("excess", 0) > 0 and "unavailable" not in v
        ],
        key=lambda s: (-records[s]["excess"], s),
    )[:8]


def aggregate(picks, items):
    if len(set(picks)) != len(picks) or len(picks) > 8 or set(items) != set(picks):
        raise ValueError("changed picks")
    if not picks or any("unavailable" in r for r in items.values()):
        return None
    return {
        k: math.fsum(x[k] for x in items.values())
        for k in ("funding", "stressed_funding", "projected_7d", "gross", "fees", "net", "stress_net")
    }


def value(s, x, y, q, rates=None):
    _, start = _times(x)
    end, observed = _times(y)
    if rates is None:
        if x != y:
            raise ValueError("wrong instant")
        funding = adverse = 0.0
    else:
        if not 7 * DAY <= end - start <= 7 * DAY + 3600000:
            raise ValueError("outside observation window")
        funding, adverse = receipt_sum(s, start, end, rates, q)
    a = _vwap(_book(x["spot"], False)["asks"], q)
    b = _vwap(_book(x["futures"], True)["bids"], q)
    c = _vwap(_book(y["spot"], False)["bids"], q)
    d = _vwap(_book(y["futures"], True)["asks"], q)
    if abs(c / d - 1) > 0.01:
        raise ValueError("unwind basis")
    gross = q * ((c - a) + (b - d))
    fee = q * (0.001 * (a + c) + 0.0005 * (b + d))
    stress = gross + adverse - fee - 0.0009 * q * (a + b + c + d)
    return dict(
        qty=q,
        opened=start,
        observed=observed,
        notional=q * a,
        gross=gross,
        fees=fee,
        funding=funding,
        stressed_funding=adverse,
        net=gross + funding - fee,
        stress_net=stress,
        stress_bps=10000 * stress / (q * a),
    )


def open_data():
    if time.time() * 1000 // DAY * DAY != OPEN_DAY:
        raise ValueError("wrong day")
    symbols = names()
    filters = {s: {} for s in symbols}
    for v in VENUES:
        for item in public(v, "exchangeInfo")["symbols"]:
            s = item["symbol"]
            if s in filters and item["status"] == "TRADING":
                use = {"LOT_SIZE", "MARKET_LOT_SIZE", "NOTIONAL" if v == "spot" else "MIN_NOTIONAL"}
                filters[s][v] = {a["filterType"]: a for a in item["filters"] if a["filterType"] in use}
    lo, hi = history_window(OPEN_DAY)

    def fetch(s):
        try:
            return dict(
                filters=filters[s],
                rates=public("futures", "fundingRate", symbol=s, startTime=lo, endTime=hi, limit=1000),
            )
        except Exception as e:
            return dict(unavailable=type(e).__name__)

    with ThreadPoolExecutor(3) as pool:
        items = dict(zip(symbols, pool.map(fetch, symbols)))
    for s in symbols:
        try:
            items[s]["pair"] = capture(s)
        except Exception as e:
            items[s]["unavailable"] = str(e) if type(e) is ValueError else type(e).__name__
    return dict(day=OPEN_DAY, venues=VENUES, records=items)


def assess(snap):
    if snap["venues"] != VENUES or snap["day"] != OPEN_DAY or set(snap["records"]) != set(names()):
        raise ValueError("unexpected sample")
    records = {}
    for s, x in snap["records"].items():
        status = records[s] = {}
        try:
            if "unavailable" in x:
                raise ValueError(x["unavailable"])
            status.update(forecast(s, OPEN_DAY, x["rates"]))
            pair = x["pair"]
            a, b = _times(pair)
            if not OPEN_DAY <= a <= b < OPEN_DAY + DAY:
                raise ValueError("quote day")
            q = amount(s, x["filters"], pair, cap=75)
            r = value(s, pair, pair, q)
            status.update(instant=r, excess=status["forecast_bps"] + r["stress_bps"])
        except (KeyError, ValueError, ArithmeticError, TypeError) as e:
            status["unavailable"] = str(e)
    picks = select(records)
    ready = max((records[s]["instant"]["opened"] + 7 * DAY for s in picks), default=None)
    return dict(orders=0, authorized=False, selected=picks, earliest_ms=ready, records=records)


def save(path, data):
    raw = json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n"
    with path.open("x") as f:
        f.write(raw)


def opening(raw):
    if hashlib.sha256(raw).hexdigest() != OPEN_HASH:
        raise ValueError("changed initial evidence")
    x = json.loads(raw)
    return x, assess(x)


def outcome(raw, latest):
    initial, scores = opening(raw)
    if latest["source"] != OPEN_HASH or set(latest["records"]) != set(scores["selected"]):
        raise ValueError("wrong follow-up")
    result = {}
    for s, y in latest["records"].items():
        try:
            if "unavailable" in y:
                raise ValueError(y["unavailable"])
            row = scores["records"][s]
            x = initial["records"][s]
            q = row["instant"]["qty"]
            z = value(s, x["pair"], y["pair"], q, y["rates"])
            z["projected_7d"] = row["forecast_bps"] * z["notional"] * 7 / 600000
            result[s] = z
        except (ValueError, KeyError, ArithmeticError, TypeError) as e:
            result[s] = dict(unavailable=str(e))
    return dict(orders=0, authorized=False, items=result, aggregate=aggregate(scores["selected"], result))


def follow(raw):
    _, scores = opening(raw)
    ready = scores["earliest_ms"]
    now = time.time_ns() // 1000000
    if not ready or not ready <= now <= ready + 1800000:
        raise ValueError("outside capture window")
    data = {}
    for s in scores["selected"]:
        try:
            p = capture(s)
            t = scores["records"][s]["instant"]["opened"]
            end, _ = _times(p)
            rates = public("futures", "fundingRate", symbol=s, startTime=t + 1, endTime=end, limit=1000)
            data[s] = dict(pair=p, rates=rates)
        except Exception as e:
            data[s] = dict(unavailable=str(e) if type(e) is ValueError else type(e).__name__)
    return dict(source=OPEN_HASH, records=data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--follow", type=Path)
    mode.add_argument("--verify", type=Path)
    opts = parser.parse_args()
    raw = opts.evidence.read_bytes()
    _, scores = opening(raw)
    if opts.follow:
        if opts.follow.exists():
            raise FileExistsError(opts.follow)
        later = follow(raw)
        save(opts.follow, later)
        scores = outcome(raw, later)
    elif opts.verify:
        scores = outcome(raw, json.loads(opts.verify.read_bytes()))
    print(json.dumps(scores, allow_nan=False, indent=2, sort_keys=True))
