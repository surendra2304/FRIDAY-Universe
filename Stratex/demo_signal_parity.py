"""Compare demo/reference public candles. No credentials, account network calls or orders."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import requests

from union_lab import PANEL
import strategy_ha_trend_one_candle_4h as one
import strategy_ha_trend_two_candle_4h as two
import strategy_ichimoku_trend as cloud
import strategy_ichimoku_trend_raw as raw
import strategy_donchian_turtle_n20_b26_4h as don

HERE = Path(__file__).parent
FOUR = 14400000
END = 1798718400000
START = END - 934 * FOUR
FEEDS = {"reference": "https://fapi.binance.com", "demo": "https://demo-fapi.binance.com"}
RULES = {m.__name__.removeprefix("strategy_"): m for m in (one, two, don, raw, cloud)}


def capture(root):
    root.mkdir(parents=True, exist_ok=True)

    def get(job):
        s, k = job
        name = f"{s}-{k}.json.gz"
        path = root / name
        if not path.exists():
            for i in range(3):
                try:
                    resp = requests.get(
                        FEEDS[k] + "/fapi/v1/klines",
                        params=dict(symbol=s, interval="4h", startTime=START, endTime=END - 1, limit=934),
                        timeout=20,
                        allow_redirects=False,
                    )
                    resp.raise_for_status()
                    payload = resp.json()
                    if not isinstance(payload, list):
                        raise ValueError("malformed response")
                    with path.open("xb") as fh:
                        fh.write(gzip.compress(resp.content, mtime=0))
                    break
                except requests.RequestException:
                    if i == 2:
                        raise
                    time.sleep(2 * (i + 1))
        return name, hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()

    with ThreadPoolExecutor(4) as pool:
        pins = dict(pool.map(get, [(s, k) for s in PANEL for k in FEEDS]))
    path = root / "hashes.json"
    with path.open("x") as f:
        json.dump(pins, f, indent=2, sort_keys=True)
        f.write("\n")


def prior(fill):
    pos = (fill - END) // FOUR + 335
    if type(fill) is not int or not 0 <= pos < 336:
        raise ValueError("outside study")
    return pos


def counts(demo, reference):
    n = dict(active=0, same=0, demo_only=0, reference_only=0, opposite=0)
    for a, b in zip(demo, reference, strict=True):
        if a not in (-1, 0, 1) or b not in (-1, 0, 1):
            raise ValueError("invalid signal")
        if a or b:
            n["active"] += 1
            n["same" if a == b else "demo_only" if not b else "reference_only" if not a else "opposite"] += 1
    return n


def frame(payload, *, start=START):
    a = json.loads(payload)
    if len(a) != 934 or any(
        len(r) != 12 or r[0] != start + i * FOUR or r[6] != r[0] + FOUR - 1 for i, r in enumerate(a)
    ):
        raise ValueError("invalid time or row")
    x = np.array([r[1:6] for r in a], float)
    o, h, l, c, v = x.T
    if (
        not np.isfinite(x).all()
        or (v < 0).any()
        or (l <= 0).any()
        or (l > np.minimum(o, c)).any()
        or (h < np.maximum(o, c)).any()
    ):
        raise ValueError("invalid OHLCV")
    return pd.DataFrame(
        dict(timestamp=np.arange(start, start + 934 * FOUR, FOUR) // 1000, open=o, high=h, low=l, close=c, volume=v)
    )


def directions(module, d):
    a, b = module.signal_masks(d)
    if (a & b).any():
        raise ValueError("ambiguous signal")
    return a.to_numpy(int) - b.to_numpy(int)


def matrices(root, save):
    pins = json.loads((HERE / "demo_parity_files.json").read_text())
    names = {f"{s}-{k}.json.gz" for k in FEEDS for s in PANEL}
    if set(pins) != names:
        raise ValueError("cohort mismatch")
    for sym in PANEL:
        group = {}
        for venue in FEEDS:
            name = f"{sym}-{venue}.json.gz"
            payload = gzip.decompress((root / name).read_bytes())
            if hashlib.sha256(payload).hexdigest() != pins[name]:
                raise ValueError("wrong source")
            d = frame(payload)
            data = {}
            for k, module in RULES.items():
                mask = directions(module, d)[-336:]
                for i in (0, 167, 335):
                    if mask[i] != directions(module, d.iloc[i : i + 599])[-1]:
                        raise ValueError("window mismatch")
                data[k] = mask
            if save is not None:
                save[sym, venue] = (d, data)
            group[venue] = (d.tail(336).reset_index(drop=True), data)
        yield sym, group


def study(root, save=None):
    by_rule = {k: Counter() for k in RULES}
    markets = {}
    for sym, group in matrices(root, save):
        demo, a = group["demo"]
        ref, b = group["reference"]
        diff = (demo.close / ref.close - 1).abs() * 10000
        result = {k: counts(a[k], b[k]) for k in RULES}
        for k in RULES:
            by_rule[k].update(result[k])
        markets[sym] = dict(
            comparisons=result,
            zero_demo=int((demo.volume == 0).sum()),
            zero_reference=int((ref.volume == 0).sum()),
            max_close_bps=float(diff.max()),
            median_close_bps=float(diff.median()),
        )
    return dict(entries_authorized=False, observations=336 * len(PANEL), signals=by_rule, markets=markets)


def private_directions(saved, entries):
    """Optional local comparison for one reconciled position episode per first entry."""
    seen = set()
    out = []
    for e in entries:
        s, t, k, side = e["symbol"], e["time"], e["owner"], e["side"]
        if k not in RULES:
            continue
        if (s, t) in seen or s not in PANEL or side not in (-1, 1):
            raise ValueError("ambiguous entry")
        seen.add((s, t))
        i = prior(t)
        row = {}
        for venue in FEEDS:
            d, masks = saved[s, venue]
            window = d.iloc[i : i + 599]
            if window.timestamp.iat[-1] * 1000 + FOUR > t:
                raise ValueError("unclosed price")
            signal = int(directions(RULES[k], window)[-1])
            if signal != masks[k][i]:
                raise ValueError("entry window mismatch")
            row[venue] = signal
        out.append(dict(symbol=s, time=t, owner=k, side=side, **row))
    return out


def attribute(saved, entries, closed_totals):
    """Private only. Net amounts are integer units of 1e-8 USDT. No estimates."""
    matched = private_directions(saved, entries)
    keys = {(v["symbol"], v["time"]): v for v in matched}
    groups = Counter()
    totals = Counter()
    details = Counter()
    for x in entries:
        k = x["owner"]
        if k not in RULES:
            continue
        r = keys[x["symbol"], x["time"]]
        if type(x["open"]) is not bool or type(x["net"]) is not int:
            raise ValueError("unverified episode")
        if x["open"]:
            continue
        tag = (
            "demo_mismatch"
            if r["demo"] != r["side"]
            else "same"
            if r["reference"] == r["side"]
            else "reference_mismatch"
        )
        groups[k] += 1
        totals[k] += x["net"]
        details[tag + "_net"] += x["net"]
        details[tag + "_count"] += 1
    if {k: (groups[k], totals[k]) for k in groups} != closed_totals:
        raise ValueError("closed allocation mismatch")
    return dict(details)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    if args.capture:
        capture(args.root)
    else:
        print(json.dumps(study(args.root), indent=2, allow_nan=False))
