"""UTP-234: fixture service identity checked before dispatch."""

import pytest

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
    d = FixtureMemoryDispatcher(
        {"service_name": "svc", "identity_label": "id",
         "binding_version": "1"})
    assert d.dispatch(
        presented_binding={"service_name": " svc ",
                           "identity_label": "id",
                           "binding_version": "1"},
        memory_key="k", memory_value=1)["dispatched"]


def test_m16_approved_binding_and_memory_key_validated():
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher(
            {"service_name": " ", "identity_label": "id",
             "binding_version": "1"})
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher("junk")
    d = FixtureMemoryDispatcher(APPROVED)
    out = d.dispatch(presented_binding=dict(APPROVED),
                     memory_key=" ", memory_value=1)
    assert out["dispatched"] is False and d.memory == {}


def test_m16_exact_memory_key():
    # Corrected: a padded key is a shadow of the unpadded key, so it
    # is refused typed instead of stored as a distinct exact key.
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    dispatcher.dispatch(presented_binding=dict(APPROVED),
                        memory_key="key", memory_value="value")
    result = dispatcher.dispatch(presented_binding=dict(APPROVED),
                                 memory_key=" key ", memory_value="x")
    assert result["dispatched"] is False
    assert result["reason"] == "invalid_memory_key"
    assert dispatcher.memory == {"key": "value"}


def test_m16_lowercase_approved_binding():
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher({**APPROVED,
                                 "service_name": "Fixture-Memora"})


# --- Muse 002 fix regressions (claim 8086017215) ---

def test_hostile_str_subclass_never_invoked_or_echoed():
    class Hostile(str):
        def strip(self, *args):
            raise RuntimeError("caller-text-xyz")

        def __eq__(self, other):
            raise RuntimeError("caller-text-xyz")

    dispatcher = FixtureMemoryDispatcher(APPROVED)
    result = dispatcher.dispatch(
        presented_binding={**APPROVED,
                           "identity_label": Hostile("dummy-identity-a")},
        memory_key="k", memory_value=1)
    assert result["dispatched"] is False
    assert result["reason"] == "mismatched_binding:identity_label"
    assert "caller-text-xyz" not in str(result)
    assert dispatcher.memory == {}


def test_split_and_shaped_credential_identities_refused():
    for label in ("sec ret", "s-e-c-r-e-t", "sk-live-1234567890",
                  "ghp_1234567890", "ｓｅｃｒｅｔ", "sеcret"):
        with pytest.raises(ValueError) as excinfo:
            FixtureMemoryDispatcher({**APPROVED, "identity_label": label})
        assert label not in str(excinfo.value)
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    for key in ("sec ret", "sk-live-1234567890"):
        result = dispatcher.dispatch(presented_binding=dict(APPROVED),
                                     memory_key=key, memory_value=1)
        assert result["dispatched"] is False
        assert result["reason"] == "invalid_memory_key"
        assert key not in str(result)
    assert dispatcher.memory == {}


def test_memory_value_copied_not_aliased():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    value = {"items": ["a"]}
    dispatcher.dispatch(presented_binding=dict(APPROVED),
                        memory_key="k", memory_value=value)
    value["items"].append("MUTATED")
    value["extra"] = True
    assert dispatcher.memory == {"k": {"items": ["a"]}}


def test_credential_and_unbounded_values_refused():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    for value in ("sk-live-1234567890", "x" * 100000,
                  ["y"] * 5000, float("inf"), 10 ** 400):
        result = dispatcher.dispatch(presented_binding=dict(APPROVED),
                                     memory_key="k", memory_value=value)
        assert result["dispatched"] is False
        assert result["reason"] == "invalid_memory_value"
    assert dispatcher.memory == {}


def test_extra_binding_fields_refused_whole():
    with pytest.raises(ValueError):
        FixtureMemoryDispatcher({**APPROVED, "admin": True})
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    result = dispatcher.dispatch(
        presented_binding={**APPROVED, "admin": True},
        memory_key="k", memory_value=1)
    assert result["dispatched"] is False
    assert result["reason"] == "unexpected_binding_fields"
    assert "admin" not in str(result)
    assert dispatcher.memory == {}


def test_shadow_memory_keys_refused():
    dispatcher = FixtureMemoryDispatcher(APPROVED)
    dispatcher.dispatch(presented_binding=dict(APPROVED),
                        memory_key="key", memory_value=1)
    for key in ("ｋｅｙ", "ke\u0301y", "key\u200b", "key\x00"):
        result = dispatcher.dispatch(presented_binding=dict(APPROVED),
                                     memory_key=key, memory_value=2)
        assert result["dispatched"] is False
        assert result["reason"] == "invalid_memory_key"
    assert dispatcher.memory == {"key": 1}



def test_m16_credential_separator_variants_refused_not_echoed():
    for bad in ("sk_live_12345678", "s k_live_12345678",
                "sk.live.12345678", "sk%2dlive-12345678",
                "ghp.12345678", "github-pat-12345678",
                "eyj12345678", "\u0301\u0300"):
        with pytest.raises(ValueError):
            FixtureMemoryDispatcher({**APPROVED, "identity_label": bad})
        dispatcher = FixtureMemoryDispatcher(APPROVED)
        result = dispatcher.dispatch(
            presented_binding=APPROVED, memory_key=bad,
            memory_value="value-a")
        assert result["dispatched"] is False, bad
        assert bad not in repr(result)
        result = dispatcher.dispatch(
            presented_binding=APPROVED, memory_key="key-a",
            memory_value=bad)
        assert result["dispatched"] is False, bad
        assert bad not in repr(result)


def test_m16_spaced_sk_live_and_eyj_refused():
    for bad in ("s k_live_12345678", "eyj12345678"):
        with pytest.raises(ValueError):
            FixtureMemoryDispatcher({**APPROVED, "identity_label": bad})
