"""Tests for Worker PEL Recovery, Poison Message Handling, and Delivery Attempt Exhaustion."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest
from cortex_worker.main import (
    MAX_DELIVERY_ATTEMPTS,
    PEL_MIN_IDLE_MS,
    PEL_RECOVERY_INTERVAL_SECONDS,
    deliver_message,
    process_event_with_status,
    run_pel_recovery,
)


@pytest.mark.asyncio
async def test_poison_message_handling():
    """Poison message (unparseable or schema-invalid) is recognized and immediately ACKed."""
    mock_redis = AsyncMock()
    mock_orchestrator = MagicMock()
    delivery_attempts: dict[str, int] = {}

    status, result = await process_event_with_status("msg_poison_1", "invalid json {{", mock_orchestrator)
    assert status == "poison"
    assert result is None

    # deliver_message immediately acks poison messages
    acked = await deliver_message(mock_redis, "msg_poison_1", "invalid json {{", mock_orchestrator, delivery_attempts)
    assert acked is True
    mock_redis.xack.assert_called_once()


@pytest.mark.asyncio
async def test_pel_constants_and_configuration():
    """Verify PEL recovery settings align with 30s recovery interval and 30s min idle time."""
    assert PEL_MIN_IDLE_MS == 30000
    assert PEL_RECOVERY_INTERVAL_SECONDS == 30.0
    assert MAX_DELIVERY_ATTEMPTS == 5


@pytest.mark.asyncio
async def test_pel_recovery_exhaustion_via_times_delivered(monkeypatch):
    """Persisted delivery count is honored without re-running the workflow."""
    mock_redis = AsyncMock()
    mock_orchestrator = MagicMock()

    # Empty local in-memory delivery attempts (simulating fresh worker startup)
    delivery_attempts: dict[str, int] = {}

    # Redis returns an entry that has already been delivered 5 times
    mock_redis.xpending_range.return_value = [
        {
            "message_id": "msg_exhausted_99",
            "consumer": "worker-prev",
            "idle_time": 45000,
            "times_delivered": 5,
        }
    ]

    from cortex_worker import main as worker
    monkeypatch.setattr(worker, "PEL_RECOVERY_INTERVAL_SECONDS", 0)
    pending = mock_redis.xpending_range.return_value
    mock_redis.xpending_range.side_effect = [pending, asyncio.CancelledError()]
    mock_redis.xclaim.return_value = [("msg_exhausted_99", {"payload": "fixture"})]

    await run_pel_recovery(mock_redis, mock_orchestrator, delivery_attempts)

    mock_orchestrator.run_cognitive_loop.assert_not_called()
    mock_redis.xadd.assert_awaited_once()
    assert mock_redis.xadd.await_args.args[1]["payload"] == "fixture"
    mock_redis.xack.assert_awaited_once_with(worker.STREAM_NAME, worker.CONSUMER_GROUP, "msg_exhausted_99")
