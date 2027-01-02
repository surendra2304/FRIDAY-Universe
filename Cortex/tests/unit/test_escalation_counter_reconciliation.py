"""Escalation counter reconciliation (TASK-P22-142 follow-up).

Per process epoch, ``fires == attempts + streak_suppressed`` must hold
from cumulative counters, not from the capped retained lists
(``escalations`` last 20, notifier ``deliveries`` last 50). Before this
fix, streak-suppressed fires incremented the fire list with no counter
anywhere, and attempts/delivered were retained-list lengths, so the
ratio could not be reconciled once either cap bound (the gap-13 /
gap-2 epochs).
"""

from __future__ import annotations

import asyncio

from cortex_core.resilience import (
    EscalationNotifier,
    HealingRun,
    HealthRegistry,
    SelfHealingLoop,
    SelfHealingSupervisor,
)
from datetime import datetime, timezone


def _run(coro):
    return asyncio.run(coro)


def _healing_run() -> HealingRun:
    return HealingRun(started_at=datetime.now(timezone.utc))


class _DeliveringNotifier(EscalationNotifier):
    """Notifier double that lands every delivery without a channel."""

    def __init__(self) -> None:
        super().__init__(webhook_url=None)
        self.calls = 0

    async def deliver(self, escalation):
        # Mirror the real notifier's counting points.
        self._attempts_total += 1
        self.calls += 1
        record = {
            "subsystem": escalation.get("subsystem"),
            "reason": escalation.get("reason"),
            "channel": self.channel,
            "fire_id": escalation.get("fire_id"),
            "delivered": True,
            "detail": "delivered",
        }
        self._retain(record)
        return record


def test_streak_suppressed_fires_reconcile():
    registry = HealthRegistry()
    notifier = _DeliveringNotifier()
    supervisor = SelfHealingSupervisor(registry, notifier=notifier)
    run = _healing_run()
    for _ in range(5):
        _run(supervisor._escalate({"subsystem": "redis", "reason": "down"}, run))

    counters = supervisor.escalation_counters()
    assert counters["fires"] == 5
    assert counters["attempts"] == 1
    assert counters["streak_suppressed"] == 4
    assert counters["delivered"] == 1
    assert counters["reconciles"] is True
    # Fire IDs are per-epoch monotonic and carried into delivery records.
    assert [e["fire_id"] for e in supervisor.escalations] == [1, 2, 3, 4, 5]
    suppressed = [d for d in run.escalations_delivered if not d["delivered"]]
    assert [d["fire_id"] for d in suppressed] == [2, 3, 4, 5]


def test_counters_survive_retained_list_caps():
    registry = HealthRegistry()
    notifier = _DeliveringNotifier()
    supervisor = SelfHealingSupervisor(registry, notifier=notifier)
    run = _healing_run()
    # 60 distinct subsystems: every fire attempts; both caps bind
    # (20 retained fires, 50 retained attempts).
    for i in range(60):
        _run(supervisor._escalate({"subsystem": f"sub{i}", "reason": "down"}, run))
    # Plus streak-suppressed repeats of the first subsystem.
    for _ in range(13):
        _run(supervisor._escalate({"subsystem": "sub0", "reason": "down"}, run))

    counters = supervisor.escalation_counters()
    assert counters["fires"] == 73
    assert counters["attempts"] == 60
    assert counters["streak_suppressed"] == 13
    assert counters["delivered"] == 60
    assert counters["reconciles"] is True
    assert counters["escalations_retained"] == 20
    assert counters["escalations_retained_cap"] == 20
    assert counters["attempts_retained"] == 50
    assert counters["attempts_retained_cap"] == 50
    status = notifier.status()
    assert status["attempts"] == 60
    assert status["delivered"] == 60


def test_no_channel_attempts_count_and_trim():
    notifier = EscalationNotifier(webhook_url=None)
    for i in range(55):
        _run(notifier.deliver({"subsystem": "redis", "reason": "down", "fire_id": i + 1}))
    status = notifier.status()
    assert status["attempts"] == 55
    assert status["delivered"] == 0
    assert status["attempts_retained"] == 50
    assert status["last_attempt"]["fire_id"] == 55


def test_loop_status_exposes_counters():
    registry = HealthRegistry()
    notifier = _DeliveringNotifier()
    supervisor = SelfHealingSupervisor(registry, notifier=notifier)
    loop = SelfHealingLoop(supervisor)
    run = _healing_run()
    for _ in range(3):
        _run(supervisor._escalate({"subsystem": "redis", "reason": "down"}, run))
    status = loop.status()
    assert status["escalation_counters"]["fires"] == 3
    assert status["escalation_counters"]["streak_suppressed"] == 2
    assert status["escalation_counters"]["reconciles"] is True
    assert status["escalation_channel"]["streak_suppressed"] == 2
    assert status["escalation_channel"]["attempts"] == 1
