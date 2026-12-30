"""Decompose closed demo P&L at venue mark triggers. Diagnostic only.

The gap combines mark/contract basis, gaps through the threshold and execution.
A fill at the threshold is a counterfactual, not an available price. Funding,
commission, position sizes and unmatched exits stay fixed.
"""

from collections import defaultdict
from decimal import Decimal
from itertools import groupby
from measurement.demo_settled_book import money, reconcile, require


def fetch_brackets(reader, trades, start):
    """Bound requests to six-day intervals with fills. Missing orders stay unknown."""
    require(reader.base_url == "https://demo-fapi.binance.com", "demo reader required")
    span = 6 * 86400000
    windows = {(t["symbol"], (t["time"] - start) // span) for t in trades}
    out = []
    for symbol, i in sorted(windows):
        require(i >= 0, "pre-grant request")
        low = start + i * span
        params = dict(symbol=symbol, startTime=low, endTime=low + span - 1, limit=100)
        page = reader.signed_get("/fapi/v1/allAlgoOrders", params)
        require(
            isinstance(page, list) and len(page) < 100 and all(t["symbol"] == symbol for t in page),
            "incomplete bracket history",
        )
        out.extend(t for t in page if t.get("actualOrderId") and t["algoStatus"] == "FINISHED")
    return out


def _exits(trades):
    ordered = sorted(trades, key=lambda t: (t["symbol"], t["time"], int(t["id"])))
    used = set()
    for sym, rows in groupby(ordered, key=lambda t: t["symbol"]):
        qty = Decimal(0)
        exits = defaultdict(list)
        for t in rows:
            oid = str(t["orderId"])
            require(oid.isdigit() and int(oid) > 0, "invalid order identity")
            delta = money(t["qty"]) * (1 if t["side"] == "BUY" else -1)
            if delta * qty < 0:
                exits[sym, oid].append(t)
            qty += delta
            if not qty:
                require(not used.intersection(exits), "reused exit order")
                used.update(exits)
                yield exits
                exits = defaultdict(list)


def _gap(order, rows):
    side = rows[0]["side"]
    stamp = order["triggerTime"]
    require(
        order["orderType"] in ("STOP_MARKET", "TAKE_PROFIT_MARKET")
        and order["closePosition"] is True
        and order["workingType"] == "MARK_PRICE"
        and order["side"] == side
        and order["positionSide"] == "BOTH",
        "unsupported bracket",
    )
    require(type(stamp) is int and 0 < stamp <= rows[0]["time"], "trigger after execution")
    qty = sum(money(t["qty"]) for t in rows)
    trigger = money(order["triggerPrice"])
    require(trigger > 0 and qty == money(order["actualQty"]), "bracket quantity or threshold mismatch")
    require(all(t["side"] == side and money(t["price"]) > 0 for t in rows), "invalid exit fill")
    value = sum(money(t["price"]) * money(t["qty"]) for t in rows)
    price = money(order["actualPrice"])
    # A multi-fill average may be published to fewer places than its exact VWAP.
    tolerance = Decimal(0) if len(rows) == 1 else Decimal("0.5").scaleb(min(-5, price.as_tuple().exponent))
    require(price > 0 and abs(price * qty - value) <= qty * tolerance, "bracket price mismatch")
    nominal = qty * trigger
    gap = (value - nominal) * (1 if side == "BUY" else -1)
    return gap, nominal


def diagnose(income, trades, positions, tags, wallet, start, brackets):
    book = reconcile(income, trades, positions, tags, wallet, start)
    lookup = {}
    for order in brackets:
        key = (order["symbol"], str(order["actualOrderId"]))
        require(
            order["algoStatus"] == "FINISHED" and key[1].isdigit() and int(key[1]) > 0 and key not in lookup,
            "ambiguous bracket",
        )
        lookup[key] = order
    groups = defaultdict(
        lambda: dict(
            orders=0,
            adverse=0,
            gap=Decimal(0),
            loss=Decimal(0),
            benefit=Decimal(0),
            nominal=Decimal(0),
            worst_bps=Decimal(0),
        )
    )
    total = matched = orders = unknown = 0
    gap = Decimal(0)
    for exits in _exits(trades):
        total += 1
        matched += int(all(k in lookup for k in exits))
        for key, rows in exits.items():
            orders += 1
            if key not in lookup:
                unknown += 1
                continue
            order = lookup[key]
            cost, nominal = _gap(order, rows)
            bucket = groups[order["orderType"]]
            bucket["orders"] += 1
            bucket["adverse"] += int(cost > 0)
            bucket["gap"] += cost
            bucket["loss"] += max(0, cost)
            bucket["benefit"] += max(0, -cost)
            bucket["nominal"] += nominal
            bucket["worst_bps"] = max(bucket["worst_bps"], cost * 10000 / nominal)
            gap += cost
    closed = list(book["closed"].values())
    require(total == sum(x["count"] for x in closed), "episode mismatch")
    actual = sum((money(x["net"]) for x in closed), Decimal(0))
    for group in groups.values():
        group["net_bps"] = group["gap"] * 10000 / group["nominal"]
        for k, v in group.items():
            if isinstance(v, Decimal):
                group[k] = str(v)
    return dict(
        entries_authorized=False,
        closed_episodes=total,
        matched_episodes=matched,
        orders=orders,
        unlinked_orders=unknown,
        actual=str(actual),
        gap=str(gap),
        at_trigger=str(actual + gap),
        groups=dict(groups),
    )
