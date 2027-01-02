"""Frozen demo panel selection and public-data collection for mark cost tests."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json, gzip, hashlib, time
import requests
from demo_signal_parity import FEEDS, PANEL, END, FOUR, HERE
from demo_cross_fade import members
from concurrent_carry import DEV, HOLD, REPLICA


def remainder(symbols):
    excluded = set(PANEL) | set(members("additional")) | set(DEV) | set(HOLD) | set(REPLICA)
    for f, key in [("carry_external_calendar.json", "picked"), ("holdout_results.json", "names")]:
        excluded.update(json.loads((HERE / f).read_text())[key])
    return sorted(
        {
            s["symbol"]
            for s in symbols
            if s["status"] == "TRADING"
            and s["contractType"] == "PERPETUAL"
            and s["quoteAsset"] == "USDT"
            and 0 < s["onboardDate"] < 1782864000000
        }
        - excluded
    )[-24:]


def read(kind, **params):
    for attempt in range(3):
        try:
            r = requests.get(
                FEEDS["demo"] + "/fapi/v1/" + kind, params=params, allow_redirects=False, timeout=15
            )
            r.raise_for_status()
            if r.status_code != 200:
                raise ValueError("unexpected status")
            return r.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def capture(root):
    root.mkdir(exist_ok=True, parents=True)

    def cache(name, get):
        path = root / name
        if not path.exists():
            data = get()
            with path.open("xb") as f:
                f.write(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))
        return gzip.decompress(path.read_bytes())

    meta = cache("symbols.gz", lambda: read("exchangeInfo")["symbols"])
    pick = remainder(json.loads(meta))
    if len(pick) != 24:
        raise ValueError("universe")

    def market(s):
        def data():
            def fetch(k, n):
                return read(k, symbol=s, startTime=END - n * FOUR, endTime=END - 1, interval="4h", limit=n)

            return dict(
                bars=fetch("klines", 934),
                marks=fetch("markPriceKlines", 357),
                rates=read("fundingRate", symbol=s, startTime=END - 336 * FOUR, endTime=END - 1, limit=1000),
            )

        return s, hashlib.sha256(cache(s + ".gz", data)).hexdigest()

    with ThreadPoolExecutor(3) as pool:
        pins = dict(pool.map(market, pick))
    with (root / "momentum_files.json").open("x") as f:
        print(json.dumps(dict(meta=hashlib.sha256(meta).hexdigest(), files=pins), indent=2), file=f)


if __name__ == "__main__":
    import sys

    capture(Path(sys.argv[1]))
