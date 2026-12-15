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


class DemoFillLedger:
    """Idempotent demo-fill ledger keyed by venue fixture ID."""

    def __init__(self, mode: str = "demo") -> None:
        if mode != "demo":
            raise LiveModeRejected(f"live-mode ledger rejected: mode={mode!r}")
        self._expected: dict[str, str] = {}  # order_id -> symbol
        self._booked: dict[str, DemoFill] = {}  # venue_fixture_id -> fill
        self._conflicts: dict[str, DemoFill] = {}  # venue_fixture_id -> conflicting fill

    def expect_fill(self, order_id: str, symbol: str) -> None:
        self._expected[order_id] = symbol

    def deliver_fill(self, fill: DemoFill) -> str:
        """Book a fill idempotently.

        Returns "booked", "duplicate" (same ID, same economics: no-op), or
        "conflict" (same ID, different economics: queued for reconciliation,
        earlier fill retained).
        """
        existing = self._booked.get(fill.venue_fixture_id)
        if existing is None:
            self._booked[fill.venue_fixture_id] = fill
            return "booked"
        if existing == fill:
            return "duplicate"
        self._conflicts[fill.venue_fixture_id] = fill
        return "conflict"

    def reconcile(self, window: str) -> ReconciliationReport:
        filled_orders = {f.order_id for f in self._booked.values()}
        report = ReconciliationReport(window=window)
        report.unresolved = sorted(
            oid for oid in self._expected if oid not in filled_orders
        )
        report.fills = [self._booked[k] for k in sorted(self._booked)]
        report.total_fees = sum((f.fee for f in report.fills), Decimal(0))
        report.total_pnl = sum((f.realized_pnl for f in report.fills), Decimal(0))
        report.conflicts = sorted(self._conflicts)
        return report
