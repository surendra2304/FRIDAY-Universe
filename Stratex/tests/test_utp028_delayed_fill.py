"""UTP-028 acceptance tests: delayed demo fill, no double-booked fees."""
import sys
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from Stratex.delayed_fill_ledger import (  # noqa: E402
    DemoFill,
    DemoFillLedger,
    LiveModeRejected,
)

FILL = DemoFill(
    venue_fixture_id="venue-fixture-utp028-1",
    order_id="demo-order-1",
    symbol="BTCUSDT",
    side="sell",
    qty=Decimal("0.5"),
    price=Decimal("110"),
    fee=Decimal("0.055"),
    window="window-1",
    entry_price=Decimal("100"),
)


def test_first_run_marks_unresolved_then_delayed_fill_idempotent():
    ledger = DemoFillLedger()
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")

    first = ledger.reconcile("window-1")
    assert first.unresolved == ["demo-order-1"]  # explicit, not silent zero
    assert first.fills == [] and first.total_fees == 0 and first.total_pnl == 0

    # Delayed fill arrives after the first reconciliation; deliver twice.
    assert ledger.deliver_fill(FILL) == "booked"
    assert ledger.deliver_fill(FILL) == "duplicate"

    rerun1 = ledger.reconcile("window-1")
    rerun2 = ledger.reconcile("window-1")
    for report in (rerun1, rerun2):
        assert report.unresolved == []
        assert len(report.fills) == 1
        assert report.fills[0].venue_fixture_id == "venue-fixture-utp028-1"
        assert report.total_fees == Decimal("0.055")  # fee booked once
        # (110-100)*0.5 - 0.055
        assert report.total_pnl == Decimal("4.945")
    assert rerun1.total_fees == rerun2.total_fees
    assert rerun1.total_pnl == rerun2.total_pnl


def test_conflicting_duplicate_goes_to_reconciliation_not_silent_replace():
    ledger = DemoFillLedger()
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")
    assert ledger.deliver_fill(FILL) == "booked"
    conflicting = DemoFill(
        venue_fixture_id=FILL.venue_fixture_id,
        order_id=FILL.order_id,
        symbol=FILL.symbol,
        side=FILL.side,
        qty=FILL.qty,
        price=Decimal("111"),  # different economics, same venue ID
        fee=Decimal("0.06"),
        window=FILL.window,
        entry_price=FILL.entry_price,
    )
    assert ledger.deliver_fill(conflicting) == "conflict"
    report = ledger.reconcile("window-1")
    assert report.conflicts == ["venue-fixture-utp028-1"]
    assert report.fills[0].price == Decimal("110")  # earlier fill retained
    assert report.total_fees == Decimal("0.055")


def test_live_mode_inputs_rejected():
    with pytest.raises(LiveModeRejected):
        DemoFillLedger(mode="live")
    with pytest.raises(LiveModeRejected):
        DemoFill(
            venue_fixture_id="x", order_id="o", symbol="BTCUSDT", side="buy",
            qty=Decimal(1), price=Decimal(1), fee=Decimal(0),
            window="window-1", mode="live",
        )


def test_two_windows_delayed_fill_attributed_to_original_window_only():
    ledger = DemoFillLedger()
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")
    ledger.expect_fill("demo-order-2", "ETHUSDT", "window-2")

    first = ledger.reconcile("window-1")
    assert first.unresolved == ["demo-order-1"]  # window-2 order not selected
    assert first.fills == [] and first.total_fees == 0

    second_window_fill = DemoFill(
        venue_fixture_id="venue-fixture-utp028-2",
        order_id="demo-order-2",
        symbol="ETHUSDT",
        side="sell",
        qty=Decimal("2"),
        price=Decimal("60"),
        fee=Decimal("0.12"),
        window="window-2",
        entry_price=Decimal("50"),
    )
    # Window-2 fill lands first; window-1's fill is the delayed one.
    assert ledger.deliver_fill(second_window_fill) == "booked"
    assert ledger.deliver_fill(FILL) == "booked"
    assert ledger.deliver_fill(FILL) == "duplicate"

    rerun = ledger.reconcile("window-1")
    assert rerun.unresolved == []
    assert [f.venue_fixture_id for f in rerun.fills] == ["venue-fixture-utp028-1"]
    assert rerun.total_fees == Decimal("0.055")  # window-2 fee excluded
    assert rerun.total_pnl == Decimal("4.945")  # window-2 P&L excluded

    window2 = ledger.reconcile("window-2")
    assert window2.unresolved == []
    assert [f.venue_fixture_id for f in window2.fills] == ["venue-fixture-utp028-2"]
    assert window2.total_fees == Decimal("0.12")
    assert window2.total_pnl == Decimal("19.88")  # (60-50)*2 - 0.12


