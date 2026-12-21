"""Verify paper exit recording through the scheduler and real file ledger."""

from paper_engine.paper_fill_reconciliation import read_paper_fills
from paper_shadow_scheduler import ShadowPaperScheduler


TIMESTAMP = "2026-12-21T06:00:00Z"


def _trade(**changes):
    return dict(
        dict(signal_id="opening-signal", side="LONG", quantity=2,
             exit_price=105, exit_fill=104.8, exit_timestamp=TIMESTAMP,
             symbol="BTCUSDT"),
        **changes,
    )


def test_later_exit_records_cost_adjusted_fill_once_across_replay(monkeypatch, tmp_path):
    path = tmp_path / "paper-fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(path))
    decision = dict(decision="PAPER_EXIT", signal_id="closing-candle", trade=_trade())
    for _ in range(2):
        object.__new__(ShadowPaperScheduler)._record_paper_fills([decision])

    fills = read_paper_fills(str(path))
    assert len(fills) == 1
    assert fills[0]["fill_id"] == "opening-signal:exit"
    assert fills[0]["side"] == "SELL"
    assert fills[0]["quantity"] == 2
    assert fills[0]["paper_only"] is True
    assert fills[0]["fill_price"] == 104.8
    assert fills[0]["reference_price"] == 105


def test_same_bar_exit_preserves_legacy_id(monkeypatch, tmp_path):
    path = tmp_path / "paper-fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(path))
    decision = dict(
        decision="PAPER_ENTRY_AND_EXIT", signal_id="fill-candle", trade=_trade(side="SHORT"),
        timestamp=TIMESTAMP, entry=100, entry_fill=99.9, quantity=2, side="SHORT",
    )
    object.__new__(ShadowPaperScheduler)._record_paper_fills([decision])

    fills = read_paper_fills(str(path))
    assert [fill["fill_id"] for fill in fills] == ["fill-candle:entry", "fill-candle:exit"]
    assert fills[1]["side"] == "BUY"


def test_missing_exit_time_never_creates_fill_with_guessed_time(monkeypatch, tmp_path):
    path = tmp_path / "paper-fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(path))
    decision = dict(
        decision="PAPER_ENTRY_AND_EXIT", signal_id="fill-candle", trade=_trade(exit_timestamp="bad"),
        timestamp=TIMESTAMP, entry=100, entry_fill=100.1, quantity=2, side="LONG",
    )
    object.__new__(ShadowPaperScheduler)._record_paper_fills([decision])

    assert [fill["fill_id"] for fill in read_paper_fills(str(path))] == ["fill-candle:entry"]
