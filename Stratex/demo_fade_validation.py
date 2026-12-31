"""Freeze and verify a paper-only demo market observation. No order interface."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import time

from demo_agreement import END, FOUR, HERE, PANEL, atr14, offer
from demo_cross_fade import capture, load, study, KEY
from demo_signal_parity import frame, raw, directions

ASOF = END
FIRST = ASOF + FOUR
WINDOW = 336 * FOUR
FINAL = ASOF - FOUR + WINDOW
HISTORY = {f"earlier_{i}": ASOF - i * WINDOW for i in range(2, 6)}
SEAL = HERE / "demo_fade_forward.json"


def timing(now, phase):
    if type(now) is int and (
        (phase == "freeze" and ASOF <= now < FIRST) or (phase == "score" and now >= FINAL)
    ):
        return True
    raise ValueError("outside allowed window")


def digest(raw):
    return hashlib.sha256(
        json.dumps(raw, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def rules_digest():
    paths = (
        "demo_agreement.py",
        "demo_signal_parity.py",
        "demo_cross_fade.py",
        "funding_pressure.py",
        "lot_replay.py",
        "strategy_ichimoku_trend_raw.py",
        "config_strategy.py",
        "union_lab.py",
    )
    return {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in paths}


def initial(inputs, filters):
    if set(inputs) != set(PANEL) or set(filters) != set(PANEL):
        raise ValueError("missing or changed membership")
    hashes = {}
    offers = []
    for sym in PANEL:
        bars = inputs[sym]
        if len(bars) != 599 or any(
            b[0] != ASOF + (i - 599) * FOUR or b[6] != b[0] + FOUR - 1 for i, b in enumerate(bars)
        ):
            raise ValueError("incomplete or premature candles")
        hashes[sym] = digest(bars)
        import pandas as pd

        d = pd.DataFrame(
            [[float(x) for x in row[1:6]] for row in bars], columns=["open", "high", "low", "close", "volume"]
        )
        signal = int(directions(raw, d)[-1])
        ratio = float(atr14(d).iat[-1] / d.close.iat[-1])
        if signal:
            offers.append((sym, signal, 0, ratio))
    choice = offer(offers, set())
    return dict(
        candles=hashes,
        filters=digest(filters),
        rule_files=rules_digest(),
        ranked=sorted(offers, key=lambda x: (-x[3], x[0])),
        first=choice[0] if choice else None,
        raw_direction=choice[1] if choice else 0,
        start=FIRST,
        grid_end=FINAL,
        entries_authorized=False,
    )


def prepare_inputs(root):
    pins = json.loads((HERE / "demo_parity_files.json").read_text())
    filters = json.loads((HERE / "agreement_files.json").read_text())["filters"]
    candles = {}
    for s in PANEL:
        key = s + "-demo.json.gz"
        payload = gzip.decompress((root / key).read_bytes())
        if hashlib.sha256(payload).hexdigest() != pins[key]:
            raise ValueError("wrong demo capture")
        frame(payload)
        candles[s] = json.loads(payload)[-599:]
    return initial(candles, filters)


def freeze(root):
    issued = int(time.time() * 1000)
    timing(issued, "freeze")
    record = prepare_inputs(root)
    now = int(time.time() * 1000)
    timing(now, "freeze")
    return dict(prepared=issued, sealed=now, commitment=digest(record), record=record)


def original():
    contents = SEAL.read_bytes()
    if (
        hashlib.sha256(contents).hexdigest()
        != "f48cb7573939aafd4ee49ec8c5f6e23aac6f78f5f995f5174ce301534e61486b"
    ):
        raise ValueError("changed published seal")
    base = json.loads(contents)
    timing(base["prepared"], "freeze")
    timing(base["sealed"], "freeze")
    if base["prepared"] > base["sealed"] or digest(base["record"]) != base["commitment"]:
        raise ValueError("invalid original commitment")
    if base["record"]["rule_files"] != rules_digest():
        raise ValueError("changed rules")
    return base


def score(root):
    timing(int(time.time() * 1000), "score")
    base = original()
    pins = json.loads((root / "pins.json").read_text())
    panel, missing = load(root, "forward", meta=pins, end=FINAL)
    if missing or set(panel) != set(PANEL):
        raise ValueError("incomplete outcome evidence")
    first = {}
    for s in PANEL:
        path = root / ("forward-" + s + ".json.gz")
        first[s] = json.loads(gzip.decompress(path.read_bytes()))["bars"][:599]
    trusted = initial(first, pins["filters"])
    if digest(trusted) != base["commitment"]:
        raise ValueError("changed initial evidence, rules or filters")
    report, ledger = study(panel, missing, FINAL)
    return dict(entries_authorized=False, status="paper_only", results=report), ledger


def history(root):
    pins = json.loads((HERE / "fade_history_files.json").read_text())
    out = {}
    ledger = {}
    for label, end in HISTORY.items():
        panel, missing = load(root, label, meta=pins, end=end)
        if missing:
            out[label] = dict(status="incomplete", markets=len(panel), unavailable=missing, qualified=False)
            ledger[label] = {}
        else:
            out[label], ledger[label] = study(panel, missing, end)
    return out, ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "command", choices=("freeze", "verify", "collect-history", "history", "collect-forward", "score")
    )
    cli.add_argument("root", type=Path)
    cli.add_argument("--ledger", type=Path)
    args = cli.parse_args()
    if args.command == "freeze":
        sealed = freeze(args.root)
        with SEAL.open("x") as f:
            json.dump(sealed, f, indent=2, allow_nan=False)
            f.write("\n")
    elif args.command == "verify":
        original_record = original()
        if digest(prepare_inputs(args.root)) != original_record["commitment"]:
            raise ValueError("changed input")
        print("Verified initial paper evidence. No outcome scored.")
    elif args.command == "collect-history":
        capture(args.root, windows=HISTORY)
    elif args.command == "collect-forward":
        timing(int(time.time() * 1000), "score")
        capture(args.root, windows={"forward": FINAL})
    else:
        report, trades = (history if args.command == "history" else score)(args.root)
        if args.ledger:
            args.ledger.write_text(json.dumps(trades, allow_nan=False) + "\n")
        print(json.dumps(report, allow_nan=False, indent=2))