def test_symbol_mismatch_quarantined_and_does_not_clear_unresolved():
    ledger = DemoFillLedger()
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")
    wrong_symbol = DemoFill(
        venue_fixture_id="venue-fixture-utp028-wrong",
        order_id="demo-order-1",  # same order ID, different symbol
        symbol="ETHUSDT",
        side="sell",
        qty=Decimal("0.5"),
        price=Decimal("110"),
        fee=Decimal("0.055"),
        window="window-1",
        entry_price=Decimal("100"),
    )
    assert ledger.deliver_fill(wrong_symbol) == "symbol_mismatch"
    report = ledger.reconcile("window-1")
    assert report.unresolved == ["demo-order-1"]  # not cleared
    assert report.fills == [] and report.total_fees == 0 and report.total_pnl == 0
    assert report.symbol_mismatches == ["venue-fixture-utp028-wrong"]

    # The correct fill still books and clears the expectation.
    assert ledger.deliver_fill(FILL) == "booked"
    report = ledger.reconcile("window-1")
    assert report.unresolved == []
    assert report.total_fees == Decimal("0.055")
    assert report.symbol_mismatches == ["venue-fixture-utp028-wrong"]


def test_symbol_mismatch_booked_before_expectation_caught_at_reconcile():
    ledger = DemoFillLedger()
    wrong_symbol = DemoFill(
        venue_fixture_id="venue-fixture-utp028-wrong",
        order_id="demo-order-1",
        symbol="ETHUSDT",
        side="sell",
        qty=Decimal("0.5"),
        price=Decimal("110"),
        fee=Decimal("0.055"),
        window="window-1",
        entry_price=Decimal("100"),
    )
    assert ledger.deliver_fill(wrong_symbol) == "booked"  # no expectation yet
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")
    report = ledger.reconcile("window-1")
    assert report.unresolved == ["demo-order-1"]
    assert report.fills == [] and report.total_fees == 0
    assert report.symbol_mismatches == ["venue-fixture-utp028-wrong"]


def _wrong_window_fill():
    # Same symbol/order as FILL, but labeled window-2 while the
    # expectation binds the order to window-1.
    return DemoFill(
        venue_fixture_id="venue-fixture-utp028-wrong-window",
        order_id="demo-order-1",
        symbol="BTCUSDT",
        side="sell",
        qty=Decimal("0.5"),
        price=Decimal("110"),
        fee=Decimal("0.055"),
        window="window-2",
        entry_price=Decimal("100"),
    )


def test_window_mismatch_quarantined_expectation_first():
    ledger = DemoFillLedger()
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")
    assert ledger.deliver_fill(_wrong_window_fill()) == "window_mismatch"

    expected_window = ledger.reconcile("window-1")
    assert expected_window.unresolved == ["demo-order-1"]  # not cleared
    assert expected_window.fills == []
    assert expected_window.total_fees == 0 and expected_window.total_pnl == 0
    assert expected_window.window_mismatches == [
        "venue-fixture-utp028-wrong-window"
    ]

    labeled_window = ledger.reconcile("window-2")
    assert labeled_window.fills == []  # fee/P&L do not count there either
    assert labeled_window.total_fees == 0 and labeled_window.total_pnl == 0
    assert labeled_window.window_mismatches == [
        "venue-fixture-utp028-wrong-window"
    ]

    # The correctly labeled fill still books and clears the expectation.
    assert ledger.deliver_fill(FILL) == "booked"
    report = ledger.reconcile("window-1")
    assert report.unresolved == []
    assert report.total_fees == Decimal("0.055")
    assert report.window_mismatches == ["venue-fixture-utp028-wrong-window"]


def test_window_mismatch_booked_before_expectation_caught_at_reconcile():
    ledger = DemoFillLedger()
    assert ledger.deliver_fill(_wrong_window_fill()) == "booked"  # no expectation yet
    ledger.expect_fill("demo-order-1", "BTCUSDT", "window-1")

    expected_window = ledger.reconcile("window-1")
    assert expected_window.unresolved == ["demo-order-1"]
    assert expected_window.fills == [] and expected_window.total_fees == 0
    assert expected_window.window_mismatches == [
        "venue-fixture-utp028-wrong-window"
    ]

    labeled_window = ledger.reconcile("window-2")
    assert labeled_window.fills == []
    assert labeled_window.total_fees == 0 and labeled_window.total_pnl == 0
    assert labeled_window.window_mismatches == [
        "venue-fixture-utp028-wrong-window"
    ]
