import paper_shadow_scheduler as scheduler


def test_later_paper_exit_uses_opening_signal_id(monkeypatch):
    records = []
    monkeypatch.setattr(scheduler, "record_paper_fill_once", lambda fill: records.append(fill) or fill)
    trade = dict(signal_id="opening-signal", side="LONG", quantity=2, exit_price=105,
                 exit_timestamp="2026-12-21T05:30:00Z", symbol="BTCUSDT")
    instance = object.__new__(scheduler.ShadowPaperScheduler)
    instance._record_paper_fills([dict(decision="PAPER_EXIT", signal_id="closing-candle", trade=trade)])

    assert len(records) == 1
    assert records[0]["fill_id"] == "opening-signal:exit"
    assert records[0]["side"] == "SELL"
    assert records[0]["quantity"] == 2
    assert records[0]["fill_price"] == 105


def test_same_bar_still_records_both_paper_fills(monkeypatch):
    records = []
    monkeypatch.setattr(scheduler, "record_paper_fill_once", lambda fill: records.append(fill) or fill)
    timestamp = "2026-12-21T05:30:00Z"
    trade = dict(signal_id="opening-signal", side="SHORT", quantity=2, exit_price=95,
                 exit_timestamp=timestamp, symbol="BTCUSDT")
    decision = dict(decision="PAPER_ENTRY_AND_EXIT", signal_id="fill-candle", trade=trade,
                    timestamp=timestamp, entry=100, entry_fill=99.9, quantity=2, side="SHORT")
    instance = object.__new__(scheduler.ShadowPaperScheduler)
    instance._record_paper_fills([decision])

    assert [record["fill_id"] for record in records] == ["fill-candle:entry", "opening-signal:exit"]
    assert records[1]["side"] == "BUY"
