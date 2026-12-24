"""UTP-112: identity scope through safe feed acknowledgment."""

import pytest

from memora.identity_feed import IdentityDenied, IdentityScopedFeed


def make_feed():
    return IdentityScopedFeed({
        "agent-a": {"key": "fake-key-a",
                    "events": [{"event_id": "e1", "payload": "inert"}]},
        "agent-b": {"key": "fake-key-b", "events": []},
    })


def test_matching_identity_ack_advances_cursor_once():
    feed = make_feed()
    assert feed.access("agent-a", "fake-key-a", "e1")["payload"] == "inert"
    receipt = feed.acknowledge("agent-a", "fake-key-a", "e1")
    assert receipt["cursor"] == 1
    # Replay ack does not advance again.
    assert feed.acknowledge("agent-a", "fake-key-a", "e1")["cursor"] == 1
    assert feed.cursor("agent-b") == 0


def test_wrong_and_missing_identity_denied():
    feed = make_feed()
    with pytest.raises(IdentityDenied):
        feed.acknowledge("agent-b", "fake-key-b", "e1")
    with pytest.raises(IdentityDenied):
        feed.acknowledge("agent-a", "wrong", "e1")
    with pytest.raises(IdentityDenied):
        feed.acknowledge(None, None, "e1")
    # Configured fake key removed: explicit denial, no fallback.
    feed2 = IdentityScopedFeed(
        {"agent-a": {"key": None, "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed2.acknowledge("agent-a", "fake-key-a", "e1")
    assert feed.cursor("agent-a") == 0


def test_typed_identity_and_duplicate_events():
    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}, {"event_id": "e1"}]}})
    assert feed.access(" agent-a ", "k", "e1")["event_id"] == "e1"
    with pytest.raises(IdentityDenied):
        feed.access(True, True, True)
    with pytest.raises(IdentityDenied):
        feed.access([], "k", [])
