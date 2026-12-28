"""Record a bounded sequence of public demo books, no order or account interface."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import time

import requests

from demo_pair_watch import capture, limits, SYMBOLS, VENUES


def record(target):
    with target.open("x") as out, ThreadPoolExecutor(max_workers=2) as pool:
        header = dict(venues=VENUES, filters=limits(), mode="OBSERVATION_ONLY", period_ms=3000, samples=36)
        print(json.dumps(header, allow_nan=False), file=out, flush=True)
        start = time.monotonic()
        for i in range(36):
            time.sleep(max(0.0, start + 3 * i - time.monotonic()))
            work = {s: pool.submit(capture, s) for s in SYMBOLS}
            pair = {}
            for s, task in work.items():
                try:
                    pair[s] = task.result()
                except (ValueError, KeyError, requests.RequestException) as exc:
                    pair[s] = dict(unavailable=type(exc).__name__)
            print(json.dumps(dict(index=i, pairs=pair), allow_nan=False), file=out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    record(parser.parse_args().target)
