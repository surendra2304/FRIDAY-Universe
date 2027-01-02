"""UTP-028: handle a delayed demo fill without double-booking fees.

Offline demo ledger + mock venue fixture. No exchange credentials, no
order submission, live-mode inputs are rejected outright.

Semantics (per docs/collaboration/new_universal_tasks_pool/tasks.json):
- A reconciliation run before the fill arrives explicitly marks the
  expected fill UNRESOLVED (never silently zero).
- When the delayed fill is delivered, delivering the same fill again and
  re-running the original window produces the same single fill, the same
  fees and the same P&L, traceable to the venue fixture ID.
- A conflicting duplicate (same venue fixture ID, different economics)
  goes to the reconciliation queue; the earlier fill is never replaced
  silently.
- Expectations and fills are bound to their original reconciliation
  window: re-running a window selects only that window's expectations
  and fills, so a later window's fees/P&L never leak into an earlier
  window's report (a delayed fill is attributed to its original window).
- A fill whose symbol does not match the expectation for its order ID
  is quarantined as a symbol mismatch; it never clears UNRESOLVED and
  its fees/P&L are excluded until a matching fill arrives.
- Likewise, a same-symbol fill whose window label does not match the
  expectation's window is quarantined as a window mismatch in both
  arrival orders (expectation first or fill first): it never clears
  the expected window's UNRESOLVED and its fees/P&L count in neither
  the expected window nor the labeled window.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal


class LiveModeRejected(ValueError):
    """Raised for any live-mode input; this ledger is demo-only."""


@dataclass(frozen=True)
class DemoFill:
    venue_fixture_id: str
    order_id: str
    symbol: str
    side: str  # "buy" | "sell"
    qty: Decimal
    price: Decimal
    fee: Decimal
    window: str  # original reconciliation window this fill belongs to
    entry_price: Decimal | None = None  # for realized P&L on closing fills
    mode: str = "demo"

    def __post_init__(self) -> None:
        if self.mode != "demo":
            raise LiveModeRejected(f"live-mode fill rejected: mode={self.mode!r}")
        if self.side not in ("buy", "sell"):
            raise ValueError(f"unknown side {self.side!r}")

    @property
    def realized_pnl(self) -> Decimal:
        if self.entry_price is None:
            return -self.fee
        direction = Decimal(1) if self.side == "sell" else Decimal(-1)
        return direction * (self.price - self.entry_price) * self.qty - self.fee


@dataclass
class ReconciliationReport:
    window: str
    unresolved: list[str] = field(default_factory=list)  # order_ids
    fills: list[DemoFill] = field(default_factory=list)
    total_fees: Decimal = Decimal(0)
    total_pnl: Decimal = Decimal(0)
    conflicts: list[str] = field(default_factory=list)  # venue fixture IDs
    symbol_mismatches: list[str] = field(default_factory=list)  # venue fixture IDs
    window_mismatches: list[str] = field(default_factory=list)  # venue fixture IDs


class DemoFillLedger:
    """Idempotent demo-fill ledger keyed by venue fixture ID."""

    def __init__(self, mode: str = "demo") -> None:
        if mode != "demo":
            raise LiveModeRejected(f"live-mode ledger rejected: mode={mode!r}")
        self._expected: dict[str, tuple[str, str]] = {}  # order_id -> (symbol, window)
        self._booked: dict[str, DemoFill] = {}  # venue_fixture_id -> fill
        self._conflicts: dict[str, DemoFill] = {}  # venue_fixture_id -> conflicting fill
        self._symbol_mismatches: dict[str, DemoFill] = {}  # venue_fixture_id -> fill
        self._window_mismatches: dict[str, DemoFill] = {}  # venue_fixture_id -> fill

    def expect_fill(self, order_id: str, symbol: str, window: str) -> None:
        existing = self._expected.get(order_id)
        if existing is not None and existing != (symbol, window):
            raise ValueError(
                f"order {order_id!r} already expected as {existing!r}; "
                f"refusing silent rebind to {(symbol, window)!r}"
            )
        self._expected[order_id] = (symbol, window)

    def deliver_fill(self, fill: DemoFill) -> str:
        """Book a fill idempotently.

        Returns "booked", "duplicate" (same ID, same economics: no-op),
        "conflict" (same ID, different economics: queued for reconciliation,
        earlier fill retained), "symbol_mismatch" (symbol does not match
        the expectation for the order ID: quarantined, never booked), or
        "window_mismatch" (window label does not match the expectation's
        window: quarantined, never booked).
        """
        expected = self._expected.get(fill.order_id)
        if expected is not None and expected[0] != fill.symbol:
            self._symbol_mismatches[fill.venue_fixture_id] = fill
            return "symbol_mismatch"
        if expected is not None and expected[1] != fill.window:
            self._window_mismatches[fill.venue_fixture_id] = fill
            return "window_mismatch"
        existing = self._booked.get(fill.venue_fixture_id)
        if existing is None:
            self._booked[fill.venue_fixture_id] = fill
            return "booked"
        if existing == fill:
            return "duplicate"
        self._conflicts[fill.venue_fixture_id] = fill
        return "conflict"

    def reconcile(self, window: str) -> ReconciliationReport:
        report = ReconciliationReport(window=window)
        # Only this window's fills; a fill booked before its expectation
        # was registered is still symbol- and window-checked here and
        # quarantined (excluded from both windows, UNRESOLVED kept in
        # the expected window) if either does not match. A quarantined
        # window mismatch is listed in both the expected window's and
        # the labeled window's reports, so neither side looks clean.
        mismatched = {
            vid for vid, f in self._symbol_mismatches.items() if f.window == window
        }
        window_mismatched = set()
        for vid, f in self._window_mismatches.items():
            expected = self._expected.get(f.order_id)
            if window == f.window or (expected is not None and window == expected[1]):
                window_mismatched.add(vid)
        fills = []
        for vid in sorted(self._booked):
            fill = self._booked[vid]
            expected = self._expected.get(fill.order_id)
            if expected is not None and expected[0] != fill.symbol:
                if window in (fill.window, expected[1]):
                    mismatched.add(vid)
                continue
            if expected is not None and expected[1] != fill.window:
                if window in (fill.window, expected[1]):
                    window_mismatched.add(vid)
                continue
            if fill.window != window:
                continue
            fills.append(fill)
        filled_orders = {f.order_id for f in fills}
        report.unresolved = sorted(
            oid
            for oid, (_symbol, exp_window) in self._expected.items()
            if exp_window == window and oid not in filled_orders
        )
        report.fills = fills
        report.total_fees = sum((f.fee for f in report.fills), Decimal(0))
        report.total_pnl = sum((f.realized_pnl for f in report.fills), Decimal(0))
        report.conflicts = sorted(
            vid for vid, f in self._conflicts.items() if f.window == window
        )
        report.symbol_mismatches = sorted(mismatched)
        report.window_mismatches = sorted(window_mismatched)
        return report
