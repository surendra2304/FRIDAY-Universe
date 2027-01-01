"""Compare bounded decisions with the original scheduler on complete historical windows."""

from pathlib import Path
import sys
import json

from demo_fade_checkpoint import decisions
from demo_cross_fade import HERE, KEY, resize
from demo_agreement import schedule
from demo_cross_fade import load
from demo_fade_validation import HISTORY

meta = json.loads((HERE / "fade_history_files.json").read_bytes())
cases = 0
for label, end in HISTORY.items():
    panel, missing = load(Path(sys.argv[1]), label, meta=meta, end=end)
    if missing:
        continue
    for lag in [0, 1]:
        expected = schedule(panel, KEY, lag)
        for n in [1, 3, 6, 50, 150, 260, 334, 336]:
            small = {
                s: dict(spec=p["spec"], bars=p["bars"][:n], demo={KEY: p["demo"][KEY][:n]}) for s, p in panel.items()
            }
            actual = decisions(small, lag)
            if {r["bar"]: r["arms"] for r in actual if r["state"] == "priced"} != {
                t: r for t, o in expected.items() if t < n and (r := resize(o, panel[o["sym"]]["spec"])) is not None
            }:
                raise ValueError("schedule mismatch")
            cases += 1
print(cases, "passed")
if cases != 32:
    raise ValueError("unexpected historical coverage")
