"""Offline USDT one-way demo snapshot audit. Never authorizes orders.

Use a private JSON file. Positions and stops are compact rows with fields in
the order specified below. Never commit a private snapshot. All reported
limits are scenarios on the supplied snapshot, not executions.
"""

import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

POSITION = ("symbol", "positionSide", "positionAmt", "markPrice", "entryPrice")
STOP = ("symbol", "positionSide", "side", "triggerPrice", "workingType", "closePosition", "algoStatus", "orderType")


def num(value):
    try:
        n = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("invalid number") from exc
    if not n.is_finite():
        raise ValueError("nonfinite number")
    return n


def audit(r):
    start, end, heartbeat = (num(r[k]) for k in ("t", "end", "heartbeat"))
    if (
        not 0 <= end - start <= 10
        or not 0 <= end - heartbeat <= 300
        or min(start, heartbeat) <= 0
        or start // 86400 != end // 86400
        or heartbeat // 86400 != end // 86400
    ):
        raise ValueError("inconsistent account and daemon times")
    if (
        type(r["paused"]) is not bool
        or type(r["breaker"]) is not bool
        or not isinstance(r["alerts"], list)
        or type(r["count"]) is not int
        or len(r["positions"]) != r["count"]
        or len(r["stops"]) != r["count"]
    ):
        raise ValueError("incomplete account data")
    opening, wallet, floating = (num(r[k]) for k in ("opening", "wallet", "floating"))
    equity = wallet + floating
    if min(opening, equity) <= 0:
        raise ValueError("invalid equity")
    stops = {}
    for sym, mode, side, trigger, working, close, status, kind in r["stops"]:
        if (
            sym in stops
            or mode != "BOTH"
            or working != "MARK_PRICE"
            or str(close).lower() != "true"
            or status != "NEW"
            or kind != "STOP_MARKET"
        ):
            raise ValueError("invalid or ambiguous stop")
        stops[sym] = (side, num(trigger))
    distance = marked = at_stop = reserve = Decimal(0)
    for sym, mode, qty, mark, entry in r["positions"]:
        if mode != "BOTH" or sym not in stops or not sym.endswith("USDT"):
            raise ValueError("expected one matching USDT stop")
        side, trigger = stops.pop(sym)
        qty, mark, entry = map(num, (qty, mark, entry))
        risk = qty * (mark - trigger)
        if risk <= 0 or min(mark, entry, trigger) <= 0 or side != ("SELL" if qty > 0 else "BUY"):
            raise ValueError("invalid protection")
        distance += risk
        marked += qty * (mark - entry)
        at_stop += qty * (trigger - entry)
        reserve += abs(qty) * max(mark, trigger) * Decimal(".0016")
    # Account and mark snapshots are sequential. Expose any discrepancy.
    drift = abs(marked - floating)
    trigger_equity = min(equity - distance, wallet + at_stop)
    stress = trigger_equity - reserve
    daily_left = stress - opening * Decimal(".97")
    aggregate_left = equity * Decimal(".02") - (equity - stress)
    flags = [
        k
        for k, flag in (
            ("daily_limit", daily_left <= 0),
            ("aggregate_limit", aggregate_left <= 0),
            ("mark_mismatch", drift > Decimal(".01")),
            ("paused", r["paused"]),
            ("breaker", r["breaker"]),
            ("measurement_alert", bool(r["alerts"])),
        )
        if flag
    ]

    def price(x):
        return float(round(x, 6))

    return dict(
        orders=0,
        flags=flags,
        count=r["count"],
        equity=price(equity),
        downside=price(distance),
        mark_drift=price(drift),
        trigger_equity=price(trigger_equity),
        trigger_daily_loss_pct=price(100 * (opening - trigger_equity) / opening),
        stress_equity=price(stress),
        exit_reserve=price(reserve),
        stress_daily_loss_pct=price(100 * (opening - stress) / opening),
        daily_margin=price(daily_left),
        aggregate_margin=price(aggregate_left),
        headroom=0 if flags else price(min(daily_left, aggregate_left)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    print(json.dumps(audit(json.loads(parser.parse_args().snapshot.read_bytes())), indent=2))
