"""UTP-141 probe: missed scheduler window stays incomplete through recovery.

Fake clock, isolated store. Normal window completes, next window is skipped
(scheduler down), recovery run completes under its own window id. The missed
window must stay explicitly missing, counts measured, no duplicate runs.
Run: python3 docs/collaboration/UTP-141-PROBE.py  (from repo root or anywhere)
"""
import importlib.util
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "window_ledger", ROOT / "Futuris/futuris/infra/window_ledger.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

checks = []
def check(name, cond):
    checks.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name)

with tempfile.TemporaryDirectory() as td:
    path = pathlib.Path(td) / "ledger.json"
    led = mod.WindowLedger(path)
    # windows: w1 [0,60) normal, w2 [60,120) skipped, w3 [120,180) recovery
    for wid, s, e in (("w1", 0, 60), ("w2", 60, 120), ("w3", 120, 180)):
        led.expect(wid, s, e)
    r1 = led.complete("w1", output_count=7, run_started_at=5, run_finished_at=9)
    check("normal window completed with measured count",
          r1["status"] == "completed" and r1["output_count"] == 7)
    # clock jumps past w2 (downtime), sweep at t=125 during recovery
    missed = led.sweep(now=125)
    check("skipped window marked missed", [m["window_id"] for m in missed] == ["w2"])
    r3 = led.complete("w3", output_count=4, run_started_at=126, run_finished_at=130)
    check("recovery records own output/timestamps",
          r3["status"] == "completed" and r3["output_count"] == 4
          and r3["run_started_at"] == 126)
    cov = led.coverage()
    check("missed stays explicitly missing after recovery",
          cov["missed"] == 1 and cov["missed_window_ids"] == ["w2"]
          and cov["complete"] is False)
    check("measured counts only from completed windows",
          cov["measured_output_count"] == 11 and cov["completed"] == 2)
    # late completion attempt for missed window is refused, not rewritten
    try:
        led.complete("w2", output_count=99, run_started_at=131, run_finished_at=132)
        check("missed window cannot be backfilled", False)
    except mod.WindowConflictError:
        check("missed window cannot be backfilled", True)
    check("coverage unchanged after backfill attempt",
          led.coverage()["measured_output_count"] == 11)
    # replay of completed window: original receipt, no duplicate run
    replay = led.complete("w3", output_count=4, run_started_at=140, run_finished_at=141)
    check("replay returns original, no duplicate",
          replay["run_started_at"] == 126 and led.coverage()["completed"] == 2)
    # restart: reload from disk, missed still missing
    led2 = mod.WindowLedger(path)
    check("missed survives restart/reload",
          led2.get("w2")["status"] == "missed" and led2.coverage() == cov)
    # two instances on one file: no lost update
    other = mod.WindowLedger(path)
    other.expect("w4", 180, 240)
    check("two instances no lost update",
          led.get("w4") is not None and other.get("w2")["status"] == "missed")
    # overlapping window refused (no double-counted output)
    try:
        led.expect("overlap", 0, 60)
        check("overlapping window refused", False)
    except mod.WindowConflictError:
        check("overlapping window refused", True)
    # huge count / absurd finish refused, window stays expected
    try:
        led.complete("w4", output_count=10**400,
                     run_started_at=181, run_finished_at=1e308)
        check("huge count/finish refused", False)
    except ValueError:
        check("huge count/finish refused",
              led.get("w4")["status"] == "expected")
    # fabricated persisted completed record (no integrity) rejected
    import json as _json
    fab = pathlib.Path(td) / "fab.json"
    fab.write_text(_json.dumps({"schema": mod.SCHEMA, "windows": {"w9": {
        "window_id": "w9", "start": 0, "end": 60, "status": "completed",
        "output_count": 999, "run_started_at": 5, "run_finished_at": 6}}}))
    try:
        mod.WindowLedger(fab)
        check("fabricated persisted record rejected", False)
    except mod.WindowLedgerUnavailableError:
        check("fabricated persisted record rejected", True)
    # surrogate / unbounded window id refused, never echoed
    try:
        led.expect("\ud800x", 240, 300)
        check("surrogate window id refused", False)
    except ValueError:
        check("surrogate window id refused", True)
    # corrupt store never reloads as empty/complete
    path.write_text("{corrupt", encoding="utf-8")
    try:
        mod.WindowLedger(path)
        check("corrupt ledger typed failure", False)
    except mod.WindowLedgerUnavailableError:
        check("corrupt ledger typed failure", True)

passed = sum(1 for _, ok in checks if ok)
print(f"{passed}/{len(checks)} PASS")
raise SystemExit(0 if passed == len(checks) else 1)
