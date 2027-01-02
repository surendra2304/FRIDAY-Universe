"""Public Bybit demo market history. No credentials or order methods."""

from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import time
import requests
from concurrent_carry import DEV, HOLD, REPLICA

HOST = "https://api-demo.bybit.com/v5/market/"
START = 1704067200000
END = 1796083200000
BAR = 14400000
NAMES = sorted(set(DEV | HOLD) | set(REPLICA))


def fetch(kind, s, **params):
    if kind not in ("funding/history", "kline", "mark-price-kline", "instruments-info") or s not in NAMES:
        raise ValueError("unexpected request")
    for i in range(4):
        time.sleep(0.18)
        try:
            r = requests.get(
                HOST + kind,
                params=dict(category="linear", symbol=s, **params),
                timeout=15,
                allow_redirects=False,
            )
            r.raise_for_status()
            obj = r.json()
            if r.status_code != 200 or obj["retCode"] != 0 or obj["result"]["category"] != "linear":
                raise ValueError("unexpected public response")
            section = obj["result"]
            if section.get("symbol", s) != s:
                raise ValueError("wrong market")
            return section["list"]
        except requests.RequestException:
            if i == 3:
                raise
            time.sleep(3 * (i + 1))


def divergence(s, rates):
    ticks = range(START, END, 2 * BAR)
    if not rates or any(r["symbol"] != s for r in rates):
        raise ValueError("missing or foreign receipts")
    for i in range(max(len(ticks), len(rates))):
        obs = int(rates[i]["fundingRateTimestamp"]) if i < len(rates) else None
        expected = ticks[i] if i < len(ticks) else None
        if expected != obs:
            return dict(index=i, observed=obs, expected=expected)
    return None


def capture(root):
    root.mkdir(exist_ok=True, parents=True)

    def collect(s):
        path = root / (s + ".gz")
        if not path.exists():
            rates = []
            for start in range(START, END, 360 * BAR):
                chunk = fetch(
                    "funding/history", s, startTime=start, endTime=min(start + 360 * BAR, END) - 1, limit=200
                )
                rates.extend(reversed(chunk))
                if chunk and len(chunk) != 180 and start + 360 * BAR < END:
                    break
            out = dict(rates=rates)
            if not divergence(s, rates):
                (info,) = fetch("instruments-info", s)
                out["info"] = info
                for k in ("kline", "mark-price-kline"):
                    rows = []
                    for start in range(START, END, 1000 * BAR):
                        rows.extend(
                            reversed(
                                fetch(
                                    k,
                                    s,
                                    start=start,
                                    end=min(start + 1000 * BAR, END) - 1,
                                    interval="240",
                                    limit=1000,
                                )
                            )
                        )
                    out[k] = rows
            with path.open("xb") as f:
                f.write(gzip.compress(json.dumps(out, separators=(",", ":")).encode(), mtime=0))
        data = gzip.decompress(path.read_bytes())
        print(s, len(json.loads(data)["rates"]), flush=True)
        return s, hashlib.sha256(data).hexdigest()

    with ThreadPoolExecutor(3) as pool:
        manifest = dict(pool.map(collect, NAMES))
    with (root / "perpetual_files.json").open("x") as f:
        print(json.dumps(manifest, indent=2), file=f)


if __name__ == "__main__":
    import sys

    capture(Path(sys.argv[1]))
