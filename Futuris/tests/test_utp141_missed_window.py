"""UTP-141 regression: missed scheduler window stays incomplete through recovery."""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "window_ledger", ROOT / "Futuris/futuris/infra/window_ledger.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _ledger(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    for wid, s, e in (("w1", 0, 60), ("w2", 60, 120), ("w3", 120, 180)):
        led.expect(wid, s, e)
    return led


def test_missed_window_stays_missing_after_recovery(tmp_path):
    led = _ledger(tmp_path)
    led.complete("w1", output_count=7, run_started_at=5, run_finished_at=9)
    assert [m["window_id"] for m in led.sweep(now=125)] == ["w2"]
    led.complete("w3", output_count=4, run_started_at=126, run_finished_at=130)
    cov = led.coverage()
    assert cov["missed_window_ids"] == ["w2"] and cov["complete"] is False
    assert cov["measured_output_count"] == 11 and cov["completed"] == 2
    assert led.get("w2")["output_count"] is None


def test_missed_window_cannot_be_backfilled(tmp_path):
    led = _ledger(tmp_path)
    led.sweep(now=121)
    with pytest.raises(mod.WindowConflictError):
        led.complete("w2", output_count=1, run_started_at=122, run_finished_at=123)
    assert led.get("w2")["status"] == "missed"


def test_replay_no_duplicate_and_restart(tmp_path):
    led = _ledger(tmp_path)
    led.complete("w1", output_count=3, run_started_at=1, run_finished_at=2)
    replay = led.complete("w1", output_count=3, run_started_at=50, run_finished_at=51)
    assert replay["run_started_at"] == 1
    led.sweep(now=200)
    again = mod.WindowLedger(tmp_path / "ledger.json")
    assert again.coverage()["missed_window_ids"] == ["w2", "w3"]
    assert again.coverage()["measured_output_count"] == 3


def test_conflicting_bounds_and_corrupt_store(tmp_path):
    led = _ledger(tmp_path)
    with pytest.raises(mod.WindowConflictError):
        led.expect("w1", 0, 61)
    assert led.expect("w1", 0, 60)["status"] == "expected"  # idempotent
    (tmp_path / "ledger.json").write_text("{bad", encoding="utf-8")
    with pytest.raises(mod.WindowLedgerUnavailableError):
        mod.WindowLedger(tmp_path / "ledger.json")


def test_unknown_window_and_bad_count(tmp_path):
    led = _ledger(tmp_path)
    with pytest.raises(KeyError):
        led.complete("nope", output_count=1, run_started_at=0, run_finished_at=1)
    with pytest.raises(ValueError):
        led.complete("w1", output_count=-1, run_started_at=0, run_finished_at=1)


def test_m16_fabricated_persisted_and_bad_bounds_rejected(tmp_path):
    import json
    led = _ledger(tmp_path)
    assert mod.WindowLedger(tmp_path / "empty.json").coverage()["complete"] is False
    for bad in (True, float("nan"), float("inf"), "1"):
        with pytest.raises(ValueError):
            led.expect("wx", bad, 999)
    for started in (-1, 60, 1000, float("nan"), "1", True):
        with pytest.raises(ValueError):
            led.complete("w1", output_count=1, run_started_at=started, run_finished_at=61)
    for badnow in (float("nan"), float("inf"), "x", None, True):
        with pytest.raises(ValueError):
            led.sweep(now=badnow)
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"schema": mod.SCHEMA, "windows": {"w9": {
        "window_id": "w9", "start": 0, "end": 60, "status": "completed",
        "output_count": 999, "run_started_at": 1000, "run_finished_at": 1001}}}))
    with pytest.raises(mod.WindowLedgerUnavailableError):
        mod.WindowLedger(path)


def test_m16_huge_window_bounds_typed(tmp_path):
    import pytest
    ledger = WindowLedger(tmp_path / "ledger.json")
    with pytest.raises(ValueError):
        ledger.expect("w-huge", 10**400, 10**400 + 1)


def test_m16_missed_never_complete(tmp_path):
    led = _ledger(tmp_path)
    led.sweep(now=200)
    assert led.coverage()["complete"] is False
