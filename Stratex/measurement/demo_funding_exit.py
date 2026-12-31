"""Private funding-exit sensitivity. Operates only on supplied snapshots."""

from collections import defaultdict
from decimal import Decimal

from measurement.demo_settled_book import money, reconcile, require

HOUR = 3600000
ZERO = Decimal(0)
RULES = ("budget", "streak", "either")


def _episodes(income, trades, positions, timing_control=False):
    marks = {}
    for p in positions:
        q = money(p["positionAmt"])
        entry = money(p["entryPrice"])
        current = money(p["notional"])
        floating = money(p["unrealizedProfit"])
        require(
            q * current > 0 and entry > 0 and abs(current - q * entry - floating) < Decimal(".0001"),
            "mark mismatch",
        )
        marks[p["symbol"]] = floating
    events = defaultdict(list)
    for t in trades:
        events[t["symbol"]].append((t["time"], int(t["id"]), t))
    for r in income:
        if r["incomeType"] == "FUNDING_FEE":
            events[r["symbol"]].append((r["time"], -1, r))
    episodes = []
    for sym, rows in events.items():
        rows.sort(key=lambda e: e[:2])
        qty = ZERO
        for i, (stamp, kind, t) in enumerate(rows):
            if not qty:
                cash = paid = avg = ZERO
                streak = count = 0
                triggers = {}
            if kind < 0:
                fee = money(t["income"])
                cash += fee
                paid += fee
                count += 1
                streak = streak + 1 if fee < 0 else 0
                budget = -paid >= abs(qty) * avg * Decimal(".002")
                fired = dict(budget=budget, streak=streak >= 3, either=budget or streak >= 3)
                if timing_control:
                    fired["third"] = count == 3
                for rule, hit in fired.items():
                    if hit and rule not in triggers:
                        next_event = rows[i + 1][0] if i + 1 < len(rows) else None
                        triggers[rule] = (stamp, qty, avg, cash, next_event)
                continue
            price = money(t["price"])
            require(price > 0, "bad price")
            delta = money(t["qty"]) * (1 if t["side"] == "BUY" else -1)
            if qty * delta >= 0:
                avg = (qty * avg + delta * price) / (qty + delta)
            cash += money(t["realizedPnl"]) - money(t["commission"])
            qty += delta
            if not qty:
                episodes.append((sym, False, cash, triggers))
        if qty:
            episodes.append((sym, True, cash + marks[sym], triggers))
    return episodes


def _target(trigger, delay, observed):
    stamp, _, _, _, following = trigger
    when = (stamp // HOUR + delay + 1) * HOUR
    if following is not None and following // 1000 <= when // 1000:
        return "superseded"
    if when + 60000 > observed:
        return "pending"
    return when


def needed(income, trades, positions, observed, *, timing_control=False):
    """Return only completed minute opens, irrespective of their price."""
    result = set()
    for s, _, _, triggers in _episodes(income, trades, positions, timing_control):
        for item in triggers.values():
            for lag in (0, 1):
                t = _target(item, lag, observed)
                if type(t) is int:
                    result.add((s, t))
    return sorted(result)


def _scenario(episodes, rule, delay, allowance, observed, quotes):
    counts = dict(open=0, closed=0, superseded=0, pending=0)
    effects = {"open": [], "closed": []}
    for sym, active, actual, triggers in episodes:
        if rule not in triggers:
            continue
        trig = triggers[rule]
        t = _target(trig, delay, observed)
        if type(t) is not int:
            counts[t] += 1
            continue
        require((sym, t) in quotes, "missing candle")
        start, opening, close = quotes[sym, t]
        price = money(opening)
        require(
            type(start) is int and start == t and type(close) is int and close == t + 59999 and price > 0,
            "invalid candle",
        )
        _, qty, avg, cash, _ = trig
        net = cash + qty * (price - avg) - abs(qty) * price * allowance / 10000
        group = "open" if active else "closed"
        counts[group] += 1
        effects[group].append(net - actual)
    values = effects["open"] + effects["closed"]
    delta = sum(values, ZERO)
    return dict(
        **counts,
        delta=str(delta),
        open_effect=str(sum(effects["open"], ZERO)),
        closed_effect=str(sum(effects["closed"], ZERO)),
        without_best=str(delta - max([ZERO] + values)),
        improved=sum(n > 0 for n in values),
    )


def _timing(episodes, observed, quotes, results, robust):
    paired = {}
    for label, lag in (("first", 0), ("later", 1)):
        for cost in (20, 40):
            key = label + str(cost)
            deltas = []
            for ep in episodes:
                row = [
                    money(_scenario([ep], rule, lag, cost, observed, quotes)["delta"])
                    for rule in ("streak", "third")
                ]
                deltas.append(row[0] - row[1])
            delta = sum(deltas, ZERO)
            check = money(results["streak"][key]["delta"]) - money(results["third"][key]["delta"])
            require(abs(delta - check) < Decimal(".00000001"), "paired delta mismatch")
            paired[key] = dict(
                differences=sum(v != 0 for v in deltas),
                delta=str(delta),
                without_best=str(delta - max([ZERO] + deltas)),
            )
    supported = robust["streak"] and all(
        money(row["without_best"]) > 0 and not results["third"][key]["pending"] for key, row in paired.items()
    )
    return dict(paired=paired, direction_supported=supported)


def compare(income, trades, positions, tags, wallet, start, observed, floating, quotes, *, timing_control=False):
    require(
        type(observed) is int and observed > start and all(t["time"] <= observed for t in income + trades),
        "unsynchronized observation",
    )
    book = reconcile(income, trades, positions, tags, wallet, start)
    episodes = _episodes(income, trades, positions, timing_control)
    actual = money(wallet) + money(floating) - 5000
    open_net = sum((value for _, active, value, _ in episodes if active), ZERO)
    require(abs(sum((v for _, _, v, _ in episodes), ZERO) - actual) < Decimal(".00001"), "equity mismatch")
    closed = sum((money(r["net"]) for r in book["closed"].values()), ZERO)
    require(abs(actual - open_net - closed) < Decimal(".00001"), "closed mismatch")
    proof = sum(
        (money(r["net"]) for owner, r in book["closed"].items() if "GATE" in owner and owner.endswith("_PROOF")),
        ZERO,
    )
    results = {}
    robust = {}
    for rule in RULES + (("third",) if timing_control else ()):
        cases = results[rule] = {}
        for label, delay in (("first", 0), ("later", 1)):
            for cost in (20, 40):
                cases[label + str(cost)] = _scenario(episodes, rule, delay, cost, observed, quotes)
        robust[rule] = all(c["pending"] == 0 and money(c["without_best"]) > 0 for c in cases.values())
    return dict(
        entries_authorized=False,
        episodes=len(episodes),
        actual=str(actual),
        open_net=str(open_net),
        closed_net=str(closed),
        proof_net=str(proof),
        results=results,
        robust=robust,
        **(_timing(episodes, observed, quotes, results, robust) if timing_control else {}),
    )
