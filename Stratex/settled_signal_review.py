"""Offline only. Private ledger validation and independent attribution of settled demo episodes."""

from collections import defaultdict
from decimal import Decimal, ROUND_DOWN

from demo_signal_parity import RULES, FEEDS, attribute, prior, private_directions, study
from stop_budget_audit import num

TICK = Decimal("0.00000001")


def units(x):
    v = num(x) / TICK
    if v != int(v):
        raise ValueError("sub-tick cash")
    return int(v)


def validate(entries, book):
    if num(book["residual"]) or not entries:
        raise ValueError("incomplete reconciliation")
    seen = set()
    groups = defaultdict(list)
    for e in entries:
        key = e["symbol"], e["time"]
        if (
            key in seen
            or type(e["side"]) is not int
            or e["side"] not in (-1, 1)
            or type(e["net"]) is not int
            or type(e["time"]) is not int
            or e["time"] <= 0
            or type(e["open"]) is not bool
            or not e["owner"]
            or not e["symbol"]
        ):
            raise ValueError("ambiguous episode")
        seen.add(key)
        groups["open" if e["open"] else "closed", e["owner"]].append(e["net"])
    for state in ("open", "closed"):
        for owner, row in book[state].items():
            n, net, gross, fees, funding, wins, losses = row
            values = groups.pop((state, owner), [])
            if (
                not values
                or len(values) != n
                or sum(values) != units(net)
                or units(net) != units(gross) - units(fees) + units(funding)
                or (state == "closed" and (sum(x > 0 for x in values), sum(x < 0 for x in values)) != (wins, losses))
            ):
                raise ValueError("owner book mismatch")
    if groups:
        raise ValueError("unmapped owner")


def performance(values):
    gain = sum(x for x in values if x > 0)
    loss = -sum(x for x in values if x < 0)
    return dict(
        net=sum(values),
        count=len(values),
        wins=sum(x > 0 for x in values),
        losses=sum(x < 0 for x in values),
        profit_factor=gain / loss if loss else None,
    )


def partition(entries, rows):
    def identity(e):
        return e["symbol"], e["time"], e["owner"], e["side"]

    keys = {identity(r): r for r in rows}
    if len(keys) != len(rows) or len(keys) != len(entries) or set(keys) != {identity(e) for e in entries}:
        raise ValueError("unpaired direction")
    groups = {k: [] for k in ("same", "reference_mismatch", "demo_mismatch")}
    pending = 0
    for e in entries:
        r = keys[identity(e)]
        if e["open"]:
            pending += 1
            continue
        if e["side"] != r["demo"]:
            key = "demo_mismatch"
        elif r["reference"] != e["side"]:
            key = "reference_mismatch"
        else:
            key = "same"
        groups[key].append(e["net"])
    return dict(pending=pending, **{k: performance(v) for k, v in groups.items()})


def review(root, entries, book):
    validate(entries, book)
    saved = {}
    study(root, saved)
    eligible = [e for e in entries if e["owner"] in RULES]
    signals = private_directions(saved, eligible)
    for r in signals:
        idx = prior(r["time"])
        for source in FEEDS:
            frame = saved[r["symbol"], source][0].iloc[idx : idx + 599].copy()
            signal = RULES[r["owner"]].get_signal(frame)
            if {None: 0, "BUY": 1, "SELL": -1}[signal["side"]] != r[source]:
                raise ValueError("strategy and mask differ")
    result = partition(eligible, signals)
    totals = {k: (x[0], units(x[1])) for k, x in book["closed"].items() if k in RULES}
    check = attribute(saved, entries, totals)
    for group in ("same", "reference_mismatch", "demo_mismatch"):
        for field in ("count", "net"):
            if result[group][field] != check.get(group + "_" + field, 0):
                raise ValueError("allocation mismatch")
    return dict(
        entries_authorized=False,
        orders=0,
        unit="1e-8 USDT",
        directions=result,
        all_closed=performance([e["net"] for e in entries if not e["open"]]),
    )


def reconcile_rates(quantities, events, receipts, wallet_delta):
    """Caller must first verify the calendar and stable inventory. No other cash flow may be present."""
    if not quantities or set(quantities) != set(events):
        raise ValueError("changed inventory")
    actual = {}
    for t, s, amount in receipts:
        if type(t) is not int or (s, t) in actual:
            raise ValueError("duplicate or ambiguous payment")
        actual[s, t] = units(amount)
    total = sum(actual.values())
    zero = paid = 0
    for s, rows in events.items():
        q = num(quantities[s])
        seen = set()
        if not rows or not q:
            raise ValueError("empty series")
        for row in rows:
            t = row["fundingTime"]
            p, r = num(row["markPrice"]), num(row["fundingRate"])
            if row["symbol"] != s or type(t) is not int or t in seen or p <= 0 or abs(r) >= 1:
                raise ValueError("invalid settlement")
            seen.add(t)
            amount = units((-q * p * r).quantize(TICK, rounding=ROUND_DOWN))
            if amount:
                paid += 1
            else:
                zero += 1
            if actual.pop((s, t), None if amount else 0) != amount:
                raise ValueError("missing or different receipt")
    if actual or total != units(wallet_delta):
        raise ValueError("wallet movement mismatch")
    return dict(paid=paid, zero=zero, net=total, unit="1e-8 USDT", orders=0)
