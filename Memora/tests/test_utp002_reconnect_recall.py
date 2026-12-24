"""UTP-002: corrected value only, owner only, after reconnect."""

from memora_upgrade.reconnect_recall import ReconnectRecall


def _stored():
    store = ReconnectRecall()
    result = store.state_preference(
        owner_id="owner-1", key="tea", value="with sugar",
        corrected_value="without sugar", turn_stamp=100)
    assert result["complete"]
    return store


def test_owner_hears_only_corrected_value_guest_cannot():
    store = _stored()
    owner = store.recall(requester_id="owner-1", owner_id="owner-1",
                         key="tea")
    assert owner["complete"]
    assert owner["spoken_answer"] == "without sugar"
    assert owner["transcript"] == owner["spoken_answer"]
    assert owner["receipt"]["value"] == owner["spoken_answer"]
    assert "with sugar" != owner["spoken_answer"]
    guest = store.recall(requester_id="guest-1", owner_id="owner-1",
                         key="tea")
    assert guest["complete"] is False
    assert guest["spoken_answer"] is None
    assert "sugar" not in str(guest)


def test_provisional_disconnect_never_durable():
    store = ReconnectRecall()
    result = store.state_preference(
        owner_id="owner-1", key="tea", value="with sugar",
        turn_stamp=100, completed=False)
    assert result["status"] == "provisional"
    assert store.recall(requester_id="owner-1", owner_id="owner-1",
                        key="tea")["status"] == "not_found"


def test_delete_fixture_removes_fact():
    store = _stored()
    assert store.delete_fixture(owner_id="owner-1",
                                key="tea")["complete"]
    assert store.recall(requester_id="owner-1", owner_id="owner-1",
                        key="tea")["status"] == "not_found"


def test_whitespace_and_huge_int_rejected_typed():
    store = ReconnectRecall()
    for kw in (dict(owner_id=" ", key="tea", value="x", turn_stamp=1),
               dict(owner_id="o", key=" ", value="x", turn_stamp=1),
               dict(owner_id="o", key="tea", value=" ", turn_stamp=1),
               dict(owner_id="o", key="tea", value="x",
                    corrected_value=" ", turn_stamp=1),
               dict(owner_id="o", key="tea", value="x",
                    turn_stamp=10**400),
               dict(owner_id="o", key="tea", value="x",
                    turn_stamp=float("inf"))):
        assert store.state_preference(**kw)["complete"] is False, kw
    assert store.recall(requester_id=" ", owner_id="o",
                        key="tea")["complete"] is False
