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
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == "no_reference_candle"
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
