"""Public four-hour demo marks. No account calls."""

from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import time
import requests
from demo_signal_parity import FEEDS, FOUR, END
from demo_cross_fade import PANELS, members

ENDS = {"recent": END, **PANELS}


def parse(raw, end):
    import math
    from types import SimpleNamespace

    data = json.loads(raw)
    if len(data) != 357:
        raise ValueError("incomplete marks")
    bars = []
    for i, row in enumerate(data):
        t = end - (357 - i) * FOUR
        if len(row) != 12 or row[0] != t or row[6] != t + FOUR - 1:
            raise ValueError("misaligned marks")
        o, h, l, c = map(float, row[1:5])
        if not (0 < l <= min(o, c) <= max(o, c) <= h and all(map(math.isfinite, (o, h, l, c)))):
            raise ValueError("mark value")
        bars.append(SimpleNamespace(open=o, high=h, low=l, close=c, time=t))
    return bars


def capture(root):
    root.mkdir(parents=True, exist_ok=True)

    def get(task):
        label, symbol = task
        name = f"{label}-{symbol}.json.gz"
        p = root / name
        end = ENDS[label]
        if not p.exists():
            for attempt in range(3):
                try:
                    r = requests.get(
                        FEEDS["demo"] + "/fapi/v1/markPriceKlines",
                        params=dict(
                            symbol=symbol,
                            startTime=end - 357 * FOUR,
                            endTime=end - 1,
                            interval="4h",
                            limit=357,
                        ),
                        allow_redirects=False,
                        timeout=18,
                    )
                    r.raise_for_status()
                    if r.status_code != 200:
                        raise ValueError("response")
                    raw = r.content
                    parse(raw, end)
                    with p.open("xb") as f:
                        f.write(gzip.compress(raw, mtime=0))
                    break
                except requests.RequestException:
                    if attempt == 2:
                        raise
                    time.sleep(2**attempt)
        raw = gzip.decompress(p.read_bytes())
        parse(raw, end)
        return name, hashlib.sha256(raw).hexdigest()

    with ThreadPoolExecutor(3) as pool:
        pins = dict(
            pool.map(
                get,
                [(label, s) for label in ENDS for s in members("earlier" if label == "recent" else label)],
            )
        )
    with (root / "marks.json").open("x") as f:
        print(json.dumps(pins, sort_keys=True, indent=2), file=f)


if __name__ == "__main__":
    import sys

    capture(Path(sys.argv[1]))
