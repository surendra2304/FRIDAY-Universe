"""Collect public records only. No credentials or exchange state changes."""

from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).parent
BEGIN = 1704067200000
END = 1798761600000
BAR = 14400000
URLS = dict(
    spot="https://api.binance.com/api/v3/klines",
    future="https://fapi.binance.com/fapi/v1/klines",
    mark="https://fapi.binance.com/fapi/v1/markPriceKlines",
    rates="https://fapi.binance.com/fapi/v1/fundingRate",
)


def symbols():
    meta = json.loads((HERE / "carry_external_filters.json").read_text())
    prev = json.loads((HERE / "carry_external_calendar.json").read_text())
    names = sorted(set(meta) - set(prev["picked"]) - set(prev["excluded"]))
    if len(names) != 11:
        raise ValueError("unexpected universe")
    return names


def mismatch(s, rows, *, start=BEGIN, stop=END):
    if not rows or any(
        x["symbol"] != s or type(x["fundingTime"]) != int or not math.isfinite(float(x["fundingRate"]))
        for x in rows
    ):
        raise ValueError("invalid receipts")
    ticks = range(start, stop, 2 * BAR)
    for i in range(max(len(rows), len(ticks))):
        actual = rows[i]["fundingTime"] if i < len(rows) else None
        expected = ticks[i] if i < len(ticks) else None
        if expected is None or actual is None or not 0 <= actual - expected < 1000:
            return dict(index=i, expected=expected, observed=actual)
    return None


def prices(rows, *, start=BEGIN, stop=END):
    ticks = range(start, stop, BAR)
    if len(rows) != len(ticks) or any(
        len(r) != 12 or r[0] != t or r[6] != t + BAR - 1 for t, r in zip(ticks, rows)
    ):
        raise ValueError("incomplete candles")
    a = np.array([r[1:5] for r in rows], float)
    o, h, l, c = a.T
    if (
        not np.isfinite(a).all()
        or a.min() <= 0
        or (np.maximum(o, c) > h).any()
        or (np.minimum(o, c) < l).any()
    ):
        raise ValueError("bad candle")
    return pd.DataFrame(dict(open_time=ticks, open=o, high=h, low=l, close=c))


def collect(job, *, start=BEGIN, stop=END):
    root, s, k = job
    name = f"{s}-{k}.json.gz"
    dest = root / name
    if not dest.exists():
        data = []
        # Bound each request to 960 four-hour candles or 720 eight-hour settlements.
        span = BAR * (1440 if k == "rates" else 960)
        for t in range(start, stop, span):
            end = min(t + span, stop)
            params = dict(symbol=s, startTime=t, endTime=end - 1, limit=1000)
            if k != "rates":
                params["interval"] = "4h"
            for attempt in range(4):
                try:
                    r = requests.get(URLS[k], params=params, timeout=22, allow_redirects=False)
                    r.raise_for_status()
                    if r.status_code != 200:
                        raise ValueError("unexpected response")
                    batch = r.json()
                    if not isinstance(batch, list):
                        raise ValueError("invalid page")
                    break
                except requests.RequestException:
                    if attempt == 3:
                        raise
                    time.sleep(3 * 2**attempt)
            data.extend(batch)
            time.sleep(0.10)
        if k == "rates":
            mismatch(s, data, start=start, stop=stop)
        else:
            prices(data, start=start, stop=stop)
        with dest.open("xb") as f:
            f.write(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))
    raw = gzip.decompress(dest.read_bytes())
    return name, hashlib.sha256(raw).hexdigest()


def capture(root):
    root.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(3) as pool:
        hashes = dict(pool.map(collect, [(root, s, "rates") for s in symbols()]))
        valid = [
            s
            for s in symbols()
            if not mismatch(s, json.loads(gzip.decompress((root / f"{s}-rates.json.gz").read_bytes())))
        ]
        print("Eligible", len(valid), flush=True)
        hashes.update(pool.map(collect, [(root, s, k) for s in valid for k in ("spot", "mark", "future")]))
    with (root / "holdout_sources.json").open("x") as dest:
        print(json.dumps(hashes, sort_keys=True, indent=2), file=dest)


if __name__ == "__main__":
    import sys

    capture(Path(sys.argv[1]))
