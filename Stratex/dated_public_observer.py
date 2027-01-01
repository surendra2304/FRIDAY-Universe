"""Bounded public demo checkpoint collection and one mature directional control.

The default invocation only examines existing evidence. --run waits for due
observations without scheduling services or interacting with an account.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time

import requests

from demo_fade_checkpoint import capture, verify
from demo_fade_validation import FOUR, HERE, digest
from matched_control import replay
from prospective_control import run

ANCHOR = HERE / "research/jan01_forward/fade.json"
ANCHOR_HASH = "ff6761ace365c74e6227baf747ea6b4ae37e4eccc9284a5ef479eb9b29a1e022"
FIRST = int(datetime(2027, 1, 1, 12, tzinfo=timezone.utc).timestamp()) * 1000
END = FIRST + 5 * FOUR
TARGETS = tuple(range(FIRST, END + 1, FOUR))
READY = END + 16 * 60000
EXPIRES = END + 2 * 3600000


def now():
    return time.time_ns() // 1000000


def stamp(t):
    return datetime.fromtimestamp(t / 1000, timezone.utc).isoformat()


def plan(t, seen, scored):
    if type(t) is not int or any(k not in TARGETS or k + 120000 > t for k in seen) or (scored and t < READY):
        raise ValueError("invalid collection history")
    if t >= EXPIRES:
        return ("done" if scored and set(seen) == set(TARGETS) else "expired", EXPIRES)
    if t >= READY + 60000 and not scored:
        return "score", READY
    for k in TARGETS:
        if k not in seen and k + FOUR > t:
            if t < k + 120000:
                return "wait", k + 120000
            return "capture", k
    if not scored:
        return "wait", READY + 60000
    return ("done" if set(seen) == set(TARGETS) else "incomplete", t)


def publish(path, data):
    """Commit a complete record atomically on the same filesystem, without replacing evidence."""
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w") as f:
        json.dump(data, f, sort_keys=True, allow_nan=False, separators=(",", ":"))
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name, path)


def check_history(archive, directory):
    if hashlib.sha256(ANCHOR.read_bytes()).hexdigest() != ANCHOR_HASH:
        raise ValueError("wrong initial checkpoint")
    candidates = {directory / f"bar-{k}.json": k for k in TARGETS}
    if set(directory.glob("bar-*.json")) - set(candidates):
        raise ValueError("unexpected checkpoint")
    paths = []
    seen = []
    for path, k in candidates.items():
        if path.exists():
            doc = json.loads(path.read_bytes())
            if doc["closed_through_exclusive"] != k or not k + 120000 <= doc["started"] <= doc["received"] < EXPIRES:
                raise ValueError("wrong checkpoint window")
            paths.append(path)
            seen.append(k)
    return verify(archive, [ANCHOR, *paths]), seen


def score(directory):
    with tempfile.TemporaryDirectory(dir=directory) as stage:
        path = Path(stage) / "score.json"
        run(output=path, window="jan01")
        replay(path, window="jan01")
        if now() >= EXPIRES:
            raise ValueError("control outside collection window")
        publish(directory / "control.json", json.loads(path.read_bytes()))


def step(archive, directory):
    checkpoint, seen = check_history(archive, directory)
    path = directory / "control.json"
    if run(window="jan01")["ready_at"] != stamp(READY):
        raise ValueError("changed control date")
    if path.exists():
        replay(path, window="jan01")
        observed = datetime.fromisoformat(json.loads(path.read_bytes())["observed"])
        if not READY + 60000 <= observed.timestamp() * 1000 < EXPIRES:
            raise ValueError("control was not captured in this run window")
    what, k = plan(now(), set(seen), path.exists())
    if what == "capture":
        mark = capture(checkpoint)
        if (
            mark["closed_through_exclusive"] != k
            or mark["received"] >= EXPIRES
            or mark["previous"] != digest(checkpoint)
            or mark["entries_authorized"] is not False
        ):
            raise ValueError("unsealed checkpoint")
        publish(directory / f"bar-{k}.json", mark)
    elif what == "score":
        score(directory)
    return what, k


def observe(archive, directory, active):
    if not active:
        _, seen = check_history(archive, directory)
        found = (directory / "control.json").exists()
        if found:
            replay(directory / "control.json", window="jan01")
        what, k = plan(now(), set(seen), found)
        print(
            json.dumps(dict(next_action=what, at=stamp(k), captured=[stamp(x) for x in seen], control=found, orders=0))
        )
        return
    directory.mkdir(exist_ok=True, parents=True)
    attempts = 0
    while True:
        try:
            what, k = step(archive, directory)
        except requests.RequestException as error:
            attempts += 1
            if attempts > 3 or now() >= EXPIRES:
                raise
            delay = min(60000 * 2 ** (attempts - 1), EXPIRES - now())
            print(stamp(now()), type(error).__name__, "retry in seconds", delay / 1000, flush=True)
            time.sleep(max(0, delay) / 1000)
            continue
        print(stamp(now()), what, stamp(k), flush=True)
        attempts = 0
        if what in ("done", "incomplete", "expired"):
            return
        if what == "wait":
            time.sleep(max(0, k - now()) / 1000)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("directory", type=Path)
    cli.add_argument("--run", action="store_true")
    args = cli.parse_args()
    observe(args.archive, args.directory, args.run)
