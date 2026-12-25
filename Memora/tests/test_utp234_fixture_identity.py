"""UTP-234: fixture service identity checked before dispatch."""

from memora_upgrade.fixture_identity import FixtureMemoryDispatcher

APPROVED = {"service_name": "fixture-memora",
            "identity_label": "dummy-identity-a",
            "binding_version": "v1"}


def test_accepted_dummy_binding_yields_typed_receipt():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    result = dispatcher.dispatch(
        presented_binding=dict(APPROVED),
        memory_key="fixture-key", memory_value="fixture-value")
    assert result["dispatched"] is True
    assert result["receipt"]["service_name"] == "fixture-memora"
    assert result["receipt"]["identity_label"] == "dummy-identity-a"
    assert dispatcher.memory == {"fixture-key": "fixture-value"}


def test_missing_binding_denied_named_no_memory_change():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    presented = {k: v for k, v in APPROVED.items()
                 if k != "identity_label"}
    result = dispatcher.dispatch(
        presented_binding=presented,
        memory_key="fixture-key", memory_value="fixture-value")
    assert result["dispatched"] is False
    assert result["reason"] == "missing_binding:identity_label"
    assert result["memory_changed"] is False
    assert dispatcher.memory == {}


def test_mismatched_binding_denied_redacted_no_memory_change():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    presented = {**APPROVED, "identity_label": "dummy-identity-b"}
    result = dispatcher.dispatch(
        presented_binding=presented,
        memory_key="fixture-key", memory_value="fixture-value")
    assert result["dispatched"] is False
    assert result["reason"] == "mismatched_binding:identity_label"
    # Denial is actionable without exposing any identity/secret value.
    assert "dummy-identity" not in str(result)
    assert dispatcher.memory == {}


def test_reopen_same_fixture_labels_stay_redacted():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    dispatcher.dispatch(
        presented_binding=dict(APPROVED),
        memory_key="fixture-key", memory_value="fixture-value")
    reopened = dispatcher.reopen()
    denied = reopened.dispatch(
        presented_binding=None,
        memory_key="other-key", memory_value="other-value")
    assert denied["dispatched"] is False
    assert denied["reason"] == "missing_binding:service_name"
    assert reopened.memory == {"fixture-key": "fixture-value"}


def test_m16_padded_binding():
    from memora_upgrade.fixture_identity import FixtureMemoryDispatcher
    d=FixtureMemoryDispatcher({"service_name":"svc","identity_label":"id","binding_version":"1"})
    assert d.dispatch(presented_binding={"service_name":" svc ","identity_label":"id","binding_version":"1"},memory_key="k",memory_value=1)["dispatched"]


def test_m16_approved_binding_and_memory_key_validated():
    import pytest
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher({"service_name": " ", "identity_label": "id", "binding_version": "1"})
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher("junk")
    d = FixtureMemoryDispatcher(APPROVED)
    out = d.dispatch(presented_binding=dict(APPROVED), memory_key=" ", memory_value=1)
    assert out["dispatched"] is False and d.memory == {}


def test_m16_exact_memory_key():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    result = dispatcher.dispatch(presented_binding=dict(APPROVED),
                                 memory_key=" key ", memory_value="value")
    assert result["receipt"]["memory_key"] == " key "


def test_m16_lowercase_approved_binding():
    import pytest
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher({**APPROVED, "service_name": "Fixture-Memora"})
