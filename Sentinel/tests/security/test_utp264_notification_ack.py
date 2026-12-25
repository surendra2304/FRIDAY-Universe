"""UTP-264: notification unverified until mock channel ack."""

from sentinel.core.policy.notification_ack import MockNotificationChannel


def test_explicit_ack_correct_action_channel_delivers():
    channel = MockNotificationChannel(channel_id="fixture-channel")
    result = channel.send(action_id="fixture-action-1",
                          channel_id="fixture-channel")
    assert result["status"] == "delivered"
    assert result["receipt"]["action_id"] == "fixture-action-1"
    assert result["receipt"]["channel_id"] == "fixture-channel"
    assert channel.status("fixture-action-1")["status"] == "delivered"


def test_queued_no_receipt_stays_unverified():
    channel = MockNotificationChannel(channel_id="fixture-channel",
                                      acknowledge=False)
    result = channel.send(action_id="fixture-action-1",
                          channel_id="fixture-channel")
    assert result["status"] == "unverified"
    assert result["reason"] == "queued_no_recipient_receipt"
    assert result["receipt"] is None


def test_missing_route_unverified_no_effect():
    channel = MockNotificationChannel(channel_id="fixture-channel",
                                      route_available=False)
    result = channel.send(action_id="fixture-action-1",
                          channel_id="fixture-channel")
    assert result["status"] == "unverified"
    assert result["reason"] == "missing_route"
    assert channel.effects == 0


def test_retry_no_duplicate_effect():
    channel = MockNotificationChannel(channel_id="fixture-channel")
    first = channel.send(action_id="fixture-action-1",
                         channel_id="fixture-channel")
    second = channel.send(action_id="fixture-action-1",
                          channel_id="fixture-channel")
    assert first["receipt"] == second["receipt"]
    assert channel.effects == 1


def test_queued_no_ack_retry_no_duplicate_effect():
    channel = MockNotificationChannel(channel_id="fixture-channel",
                                      acknowledge=False)
    first = channel.send(action_id="a1", channel_id="fixture-channel")
    retry = channel.send(action_id="a1", channel_id="fixture-channel")
    assert first["status"] == retry["status"] == "unverified"
    assert channel.effects == 1


def test_blank_identity_never_delivered():
    channel = MockNotificationChannel(channel_id="")
    out = channel.send(action_id=" ", channel_id="")
    assert out["status"] == "unverified"
    assert out["reason"] == "invalid_identity"
    assert out["receipt"] is None
    assert out["effects"] == 0


def test_string_flags_never_deliver():
    for kwargs in ({"route_available": "false"}, {"acknowledge": "false"}):
        ch = MockNotificationChannel(channel_id="fixture-channel", **kwargs)
        out = ch.send(action_id="fixture-action-1",
                      channel_id="fixture-channel")
        assert out["status"] == "unverified"


def test_status_unhashable_typed():
    ch = MockNotificationChannel(channel_id="fixture-channel")
    assert ch.status([])["status"] == "unverified"
