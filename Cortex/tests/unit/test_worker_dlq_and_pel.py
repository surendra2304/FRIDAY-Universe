"""
Unit tests for Redis Stream Worker DLQ quarantine and PEL recovery.
"""

from unittest.mock import AsyncMock, MagicMock
import asyncio
import pytest
from Cortex.apps.worker.src.cortex_worker.main import (
    DLQ_STREAM,
    MAX_DELIVERY_ATTEMPTS,
    STREAM_NAME,
    CONSUMER_GROUP,
    deliver_message,
    quarantine_and_ack,
    QUARANTINE_AND_ACK,
    run_pel_recovery,
)


@pytest.mark.asyncio
async def test_route_to_dlq_submits_event_and_ack_as_one_operation():
    redis_mock = AsyncMock()
    redis_mock.eval.return_value = 1
    message_id = "1729000000-0"
    payload = '{"bad": "data"}'
    reason = "Poison validation failure"

    assert await quarantine_and_ack(redis_mock, message_id, payload, reason, {})

    redis_mock.eval.assert_awaited_once()
    assert redis_mock.eval.await_args.args[:-1] == (
        QUARANTINE_AND_ACK, 2, STREAM_NAME, DLQ_STREAM, CONSUMER_GROUP,
        message_id, payload, reason,
    )
    assert redis_mock.eval.await_args.args[-1]
    redis_mock.xadd.assert_not_awaited()
    redis_mock.xack.assert_not_awaited()


@pytest.mark.asyncio
async def test_deliver_message_poison_quarantined_and_acknowledged():
    redis_mock = AsyncMock()
    orchestrator_mock = MagicMock()
    delivery_attempts = {}

    # Completely malformed JSON is poison
    poison_payload = "{invalid_json"

    acknowledged = await deliver_message(
        redis_client=redis_mock,
        message_id="msg_poison_1",
        payload_str=poison_payload,
        orchestrator=orchestrator_mock,
        delivery_attempts=delivery_attempts,
    )

    assert acknowledged is True
    # Verify DLQ quarantine
    redis_mock.eval.assert_awaited_once()
    assert redis_mock.eval.await_args.args[5:7] == ("msg_poison_1", poison_payload)
    redis_mock.xack.assert_not_awaited()
    assert "msg_poison_1" not in delivery_attempts


@pytest.mark.asyncio
async def test_deliver_message_max_attempts_quarantined_to_dlq():
    redis_mock = AsyncMock()
    orchestrator_mock = MagicMock()
    # Mock orchestrator raising error on processing
    orchestrator_mock.run_cognitive_loop = AsyncMock(side_effect=RuntimeError("Cognitive loop failure"))

    delivery_attempts = {"msg_retry_1": MAX_DELIVERY_ATTEMPTS - 1}
    # Valid JSON payload, but execution fails
    valid_payload = '{"event_id": "evt_1", "type": "page_view", "site_id": "site_test", "actor": {"id": "act_1", "type": "visitor"}}'

    acknowledged = await deliver_message(
        redis_client=redis_mock,
        message_id="msg_retry_1",
        payload_str=valid_payload,
        orchestrator=orchestrator_mock,
        delivery_attempts=delivery_attempts,
    )

    assert acknowledged is True
    # Verify quarantined to DLQ after exhausting attempts
    redis_mock.eval.assert_awaited_once()
    assert redis_mock.eval.await_args.args[5:7] == ("msg_retry_1", valid_payload)
    redis_mock.xack.assert_not_awaited()
    assert "msg_retry_1" not in delivery_attempts

@pytest.mark.asyncio
async def test_poison_message_stays_pending_when_quarantine_is_unavailable():
    redis_mock = AsyncMock()
    redis_mock.eval.side_effect = ConnectionError("DLQ unavailable")
    orchestrator = MagicMock()
    assert not await deliver_message(redis_mock, "2-0", "{broken", orchestrator, {})
    redis_mock.xack.assert_not_awaited()
    orchestrator.run_cognitive_loop.assert_not_called()


@pytest.mark.asyncio
async def test_restarted_worker_retains_exhausted_payload_until_quarantine_returns(monkeypatch):
    from Cortex.apps.worker.src.cortex_worker import main as worker
    monkeypatch.setattr(worker, "PEL_RECOVERY_INTERVAL_SECONDS", 0)
    redis_mock = AsyncMock()
    pending = [{"message_id": "3-0", "times_delivered": MAX_DELIVERY_ATTEMPTS}]
    redis_mock.xpending_range.side_effect = [pending, pending, asyncio.CancelledError()]
    redis_mock.xclaim.return_value = [("3-0", {"payload": '{"original": "body"}'})]
    redis_mock.eval.side_effect = [ConnectionError("DLQ unavailable"), 1]
    orchestrator = MagicMock()

    await run_pel_recovery(redis_mock, orchestrator, {})

    assert redis_mock.eval.await_count == 2
    assert redis_mock.eval.await_args.args[5:7] == ("3-0", '{"original": "body"}')
    redis_mock.xack.assert_not_awaited()
    orchestrator.run_cognitive_loop.assert_not_called()


def test_development_redis_quarantine_preserves_pending_on_bad_destination_and_dedupes():
    from Cortex.scripts.dev_redis import Store, RedisError

    store = Store()
    store.xgroup_create("events", "workers", mkstream=True)
    message = store.xadd("events", {"payload": "fixture"})
    store.xreadgroup("workers", "w1", "events", 1, None)
    store.set("dead", "wrong type")
    with pytest.raises(RedisError, match="WRONGTYPE"):
        store.quarantine_pending("events", "dead", "workers", message, "fixture", "reason", "now")
    assert store.xpending_summary("events", "workers")[0] == 1
    store.delete("dead")
    assert store.quarantine_pending("events", "dead", "workers", message, "fixture", "reason", "now") == 1
    assert store.quarantine_pending("events", "dead", "workers", message, "fixture", "reason", "now") == 0
    assert store.xlen("dead") == 1
    assert store.xpending_summary("events", "workers")[0] == 0
