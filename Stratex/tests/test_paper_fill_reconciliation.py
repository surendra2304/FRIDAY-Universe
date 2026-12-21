"""Paper-only simulated fill reconciliation tests."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from paper_engine.paper_fill_reconciliation import (
    PAPER_ONLY,
    append_paper_fill,
    paper_fill_ledger_path,
    read_paper_fills,
    reconcile_fill,
    reconcile_paper_fills,
)


def test_reconciled_fill_reports_small_price_difference():
    fill = {
        "fill_id": "fill-1",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.1,
        "fill_price": 100.05,
        "fill_time": 1000.0,
    }
    report = reconcile_paper_fills(
        fills=[fill],
        reference_prices={"fill-1": (100.0, 1000.0)},
    )

    assert report["total_paper_fills"] == 1
    assert report["reconciled"] == 1
    assert report["unreconciled"] == 0
    assert report["paper_only"] is True
    assert report["fills"][0]["reconciled"] is True
    assert report["fills"][0]["reconciliation_reason"] is None
    assert report["average_price_difference_bps"] == pytest.approx(5.0)
    assert report["worst_price_difference_bps"] == pytest.approx(5.0)


def test_unreconciled_fill_reports_reason():
    fill = {
        "fill_id": "fill-2",
        "symbol": "BTCUSDT",
        "side": "SELL",
        "quantity": 0.1,
        "fill_price": 100.0,
        "fill_time": 1000.0,
    }
    report = reconcile_paper_fills(fills=[fill])

    assert report["total_paper_fills"] == 1
    assert report["reconciled"] == 0
    assert report["unreconciled"] == 1
    assert report["unreconciled_fills"][0]["fill_id"] == "fill-2"
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == "no fresh reference price"
    assert report["status"] == "unreconciled_fills_present"


def test_unreconciled_price_difference_reason():
    fill = {
        "fill_id": "fill-3",
        "symbol": "ETHUSDT",
        "side": "BUY",
        "quantity": 1.0,
        "fill_price": 200.0,
        "fill_time": 2000.0,
        "reference_price": 100.0,
        "reference_time": 2000.0,
    }
    reconciled = reconcile_fill(fill)
    assert reconciled["reconciled"] is False
    assert reconciled["reconciliation_reason"] == "price_difference_exceeds_tolerance"


def test_zero_fills_is_honest():
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "empty_paper_fills.jsonl")
        report = reconcile_paper_fills(path=path)

    assert report["status"] == "no_paper_fills"
    assert report["total_paper_fills"] == 0
    assert report["reconciled"] == 0
    assert report["unreconciled"] == 0
    assert report["average_price_difference_bps"] == 0.0
    assert report["worst_price_difference_bps"] == 0.0
    assert report["paper_only"] is True
    assert "No paper fills recorded" in report["message"]


def test_paper_only_marking_and_ledger_round_trip(tmp_path, monkeypatch):
    ledger_path = tmp_path / "paper_fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger_path))

    record = append_paper_fill(
        {
            "fill_id": "fill-4",
            "symbol": "BTCUSDT",
            "side": "BUY",
            "quantity": 0.25,
            "fill_price": 101.0,
            "fill_time": 3000.0,
            "reference_price": 100.5,
            "reference_time": 3000.0,
        }
    )
    assert record["paper_only"] is True

    loaded = read_paper_fills(str(ledger_path))
    assert len(loaded) == 1
    assert loaded[0]["paper_only"] is True
    assert paper_fill_ledger_path() == str(ledger_path)

    report = reconcile_paper_fills(path=str(ledger_path))
    assert report["total_paper_fills"] == 1
    assert all(fill["paper_only"] is True for fill in report["fills"])
    assert report["paper_only"] is True


def test_record_paper_fill_once_writes_once(tmp_path, monkeypatch):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once

    ledger_path = tmp_path / "live_paper_fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger_path))
    fill = {
        "fill_id": "live-fill-1",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.1,
        "fill_price": 100.02,
        "fill_time": 4000.0,
        "reference_price": 100.0,
        "reference_time": 4000.0,
        "status": "FILLED",
    }

    first = record_paper_fill_once(fill)
    second = record_paper_fill_once(fill)

    assert first is not None
    assert second is not None
    assert second["fill_id"] == first["fill_id"]
    records = read_paper_fills(str(ledger_path))
    assert len(records) == 1
    assert records[0]["paper_only"] is True


def test_record_paper_fill_once_write_failure_is_honest(tmp_path, monkeypatch, caplog):
    from paper_engine import paper_fill_reconciliation as module

    ledger_path = tmp_path / "failed_paper_fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger_path))
    monkeypatch.setattr(
        module,
        "append_paper_fill",
        lambda *args, **kwargs: (_ for _ in ()).throw(OSError("boom")),
    )

    fill = {
        "fill_id": "failed-fill",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.1,
        "fill_price": 100.02,
        "fill_time": 4100.0,
    }

    result = module.record_paper_fill_once(fill)
    assert result is None
    assert "PAPER FILL LEDGER WRITE FAILED" in caplog.text


def test_tolerance_and_staleness_behaviour():
    fresh_reconciled = reconcile_fill(
        {
            "fill_id": "tol-ok",
            "fill_price": 100.10,
            "fill_time": 5000.0,
            "reference_price": 100.0,
            "reference_time": 5000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )
    assert fresh_reconciled["reconciled"] is True

    too_far = reconcile_fill(
        {
            "fill_id": "tol-bad",
            "fill_price": 100.30,
            "fill_time": 5000.0,
            "reference_price": 100.0,
            "reference_time": 5000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )
    assert too_far["reconciled"] is False
    assert too_far["reconciliation_reason"] == "price_difference_exceeds_tolerance"

    stale = reconcile_fill(
        {
            "fill_id": "stale",
            "fill_price": 100.05,
            "fill_time": 5000.0,
            "reference_price": 100.0,
            "reference_time": 4600.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )
    assert stale["reconciled"] is False
    assert stale["reconciliation_reason"] == "no fresh reference price"


def test_default_reconciliation_settings():
    from paper_engine.paper_fill_reconciliation import (
        DEFAULT_TOLERANCE_BPS,
        DEFAULT_STALE_SECONDS,
        get_reconciliation_tolerance_bps,
        get_reconciliation_stale_seconds,
    )

    assert DEFAULT_TOLERANCE_BPS == 20.0
    assert DEFAULT_STALE_SECONDS == 300.0
    assert get_reconciliation_tolerance_bps() == 20.0
    assert get_reconciliation_stale_seconds() == 300.0


def test_exit_fill_uses_real_reference_price():
    exit_fill_price = 99.95  # includes exit slippage
    reference_price = 100.0

    result = reconcile_fill(
        {
            "fill_id": "exit-fill-real-reference",
            "fill_price": exit_fill_price,
            "fill_time": 6000.0,
            "reference_price": reference_price,
            "reference_time": 6000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )

    assert result["reconciled"] is True
    assert result["price_difference_bps"] == pytest.approx(5.0)
    assert result["reference_price"] == reference_price


def test_exit_fill_missing_reference_price_is_unreconciled():
    result = reconcile_fill(
        {
            "fill_id": "exit-fill-no-reference",
            "fill_price": 99.95,
            "fill_time": 6000.0,
            "reference_price": None,
            "reference_time": None,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )

    assert result["reconciled"] is False
    assert result["reconciliation_reason"] == "no fresh reference price"


def test_exit_fill_without_fresh_reference_is_not_false_reconciled():
    result = reconcile_fill(
        {
            "fill_id": "exit-fill-stale-reference",
            "fill_price": 100.0,
            "fill_time": 6000.0,
            "reference_price": 100.0,
            "reference_time": 5000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )

    assert result["reconciled"] is False
    assert result["reconciliation_reason"] == "no fresh reference price"


def test_concurrent_replay_of_same_paper_fill_records_one_row(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event, Lock
    from paper_engine import paper_fill_reconciliation as module

    ledger = str(tmp_path / "paper.jsonl")
    fill = {"fill_id": "demo-event", "symbol": "BTCUSDT", "side": "BUY",
            "quantity": 1, "fill_price": 105, "fill_time": 1234}
    first_append = Event()
    release_append = Event()
    second_scan = Event()
    scan_guard = Lock()
    scans = 0
    original_read = module.read_paper_fills
    original_append = module.append_paper_fill

    def instrument_read(path):
        nonlocal scans
        rows = original_read(path)
        with scan_guard:
            scans += 1
            if scans == 2:
                second_scan.set()
        return rows

    def delayed_append(*args, **kwargs):
        first_append.set()
        assert release_append.wait(5)
        return original_append(*args, **kwargs)

    monkeypatch.setattr(module, "read_paper_fills", instrument_read)
    monkeypatch.setattr(module, "append_paper_fill", delayed_append)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(module.record_paper_fill_once, fill, ledger)
        assert first_append.wait(5)
        second = pool.submit(module.record_paper_fill_once, fill, ledger)
        second_scan.wait(1)
        release_append.set()
        assert first.result(5) == second.result(5)
    assert len(original_read(ledger)) == 1


def test_conflicting_paper_replay_does_not_acknowledge_or_replace_original(tmp_path):
    from paper_engine import paper_fill_reconciliation as module

    ledger = str(tmp_path / "paper.jsonl")
    original = {"fill_id": "paper-close", "symbol": "BTCUSDT", "side": "SELL",
                "quantity": 2, "fill_price": 105, "fill_time": 1234}
    first = module.record_paper_fill_once(original, ledger)
    assert first is not None
    assert module.record_paper_fill_once(dict(original, fill_price=106), ledger) is None
    assert module.read_paper_fills(ledger) == [first]


def test_interrupted_ledger_line_blocks_append_without_modifying_evidence(tmp_path):
    from paper_engine import paper_fill_reconciliation as module

    ledger = tmp_path / "paper.jsonl"
    partial = b'{"fill_id":"interrupted"'
    ledger.write_bytes(partial)
    result = module.record_paper_fill_once({"fill_id": "next-paper-fill"}, str(ledger))
    assert result is None
    assert ledger.read_bytes() == partial
