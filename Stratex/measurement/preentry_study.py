"""Offline counterfactual, holding observed opportunity and exit paths fixed."""

from collections import defaultdict, Counter
from decimal import Decimal

from measurement.demo_settled_book import money, require

POLICIES = ("control", "budget", "streak", "either", "one_active", "one_daily")


def simulate(episodes, policy):
    """Latch an owner only on prior accepted closes after a one-minute lag."""
    require(policy in POLICIES, "unknown counterfactual")
    episodes = list(episodes)
    ties = Counter((r["start"], r["owner"]) for r in episodes)
    active = {}
    days = set()
    pending = defaultdict(Decimal)
    pnl = defaultdict(Decimal)
    streak = defaultdict(int)
    halted = set()
    closed = opened = blocked = wins = 0
    net = Decimal(0)
    for row in sorted(episodes, key=lambda x: x["start"]):
        t, end, name = row["start"], row["end"], row["owner"]
        require(type(t) is int and t > 0 and (end is None or (type(end) is int and end >= t)), "invalid episode")
        require(name and name != "unattributed", "unknown strategy")
        if name in ("V43_GATE2_PROOF", "V43_GATE3_PROOF"):
            continue
        # Group equal-time closes so input order cannot create a loss streak.
        for k in sorted(key for key in pending if key[0] + 60000 < t):
            _, owner = k
            result = pending.pop(k)
            pnl[owner] += result
            streak[owner] = streak[owner] + 1 if result < 0 else 0
            if (policy in ("budget", "either") and pnl[owner] <= -25) or (
                policy in ("streak", "either") and streak[owner] >= 3
            ):
                halted.add(owner)
        limit = policy in ("one_active", "one_daily")
        day = t // 86400000
        unavailable = name in active and (active[name] is None or active[name] + 60000 >= t)
        if (
            name in halted
            or (limit and ties[t, name] > 1)
            or (policy == "one_active" and unavailable)
            or (policy == "one_daily" and (day, name) in days)
        ):
            blocked += 1
            continue
        active[name] = end
        days.add((day, name))
        if end is None:
            opened += 1
            continue
        value = money(row["net"])
        pending[end, name] += value
        net += value
        wins += int(value > 0)
        closed += 1
    return dict(
        closed=closed, closed_net=str(net), wins=wins, open=opened, blocked=blocked, halted_at_entry=sorted(halted)
    )
