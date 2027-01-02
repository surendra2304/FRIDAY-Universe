"""Collect prior-cycle public inputs using the same closed price checks."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from functools import partial
from holdout_source import collect, BEGIN
from concurrent_carry import REPLICA

EARLY = 1609459200000


def capture(root):
    root.mkdir(exist_ok=True, parents=True)
    jobs = [(root, s, k) for s in sorted(REPLICA) for k in ("future", "mark", "rates")]
    jobs.append((root, "BTCUSDT", "future"))
    with ThreadPoolExecutor(3) as pool:
        pins = dict(pool.map(partial(collect, start=EARLY, stop=BEGIN), jobs))
    with (root / "previous_files.json").open("x") as f:
        print(json.dumps(pins, indent=2), file=f)


if __name__ == "__main__":
    import sys

    capture(Path(sys.argv[1]))
