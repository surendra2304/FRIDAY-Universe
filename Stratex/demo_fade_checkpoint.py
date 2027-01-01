"""Audit closed bars during the sealed demo observation. No P&L or order path."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import gzip
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import requests

from demo_agreement import eligible, offer, rules
from demo_cross_fade import FEEDS, KEY, resize
from demo_fade_validation import (
    ASOF,
    FINAL,
    FOUR,
    HERE,
    PANEL,
    atr14,
    digest,
    directions,
    initial,
    original,
    raw,
)


def check_times(started, received, now):
    if not all(type(t) is int for t in (started, received, now)):
        raise ValueError("bad clock")
    cut = started // FOUR * FOUR
    if not (ASOF < cut < FINAL and started <= received <= now and received < cut + FOUR):
        raise ValueError("unavailable or partial cutoff")
    return cut


def extend(previous, current):
    if set(previous) != set(current):
        raise ValueError("changed universe")
    for s, a in previous.items():
        if len(current[s]) <= len(a) or digest(current[s][: len(a)]) != digest(a):
            raise ValueError("stale or revised candle history")


def decisions(panel, lag):
    """Independent prefix of schedule(). Do not infer any unseen entry price."""
    n = len(next(iter(panel.values()))["bars"])
    if (
        lag not in (0, 1)
        or not 1 <= n <= 336
        or any(len(p["bars"]) != n or len(p["demo"][KEY]) != n for p in panel.values())
    ):
        raise ValueError("misaligned panel")
    locked = {}
    rows = []
    for i in range(min(n, 316 - lag)):
        t = i + 2 + lag
        choices = []
        for s, p in panel.items():
            bar = p["bars"][i]
            choices.append((s, int(p["demo"][KEY][i]), 0, bar.atr / bar.close))
        pick = offer(choices, {s for s, until in locked.items() if t <= until})
        if not pick:
            continue
        s, sign, _ = pick
        candidate = dict(symbol=s, direction=sign, decision_bar=i, bar=t, open_ms=ASOF + (t - 1) * FOUR)
        if t >= n:
            # An earlier unpriced decision may later reserve this symbol.
            rows.append(dict(candidate, state="awaiting_open"))
            continue
        p = panel[s]
        entry = p["bars"][t].open
        width = 2 * p["bars"][i].atr
        spec = p["spec"]
        if not 0 < 2 * width < entry:
            rows.append(dict(candidate, state="invalid_distance"))
            continue
        size = min(125 / entry, 5 / (width + 0.002 * (2 * entry + width)))
        quantity = Decimal(str(size)) // spec["step"] * spec["step"]
        if not eligible(spec, quantity, entry):
            rows.append(dict(candidate, state="ineligible"))
            continue
        locked[s] = t + 18
        info = dict(sym=s, qty=sign * float(quantity), entry=entry, dist=width, confirmed=False)
        arms = resize(info, spec)
        if arms is None:
            rows.append(dict(candidate, state="resize_rejected"))
        else:
            rows.append(dict(candidate, state="priced", arms=arms))
    return rows


def panel_for(bars, filters, cutoff):
    base = original()
    if digest(initial({s: a[:599] for s, a in bars.items()}, filters)) != base["commitment"]:
        raise ValueError("changed original evidence")
    out = {}
    for s in PANEL:
        a = bars[s]
        if len(a) != 599 + (cutoff - ASOF) // FOUR or any(
            len(r) != 12 or r[0] != ASOF + (i - 599) * FOUR or r[6] != r[0] + FOUR - 1 for i, r in enumerate(a)
        ):
            raise ValueError("missing or unclosed candle")
        x = np.array([r[1:6] for r in a], dtype=float)
        o, h, l, c, v = x.T
        if (
            not np.isfinite(x).all()
            or (v < 0).any()
            or (v[598:] <= 0).any()
            or (l <= 0).any()
            or (l > np.minimum(o, c)).any()
            or (h < np.maximum(o, c)).any()
        ):
            raise ValueError("invalid OHLCV")
        d = pd.DataFrame(dict(open=o, high=h, low=l, close=c, volume=v))
        mask = directions(raw, d)[598:]
        d["atr"] = atr14(d)
        out[s] = dict(spec=rules(filters[s]), bars=list(d.iloc[598:].itertuples(index=False)), demo={KEY: mask})
    return out


def report(bars, filters, started, received, previous=None):
    cut = check_times(started, received, int(time.time() * 1000))
    panel = panel_for(bars, filters, cut)
    tail = {s: bars[s][599:] for s in PANEL}
    if previous is not None:
        extend(previous["tail"], tail)
        if previous["received"] > started:
            raise ValueError("out of order")
    return dict(
        started=started,
        received=received,
        closed_through_exclusive=cut,
        initial_commitment=original()["commitment"],
        previous=digest(previous) if previous else None,
        entries_authorized=False,
        status="unscored",
        tail=tail,
        decisions={str(lag): decisions(panel, lag) for lag in (0, 1)},
    )


def verify(root, paths):
    if not paths:
        raise ValueError("supply a checkpoint")
    first = {s: json.loads(gzip.decompress((root / (s + "-demo.json.gz")).read_bytes()))[-599:] for s in PANEL}
    filters = json.loads((HERE / "agreement_files.json").read_text())["filters"]
    prev = None
    for path in paths:
        record = json.loads(path.read_bytes())
        if set(record["tail"]) != set(PANEL):
            raise ValueError("changed membership")
        bars = {s: first[s] + record["tail"][s] for s in PANEL}
        expected = report(bars, filters, record["started"], record["received"], prev)
        if digest(record) != digest(expected):
            raise ValueError("checkpoint mismatch")
        prev = expected
    return prev


def project(info):
    return {
        r["symbol"]: dict(
            status=r["status"],
            filters=[x for x in r["filters"] if x["filterType"] in ("MIN_NOTIONAL", "MARKET_LOT_SIZE", "LOT_SIZE")],
        )
        for r in info
        if r["symbol"] in PANEL and r["contractType"] == "PERPETUAL"
    }


def capture(previous):
    def read(kind, **params):
        r = requests.get(FEEDS["demo"] + "/fapi/v1/" + kind, params=params, timeout=20, allow_redirects=False)
        r.raise_for_status()
        return r.json()

    started = int(time.time() * 1000)
    cut = check_times(started, started, started)

    def collect(s):
        return s, read(
            "klines",
            symbol=s,
            startTime=ASOF - 599 * FOUR,
            endTime=cut - 1,
            interval="4h",
            limit=599 + (cut - ASOF) // FOUR,
        )

    filters = project(read("exchangeInfo")["symbols"])
    with ThreadPoolExecutor(4) as pool:
        bars = dict(pool.map(collect, PANEL))
    return report(bars, filters, started, int(time.time() * 1000), previous)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("history", type=Path, nargs="*")
    parser.add_argument("--append", type=Path)
    args = parser.parse_args()
    checked = verify(args.root, args.history) if args.history else None
    if args.append:
        checked = capture(checked)
        with args.append.open("x") as f:
            json.dump(checked, f, allow_nan=False, sort_keys=True, separators=(",", ":"))
            f.write("\n")
    if checked is None:
        parser.error("supply history or an output path")
    print(digest(checked), json.dumps(checked["decisions"], indent=2))
