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
    entry_price=Decimal("100"),
)


def test_first_run_marks_unresolved_then_delayed_fill_idempotent():
    ledger = DemoFillLedger()
    ledger.expect_fill("demo-order-1", "BTCUSDT")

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
    ledger.expect_fill("demo-order-1", "BTCUSDT")
    assert ledger.deliver_fill(FILL) == "booked"
    conflicting = DemoFill(
        venue_fixture_id=FILL.venue_fixture_id,
        order_id=FILL.order_id,
        symbol=FILL.symbol,
        side=FILL.side,
        qty=FILL.qty,
        price=Decimal("111"),  # different economics, same venue ID
        fee=Decimal("0.06"),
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
            qty=Decimal(1), price=Decimal(1), fee=Decimal(0), mode="live",
        )
