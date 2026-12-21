"""Conservative, side-effect-free USD-M one-way bracket reconciliation."""
from decimal import Decimal, InvalidOperation
import math


def verified_close(rows, symbol, entry_id, side, quantity):
    """Wait for a complete entry and a single opposite exit order on one page.

    Account trades may lag the flat position snapshot. An entry alone is
    never a close, even if the exchange reports a nonzero commission.
    """
    try:
        opened = int(entry_id)
        size = Decimal(str(quantity))
        if opened <= 0 or not size.is_finite() or size <= 0 or side not in ("LONG", "SHORT"):
            return None
        entry_side = "BUY" if side == "LONG" else "SELL"
        exit_side = "SELL" if side == "LONG" else "BUY"
        seen = {}
        for row in rows:
            trade_id = int(row["id"])
            if trade_id <= 0 or (trade_id in seen and seen[trade_id] != row):
                return None
            seen[trade_id] = row
        ordered = sorted(seen.items(), key=lambda pair: (int(pair[1]["time"]), pair[0]))
        gross = fees = proceeds = entered = exited = Decimal(0)
        closing = None
        count = 0
        for _, row in ordered:
            order = int(row["orderId"])
            if exited == size:
                # The order pair is complete. A later order belongs to a
                # different position. Never trim excess fills of this pair.
                if order in (opened, closing):
                    return None
                continue
            if not entered and order != opened:
                continue
            timestamp = int(row["time"])
            if (order <= 0 or timestamp <= 0 or row["symbol"] != symbol
                    or row["commissionAsset"] != "USDT" or row["positionSide"] != "BOTH"):
                return None
            qty, price, fee, pnl = (Decimal(str(row[k])) for k in
                                    ("qty", "price", "commission", "realizedPnl"))
            if not all(v.is_finite() for v in (qty, price, fee, pnl)):
                return None
            if qty <= 0 or price <= 0 or fee < 0:
                return None
            if order == opened:
                if closing or row["side"] != entry_side or pnl != 0:
                    return None
                entered += qty
            else:
                if entered != size or row["side"] != exit_side or closing not in (None, order):
                    return None
                closing = order
                exited += qty
                proceeds += price * qty
                gross += pnl
            fees += fee
            count += 1
        if not closing or entered != size or exited != size:
            return None
        result = dict(gross=float(gross), fees=float(fees), net=float(gross - fees),
                      last_price=float(proceeds / size), last_time=timestamp, trades=count)
        if not all(math.isfinite(v) for v in result.values()):
            return None
        return dict(result, order_id=str(closing), entry_order_id=str(opened))
    except (InvalidOperation, KeyError, TypeError, ValueError, OverflowError):
        return None


def read_close(adapter, symbol, entry_id, side, quantity):
    """Recover aged-out entry fills by exact order ID, never by nearest time."""
    if not entry_id:
        return None
    recent = adapter.get_user_trades(symbol, limit=1000)
    if not recent or len(recent) >= 1000:
        return None
    if not any(str(row["orderId"]) == str(entry_id) for row in recent):
        parts = adapter.demo_entry_fills(symbol, entry_id)
        if not parts or len(parts) >= 1000 or any(
            str(row["orderId"]) != str(entry_id) for row in parts
        ):
            return None
        recent = parts + recent
    return verified_close(recent, symbol, entry_id, side, quantity)
