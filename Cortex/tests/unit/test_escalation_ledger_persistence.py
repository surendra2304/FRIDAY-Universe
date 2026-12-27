"""Escalation-delivery counters persist across restarts (ledger file).

Counters only: attempts / delivered / suppressed_duplicates. Missing,
corrupt, or unwritable ledger must fail open — never break startup or
delivery. No channel/reason/secret is persisted.
"""

from __future__ import annotations

import asyncio
import json

from cortex_core.resilience import EscalationNotifier


def _run(coro):
    return asyncio.run(coro)


def test_counters_survive_restart(tmp_path):
    ledger = tmp_path / "ledger.json"
    first = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    _run(first.deliver({"subsystem": "redis", "reason": "down"}))
    _run(first.deliver({"subsystem": "redis", "reason": "down"}))
    assert first.status()["attempts"] == 2
    assert json.loads(ledger.read_text()) == {
        "attempts": 2,
        "delivered": 0,
        "suppressed_duplicates": 0,
    }
    restarted = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert restarted.status()["attempts"] == 2
    _run(restarted.deliver({"subsystem": "db", "reason": "down"}))
    assert restarted.status()["attempts"] == 3


def test_suppressed_and_delivered_counters_persist(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    notifier = EscalationNotifier(
        webhook_url="http://ops.local/alerts",
        dedupe_window_seconds=600,
        ledger_path=str(ledger),
    )

    class _Resp:
        status_code = 200

    class _Client:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def post(self, url, json):
            return _Resp()

    import httpx

    monkeypatch.setattr(httpx, "AsyncClient", _Client)
    _run(notifier.deliver({"subsystem": "redis", "reason": "down"}))
    _run(notifier.deliver({"subsystem": "redis", "reason": "down"}))  # suppressed
    status = notifier.status()
    assert (status["attempts"], status["delivered"], status["suppressed_duplicates"]) == (2, 1, 1)
    restarted = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    status = restarted.status()
    assert (status["attempts"], status["delivered"], status["suppressed_duplicates"]) == (2, 1, 1)


def test_corrupt_ledger_fails_open(tmp_path):
    ledger = tmp_path / "ledger.json"
    ledger.write_text("{not json", encoding="utf-8")
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert notifier.status()["attempts"] == 0
    record = _run(notifier.deliver({"subsystem": "redis", "reason": "down"}))
    assert record["delivered"] is False  # no channel; delivery path unbroken
    assert json.loads(ledger.read_text())["attempts"] == 1  # rewritten valid


def test_unwritable_ledger_fails_open(tmp_path):
    blocker = tmp_path / "blocker"
    blocker.write_text("file, not a directory", encoding="utf-8")
    ledger = blocker / "ledger.json"
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    record = _run(notifier.deliver({"subsystem": "redis", "reason": "down"}))
    assert record["delivered"] is False
    assert notifier.status()["attempts"] == 1  # in-process counters still work


def test_no_ledger_path_keeps_in_process_behaviour():
    notifier = EscalationNotifier(webhook_url="")
    _run(notifier.deliver({"subsystem": "redis", "reason": "down"}))
    assert notifier.status()["attempts"] == 1


def test_partial_or_negative_ledger_fails_open(tmp_path):
    # Missing keys: whole ledger rejected, counters start at 0, delivery works.
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({"attempts": 7}), encoding="utf-8")
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert notifier.status()["attempts"] == 0
    # Negative/inconsistent counters reject the whole ledger.
    ledger.write_text(
        json.dumps({"attempts": -3, "delivered": 2, "suppressed_duplicates": 1}),
        encoding="utf-8",
    )
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    status = notifier.status()
    assert (status["attempts"], status["delivered"], status["suppressed_duplicates"]) == (0, 0, 0)


def test_m16_ledger_rejects_coerced_or_inconsistent_counters(tmp_path):
    ledger = tmp_path / "ledger.json"
    cases = [
        {"attempts": True, "delivered": 0, "suppressed_duplicates": 0},
        {"attempts": "7", "delivered": 0, "suppressed_duplicates": 0},
        {"attempts": 7.0, "delivered": 0, "suppressed_duplicates": 0},
        {"attempts": 10**18, "delivered": 0, "suppressed_duplicates": 0},
        {"attempts": 1, "delivered": 2, "suppressed_duplicates": 0},
        {"attempts": 2, "delivered": 1, "suppressed_duplicates": 2},
    ]
    for data in cases:
        ledger.write_text(json.dumps(data), encoding="utf-8")
        notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
        status = notifier.status()
        assert (status["attempts"], status["delivered"],
                status["suppressed_duplicates"]) == (0, 0, 0), data


