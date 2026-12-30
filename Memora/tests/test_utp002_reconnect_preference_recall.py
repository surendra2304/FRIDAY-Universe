"""UTP-002: corrected preference recalled after reconnect, owner only."""

from memora_upgrade.reconnect_preference_recall import PreferenceStore


def test_owner_recalls_only_corrected_value_after_reconnect():
    store = PreferenceStore()
    result = store.state_preference(
        owner_id="owner-fixture", key="favourite colour",
        value="blue", corrected_value="green")
    assert result["stored"] is True
    assert result["receipt"]["value"] == "green"
    assert result["receipt"]["corrected"] is True
    recall = store.recall(requester_id="owner-fixture",
                          owner_id="owner-fixture",
                          key="favourite colour")
    assert recall["status"] == "recalled"
    assert recall["value"] == "green"
    assert "blue" not in recall["spoken_answer"]
    assert recall["session"] == "reconnected"


def test_guest_cannot_retrieve_owner_preference():
    store = PreferenceStore()
    store.state_preference(owner_id="owner-fixture", key="city",
                           value="Hyderabad")
    recall = store.recall(requester_id="guest-fixture",
                          owner_id="owner-fixture", key="city")
    assert recall["status"] == "denied_not_owner"
    assert recall["value"] is None


def test_provisional_text_creates_no_durable_fact():
    store = PreferenceStore()
    result = store.state_preference(
        owner_id="owner-fixture", key="city", value="provisional-city",
        confirmed=False)
    assert result["status"] == "provisional_not_stored"
    assert result["stored"] is False
    recall = store.recall(requester_id="owner-fixture",
                          owner_id="owner-fixture", key="city")
    assert recall["status"] == "not_found"
    assert recall["value"] is None


def test_invalid_inputs_and_fixture_deletion():
    store = PreferenceStore()
    for kwargs in [
            {"owner_id": "", "key": "city", "value": "x"},
            {"owner_id": "o", "key": "", "value": "x"},
            {"owner_id": "o", "key": "city", "value": "  "},
            {"owner_id": "o", "key": "city", "value": "x",
             "corrected_value": ""}]:
        assert store.state_preference(**kwargs)["stored"] is False
    store.state_preference(owner_id="o", key="city", value="fixture-city")
    assert store.delete_fixture(owner_id="o", key="city")["deleted"] is True
    recall = store.recall(requester_id="o", owner_id="o", key="city")
    assert recall["status"] == "not_found"
    assert store.delete_fixture(owner_id="o", key="city")["deleted"] is False


def test_padded_identity_and_delete_validation():
    store = PreferenceStore()
    store.state_preference(owner_id=" o ", key=" city ", value=" Pune ")
    out = store.recall(requester_id="o", owner_id="o", key="city")
    assert out["status"] == "recalled" and out["value"] == "Pune"
    assert store.delete_fixture(owner_id=[], key="city")["status"] == "invalid_request"
    assert store.delete_fixture(owner_id=" o ", key=" city ")["deleted"] is True
