from pathlib import Path
import json
import sqlite3
import subprocess
import sys
import tempfile
import time

python, script = map(str, sys.argv[1:])
script = str(Path(script).resolve())
with tempfile.TemporaryDirectory() as scratch:
    state = Path(scratch) / "state"
    period = 10
    command = [python, script, "--stage-state", str(state), "--period", str(period)]
    def rows():
        try:
            with sqlite3.connect((state / "receipts.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
                return db.execute("SELECT slot,lane,status,attempts FROM receipt ORDER BY slot,lane").fetchall()
        except sqlite3.Error:
            return []
    def wait(predicate):
        end = time.monotonic() + 25
        while time.monotonic() < end:
            if predicate():
                return
            time.sleep(0.04)
        raise AssertionError(rows())
    def good_four():
        r = rows()
        return len(r) >= 4 and all(x[2] == "passed" for x in r)
    with (Path(scratch) / "worker.log").open("w") as log:
        proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        try:
            wait(lambda: len(rows()) >= 2 and all(r[2] in ("passed","failed") for r in rows()))
            assert all(x[2] == "passed" for x in rows()), rows()
            duplicate = subprocess.run(command + ["--once"], capture_output=True, text=True, timeout=5)
            assert duplicate.returncode == 3, duplicate
            wait(good_four)
        finally:
            proc.terminate()
            proc.wait(timeout=15)
    before = rows()
    restarted = subprocess.run(command + ["--once"], capture_output=True, text=True, timeout=10)
    assert restarted.returncode == 0, restarted
    after = rows()
    assert after[:len(before)] == before
    assert all(x[2:] == ("passed", 1) for x in after)
    print(json.dumps({"unattended_slots": sorted({x[0] for x in before}), "receipts": after,
                      "second_worker_rejected": True, "restart_duplicate_receipts": 0}))