def test_two_live_instances_do_not_lose_updates(tmp_path):
    ledger = tmp_path / "ledger.json"
    first = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    second = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    _run(first.deliver({"subsystem": "a", "reason": "down"}))
    _run(second.deliver({"subsystem": "b", "reason": "down"}))
    _run(first.deliver({"subsystem": "c", "reason": "down"}))
    assert json.loads(ledger.read_text())["attempts"] == 3
    restarted = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert restarted.status()["attempts"] == 3


def test_cap_boundary_saturates_instead_of_resetting(tmp_path):
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({
        "attempts": 1_000_000_000, "delivered": 1_000_000_000,
        "suppressed_duplicates": 0,
    }), encoding="utf-8")
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    _run(notifier.deliver({"subsystem": "a", "reason": "down"}))
    status = notifier.status()
    assert (status["attempts"], status["delivered"]) == (1_000_000_000, 1_000_000_000)
    restarted = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert restarted.status()["attempts"] == 1_000_000_000  # not reset to 0


def test_ledger_path_types_typed(tmp_path):
    import pathlib

    import pytest

    ledger = tmp_path / "ledger.json"
    notifier = EscalationNotifier(webhook_url="", ledger_path=pathlib.Path(ledger))
    _run(notifier.deliver({"subsystem": "a", "reason": "down"}))
    assert json.loads(ledger.read_text())["attempts"] == 1
    for bad in (123, b"/tmp/ledger.json", 1.5, object()):
        with pytest.raises(TypeError):
            EscalationNotifier(webhook_url="", ledger_path=bad)
    assert EscalationNotifier(webhook_url="", ledger_path="  ").ledger_path is None


def test_symlinked_ledger_updates_target_and_keeps_link(tmp_path):
    target = tmp_path / "real-ledger.json"
    target.write_text(json.dumps({
        "attempts": 4, "delivered": 1, "suppressed_duplicates": 1,
    }), encoding="utf-8")
    link = tmp_path / "ledger.json"
    link.symlink_to(target)
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(link))
    assert notifier.status()["attempts"] == 4
    _run(notifier.deliver({"subsystem": "a", "reason": "down"}))
    assert link.is_symlink()
    assert json.loads(target.read_text())["attempts"] == 5


def test_oversize_or_extra_key_ledger_fails_open(tmp_path):
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({
        "attempts": 7, "delivered": 0, "suppressed_duplicates": 0,
        "extra": "x" * 5000,
    }), encoding="utf-8")
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert notifier.status()["attempts"] == 0
    ledger.write_text(json.dumps({
        "attempts": 7, "delivered": 0, "suppressed_duplicates": 0, "extra": 1,
    }), encoding="utf-8")
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert notifier.status()["attempts"] == 0


def test_private_counters_cannot_be_forged_by_assignment(tmp_path):
    import pytest

    ledger = tmp_path / "ledger.json"
    notifier = EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    notifier._attempts = 999  # casual assignment must not forge totals
    notifier._delivered_count = 999
    with pytest.raises(AttributeError):
        notifier.suppressed = 999
    _run(notifier.deliver({"subsystem": "a", "reason": "down"}))
    status = notifier.status()
    assert (status["attempts"], status["delivered"],
            status["suppressed_duplicates"]) == (1, 0, 0)
    assert json.loads(ledger.read_text())["attempts"] == 1


def test_ledger_path_never_logged(tmp_path, caplog):
    import logging

    ledger = tmp_path / "secret-shaped-dir" / "ledger.json"
    ledger.parent.mkdir()
    ledger.write_text("{not json", encoding="utf-8")
    with caplog.at_level(logging.DEBUG):
        EscalationNotifier(webhook_url="", ledger_path=str(ledger))
    assert "secret-shaped-dir" not in caplog.text
    assert str(ledger) not in caplog.text


def test_muse11_hostile_ledger_path_typed():
    import os
    import pytest
    class _EvilStr(str):
        def strip(self, *a):
            raise KeyboardInterrupt
    class _EvilPath(os.PathLike):
        def __fspath__(self):
            raise KeyboardInterrupt
    with pytest.raises(TypeError):
        EscalationNotifier(webhook_url="", ledger_path=_EvilStr("/tmp/x.json"))
    with pytest.raises(TypeError):
        EscalationNotifier(webhook_url="", ledger_path=_EvilPath())
