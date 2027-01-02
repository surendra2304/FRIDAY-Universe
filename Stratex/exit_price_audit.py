"""Private, offline comparison of reconciled demo episodes and closing orders."""

from decimal import Decimal
import math
from entry_concentration import PROOFS
from stop_budget_audit import audit, num

BPS = Decimal(10000)


def summarize(episodes, events):
    closed = {}
    for e in episodes:
        if e["owner"] in PROOFS or e["open"]:
            continue
        key = e["symbol"], e["end"]
        if key in closed or type(e["end"]) != int or type(e["net"]) != int or e["side"] not in (-1, 1):
            raise ValueError("ambiguous closed episode")
        closed[key] = e
    matched = set()
    groups = {"stop": [], "target": []}
    gap = worst = Decimal(0)
    optimistic = sum(Decimal(e["net"]) / 100000000 for e in closed.values())
    for symbol, stop, sign, trigger_ms, lag, level, amount, notional, fee, n in events:
        if (
            any(type(v) != int for v in (trigger_ms, stop, sign, lag, n))
            or stop not in (0, 1)
            or lag < 0
            or n < 1
        ):
            raise ValueError("invalid execution fields")
        key = symbol, trigger_ms + lag
        if key not in closed or key in matched or closed[key]["side"] != -sign:
            raise ValueError("duplicate or unlinked exit")
        matched.add(key)
        p, q, actual, cost = map(num, (level, amount, notional, fee))
        if min(p, q, actual) <= 0 or cost < 0:
            raise ValueError("price or quantity")
        delta = sign * (actual - p * q)
        bps = (delta + cost) * BPS / (q * p)
        gap += delta
        worst = max(worst, bps)
        optimistic += max(0, delta) + cost
        groups["stop" if stop else "target"].append(bps)

    def report(xs):
        ys = sorted(xs)
        return dict(
            count=len(xs),
            over_20=sum(x > 20 for x in xs),
            p95=float(ys[math.ceil(0.95 * len(xs)) - 1]) if xs else None,
        )

    return dict(
        orders=0,
        matched=len(matched),
        unmatched=len(closed) - len(matched),
        gap=float(gap),
        optimistic_net=float(optimistic),
        worst_bps=float(worst),
        **{k: report(x) for k, x in groups.items()},
    )


def changes(before, after, prior_orders, events, fills, receipts, old, new):
    for snapshot in (before, after):
        if "mark_mismatch" in audit(snapshot)["flags"] or not snapshot["paused"]:
            raise ValueError("invalid or unpaused snapshot")

    def positions(snapshot):
        return {s: (num(q), num(p)) for s, _, q, _, p in snapshot["positions"]}

    previous, current = map(positions, (before, after))
    if not current.items() <= previous.items():
        raise ValueError("new or changed inventory")
    start = num(before["end"]) * 1000
    end = num(after["t"]) * 1000
    if not start < end:
        raise ValueError("invalid times")
    removed = previous.keys() - current.keys()
    total = fees = funding = Decimal(0)
    paid = set()
    if len(fills) != len(removed) or {r[0] for r in fills} != removed:
        raise ValueError("wrong fill coverage")
    exit_times = {r[0]: r[1] for r in fills}
    for t, s, pay in receipts:
        if (s, t) in paid or s not in previous or not start < t < exit_times.get(s, end):
            raise ValueError("duplicate or invalid funding")
        paid.add((s, t))
        funding += num(pay)
    closes = {}
    for s, t, q, p, g, c, side in fills:
        q, p, g, c = map(num, (q, p, g, c))
        qty, entry = previous[s]
        if (
            not start < t < end
            or q != abs(qty)
            or side != ("SELL" if qty > 0 else "BUY")
            or min(p, q) <= 0
            or c < 0
        ):
            raise ValueError("wrong close")
        if abs(g - qty * (p - entry)) > Decimal("0.00000001"):
            raise ValueError("wrong gross")
        group = [r for r in events if r[0] == s and r[3] + r[4] == t]
        if len(group) != 1:
            raise ValueError("unmatched order")
        _, stop, sign, t0, lag, trigger, size, quote, fee, count = group[0]
        typ = "STOP_MARKET" if stop else "TAKE_PROFIT_MARKET"
        target = [o for o in prior_orders if o[0] == s and o[-1] == typ]
        if (
            len(target) != 1
            or target[0][1:3] != ["BOTH", side]
            or num(target[0][3]) != num(trigger)
            or target[0][4:7] != ["MARK_PRICE", True, "NEW"]
            or not start < t0 <= t
            or count != 1
            or num(size) != q
            or num(quote) != q * p
            or num(fee) != c
            or sign != (1 if side == "BUY" else -1)
        ):
            raise ValueError("prior order mismatch")
        total += g
        fees += c
        closes[s] = dict(
            kind=typ,
            lag=lag,
            adverse_bps=float(sign * BPS * (p / num(trigger) - 1)),
            adverse_cash=float(sign * q * (p - num(trigger))),
            gross=float(g),
            fee=float(c),
        )
    for key, delta in dict(REALIZED_PNL=total, COMMISSION=-fees, FUNDING_FEE=funding, TRANSFER=0).items():
        if num(new["income"][key]) - num(old["income"][key]) != delta:
            raise ValueError("income discrepancy")
    if (
        num(after["wallet"]) - num(before["wallet"]) != total - fees + funding
        or new["trades"] - old["trades"] != len(fills)
        or new["receipts"] - old["receipts"]
        != len(receipts) + len(fills) + sum(num(f[4]) != 0 for f in fills)
    ):
        raise ValueError("wallet or coverage discrepancy")
    return dict(orders=0, closes=closes, funding=float(funding), wallet_change=float(total - fees + funding))
