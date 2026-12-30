"""FU-X156. Reconcile synchronized one-minute risk bounds for flagged hedges."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor

import numpy as np

URLS = {"spot": "https://api.binance.com/api/v3/klines", "futures": "https://fapi.binance.com/fapi/v1/klines"}


def validate(rows, start, parent):
    if len(rows) != 240 or any(
        len(row) != 5 or type(row[0]) is not int or row[0] != start + i * 60000 for i, row in enumerate(rows)
    ):
        raise ValueError("minute gap or duplicate")
    values = np.asarray([row[1:] for row in rows], dtype=float)
    op, hi, lo, close = values.T
    if (
        not np.isfinite(values).all()
        or values.min() <= 0
        or (hi < np.maximum(op, close)).any()
        or (lo > np.minimum(op, close)).any()
    ):
        raise ValueError("invalid minute")
    if not np.array_equal([op[0], hi.max(), lo.min(), close[-1]], parent):
        raise ValueError("minute OHLC disagrees with parent")
    return values


def bounds(cash, held, start, parents, sc, fc, source):
    if hasattr(source, "prepare"):
        source.prepare(start, held)
    best = np.full(240, cash, dtype=float)
    worst = best.copy()
    for s, h in held.items():
        spot, futures = source(s, start, parents[s])
        fixed = h["funding"] - h["opening"] + h["units"] * (h["future"] - h["spot"])
        best += fixed + h["units"] * (spot[:, 1] * (1 - sc) - futures[:, 2] * (1 + fc))
        worst += fixed + h["units"] * (spot[:, 2] * (1 - sc) - futures[:, 1] * (1 + fc))
    return float(best.max()), float(worst.min())


class Archive:
    def __init__(self, root, pinned):
        self.root = root
        self.pinned = pinned
        self.seen = {}

    def fetch(self, key):
        import requests

        symbol, start, leg = key
        name = f"{symbol}-{start}-{leg}.json.gz"
        dest = self.root / name
        if not dest.exists():
            if self.pinned is not None:
                raise ValueError("missing archived minute data: " + name)
            r = requests.get(
                URLS[leg],
                params=dict(
                    symbol=symbol, startTime=start, endTime=start + 14400000 - 1, limit=240, interval="1m"
                ),
                timeout=20,
            )
            r.raise_for_status()
            data = [row[:5] for row in r.json()]
            if len(data) != 240:
                raise ValueError("truncated public history: " + name)
            payload = json.dumps(data, separators=(",", ":")).encode()
            with dest.open("xb") as f:
                f.write(gzip.compress(payload, mtime=0))

    def prepare(self, start, held):
        pending = [
            (s, start, k) for s in held for k in URLS if not (self.root / f"{s}-{start}-{k}.json.gz").exists()
        ]
        if pending:
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(self.fetch, pending))

    @lru_cache(maxsize=500)
    def read(self, name, parent, start):
        payload = gzip.decompress((self.root / name).read_bytes())
        digest = hashlib.sha256(payload).hexdigest()
        if self.pinned is not None and self.pinned.get(name) != digest:
            raise ValueError("unexpected minute digest: " + name)
        self.seen[name] = digest
        return validate(json.loads(payload), start, parent)

    def __call__(self, s, start, bar):
        values = []
        for leg, prefix in (("spot", "spot_"), ("futures", "")):
            parent = tuple(getattr(bar, prefix + k) for k in ("open", "high", "low", "close"))
            name = f"{s}-{start}-{leg}.json.gz"
            try:
                values.append(self.read(name, parent, start))
            except ValueError as exc:
                raise ValueError(name + ": " + str(exc)) from exc
        return values


if __name__ == "__main__":
    from concurrent_carry import study

    cli = argparse.ArgumentParser()
    cli.add_argument("prices", type=Path)
    cli.add_argument("minutes", type=Path)
    cli.add_argument("report", type=Path)
    cli.add_argument("--capture", action="store_true")
    cli.add_argument("--small", action="store_true")
    args = cli.parse_args()
    manifest = Path(__file__).with_name(
        "small_minute_files.json" if args.small else "concurrent_minute_files.json"
    )
    args.minutes.mkdir(parents=True, exist_ok=True)
    src = Archive(args.minutes, None if args.capture else json.loads(manifest.read_text()))
    report, ledger = study(args.prices, source=src, small=args.small)
    if args.capture:
        with manifest.open("x") as f:
            json.dump(src.seen, f, sort_keys=True, indent=2)
            f.write("\n")
    elif src.pinned != src.seen:
        raise ValueError("minute coverage changed")
    args.report.write_text(json.dumps(report, allow_nan=False, indent=2) + "\n")
    args.report.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in ledger))
