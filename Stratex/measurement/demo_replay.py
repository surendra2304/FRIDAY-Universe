"""Read-only diagnostics for a flat Binance demo reset. Never drive entries.

Supply only demo ledger rows and demo account trades. Existing identified
closes retain their booked values. A replay is not a full exchange audit.
Funding, unrealized P&L and open-entry costs are outside closed statistics.
"""
from collections import Counter
import math

from measurement.demo_exit import verified_close
from measurement.forward_guard import strategy_stats


def _recover(row, trades, reset_ms):
    if not row.get("entry_order_id") or not trades:
        return None
    pair = verified_close(trades, row["symbol"], row["entry_order_id"],
                          row["side"], row["qty"])
    if not pair:
        return None
    opened = min(int(t["time"]) for t in trades
                 if int(t["orderId"]) == int(pair["entry_order_id"]))
    # Legacy tags were written shortly after entry. Reject a later round trip
    # or a close far from the daemon's booking even when size and side match.
    if (opened <= reset_ms or abs(opened - 1000 * row["entry_time"]) > 3000
            or not 0 <= 1000 * row["exit_time"] - pair["last_time"] <= 60000):
        return None
    return dict(row, gross_pnl=pair["gross"], fees=pair["fees"], net_pnl=pair["net"],
                order_id=pair["order_id"], exit_time=pair["last_time"] / 1000)


def replay(rows, trades_by_symbol, reset_ms):
    """Use a caller-verified flat reset. Quarantine ambiguous legacy brackets."""
    if not isinstance(reset_ms, int) or reset_ms <= 0:
        raise ValueError("Expected a positive reset time in milliseconds")
    cross_reset = recovered = 0
    unresolved = Counter()
    used = set()
    closed = []

    def reserve(symbol, order_id):
        if order_id in (None, ""):
            return
        key = symbol, int(order_id)
        if key[1] <= 0 or key in used:
            raise ValueError("Invalid or reused demo order")
        used.add(key)

    for row in rows:
        if row.get("record_type", "FILL") != "FILL" or row.get("venue") != "binance_futures":
            continue
        end = row["exit_time"]
        if 0 < end * 1000 <= reset_ms:
            continue
        start = row["entry_time"]
        if not (0 < start <= end and math.isfinite(end) and math.isfinite(row["net_pnl"])):
            raise ValueError("Invalid demo fill")
        if start * 1000 <= reset_ms:
            cross_reset += 1
            continue
        symbol = row["symbol"]
        reserve(symbol, row.get("entry_order_id"))
        if row.get("exit_reason") == "SL_TP_BROKER" and not row.get("order_id"):
            pair = _recover(row, trades_by_symbol.get(symbol), reset_ms)
            if not pair:
                unresolved[row["strategy"]] += 1
                continue
            row = pair
            recovered += 1
        reserve(symbol, row.get("order_id"))
        closed.append(row)
    names = sorted({row["strategy"] for row in closed})
    strategies = {}
    for name in names:
        stats = strategy_stats(closed, name)
        if not math.isfinite(stats["profit_factor"]):
            stats["profit_factor"] = None  # No observed losses, no finite estimate.
        strategies[name] = stats
    return dict(cross_reset=cross_reset, recovered=recovered, unresolved=dict(unresolved),
                strategies=strategies)
