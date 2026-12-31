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
    assert feed.cursor("agent-b", "fake-key-b") == 0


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
    assert feed.cursor("agent-a", "fake-key-a") == 0


def test_typed_identity_and_duplicate_events():
    # Duplicate event_id is invalid config (stated disposition).
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}, {"event_id": "e1"}]}})
    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}]}})
    # Padded identity is denied (contradictory prior expectation fixed).
    with pytest.raises(IdentityDenied):
        feed.access(" agent-a ", "k", "e1")
    with pytest.raises(IdentityDenied):
        feed.access(True, True, True)
    with pytest.raises(IdentityDenied):
        feed.access([], "k", [])


def test_m16_padded_key_denied_and_cursor_authenticated():
    feed = make_feed()
    with pytest.raises(IdentityDenied):
        feed.access("agent-a", " fake-key-a ", "e1")
    with pytest.raises(IdentityDenied):
        feed.cursor("agent-a")
    with pytest.raises(IdentityDenied):
        feed.cursor("agent-a", "wrong")
    assert feed.cursor("agent-a", "fake-key-a") == 0


def test_m16_duplicate_padded_identity_rejected():
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-a": {"key": "k1", "events": []},
                            " agent-a ": {"key": "k2", "events": []}})


def test_m16_surrogate_oversize_and_hostile_typed():
    feed = IdentityScopedFeed(
        {"agent-a": {"key": "k", "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed.access("x" * 1000000, "k", "e1")
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-a": {"key": "k", "events": "e1"}})
    with pytest.raises(ValueError):
        IdentityScopedFeed(
            {"agent-a": {"key": "k", "events": (e for e in [])}})

    class Hostile(dict):
        def items(self):
            raise RuntimeError("SECRET-VALUE")

    try:
        IdentityScopedFeed({"agent-a": Hostile(key="k", events=[])})
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "SECRET-VALUE" not in str(exc)


def test_m16_unknown_event_and_returned_copy_isolation():
    feed = make_feed()
    with pytest.raises(IdentityDenied):
        feed.access("agent-a", "fake-key-a", "no-such-event")
    event = feed.access("agent-a", "fake-key-a", "e1")
    event["payload"] = "mutated"
    assert feed.access("agent-a", "fake-key-a", "e1")["payload"] == "inert"


def test_m16_secret_event_fields_stripped():
    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1", "secret": "x", "payload": "ok"}]}})
    event = feed.access("agent-a", "k", "e1")
    assert "secret" not in event
    assert event["payload"] == "ok"


def test_m16_bounds_enforced():
    with pytest.raises(ValueError):
        IdentityScopedFeed({f"agent-{i}": {"key": "k", "events": []} for i in range(1001)})
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": f"e{i}"} for i in range(1001)]}})


def test_m16_exact_type_and_secret_fields():
    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1", "token": "x", "nested": {"a": 1}}]}})
    event = feed.access("agent-a", "k", "e1")
    assert "token" not in event
    assert "nested" not in event


def test_m16_padded_identity_denied():
    import pytest
    from memora.identity_feed import IdentityDenied, IdentityScopedFeed

    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed.access(" agent-a ", "k", "e1")


def test_m16_fullwidth_identity_denied():
    import pytest
    from memora.identity_feed import IdentityDenied, IdentityScopedFeed

    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed.access("ａｇｅｎｔ-a", "k", "e1")


def test_m16_akia_identity_denied():
    import pytest
    from memora.identity_feed import IdentityDenied, IdentityScopedFeed

    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed.access("AKIA1234567890ABCDEF", "k", "e1")


def test_m16_non_ascii_key_denied():
    import pytest
    from memora.identity_feed import IdentityDenied, IdentityScopedFeed

    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed.access("agent-a", "kéy", "e1")


def test_m16_oversize_configured_key_denied():
    import pytest
    from memora.identity_feed import IdentityDenied, IdentityScopedFeed

    feed = IdentityScopedFeed({"agent-a": {"key": "k" * 513, "events": [{"event_id": "e1"}]}})
    with pytest.raises(IdentityDenied):
        feed.access("agent-a", "k" * 513, "e1")


def test_x3_blank_or_padded_configured_key_never_authenticates():
    for bad_key in ("", "   ", " k ", "k "):
        feed = IdentityScopedFeed(
            {"agent-a": {"key": bad_key, "events": [{"event_id": "e1"}]}})
        with pytest.raises(IdentityDenied):
            feed.access("agent-a", bad_key, "e1")


def test_x3_percent_homoglyph_combining_jwt_identity_denied():
    feed = make_feed()
    for ident in ("agent%2da", "аgent-a", "́", "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.signature"):
        with pytest.raises(IdentityDenied):
            feed.access(ident, "fake-key-a", "e1")


def test_x3_credential_fields_and_values_stripped_numbers_bounded():
    feed = IdentityScopedFeed({"agent-a": {"key": "k", "events": [{
        "event_id": "e1", "api-key": "x", "auth": "y",
        "note": "secret-value", "nan": float("nan"),
        "huge": 10 ** 400, "ok": 3, "payload": "inert"}]}})
    event = feed.access("agent-a", "k", "e1")
    for field in ("api-key", "auth", "note", "nan", "huge"):
        assert field not in event
    assert event["ok"] == 3 and event["payload"] == "inert"


def test_x3_hostile_containers_refused_not_iterated():
    class HostileList(list):
        def __iter__(self):
            raise KeyboardInterrupt("caller-marker")
    class HostileDict(dict):
        def items(self):
            raise KeyboardInterrupt("caller-marker")
    with pytest.raises(ValueError):
        IdentityScopedFeed(HostileDict())
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-a": {"key": "k", "events": HostileList()}})
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-a": HostileDict(key="k", events=[])})


def test_x3_case_shadow_stated_and_state_unforgeable():
    with pytest.raises(ValueError):
        IdentityScopedFeed({"Agent-A": {"key": "k1", "events": []},
                            "agent-a": {"key": "k2", "events": []}})
    feed = make_feed()
    assert feed.access("AGENT-A", "fake-key-a", "e1")["payload"] == "inert"
    assert not hasattr(feed, "_IdentityScopedFeed__subs")
    with pytest.raises(AttributeError):
        feed._IdentityScopedFeed__subs = {}


def test_m16_separator_credential_refused_benign_labels():
    for bad in ("s.e.c.r.e.t-1", "s/e/c/r/e/t-1", "%73ecret-1"):
        feed = IdentityScopedFeed({bad: {"key": "k", "events": [{"event_id": "e1", "note": bad}]}})
        with pytest.raises(IdentityDenied):
            feed.access(bad, "k", "e1")
    feed = IdentityScopedFeed({
        "agent-a": {"key": "k", "events": [{"event_id": "e1", "note": "s.e.c.r.e.t-1", "other": "%73ecret"}]}})
    event = feed.access("agent-a", "k", "e1")
    assert "note" not in event and "other" not in event
    for good in ("secretary", "token-1", "password-1"):
        feed = IdentityScopedFeed({good: {"key": "k", "events": [{"event_id": "e1"}]}})
        assert feed.access(good, "k", "e1")["event_id"] == "e1"


def test_muse11_residual_variants_shadow():
    for bad in ("aiza123", "key-1"):
        feed = IdentityScopedFeed({bad: {"key": "k", "events": [{"event_id": "e1"}]}})
        with pytest.raises(IdentityDenied):
            feed.access(bad, "k", "e1")
    feed = IdentityScopedFeed({"secretary-1": {"key": "k", "events": [{"event_id": "e1"}]}})
    assert feed.access("secretary-1", "k", "e1")["event_id"] == "e1"
    with pytest.raises(ValueError):
        IdentityScopedFeed({"agent-1": {"key": "k", "events": []}, "agent_1": {"key": "k2", "events": []}})
