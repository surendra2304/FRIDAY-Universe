"""UTP-068: authorized agent actually adopts a shared memory."""
import pytest

from app.memory_adoption import AdoptionPermissionError, MemoryAdoptionStore


def _store():
    store = MemoryAdoptionStore()
    store.put("mem-shared", owner="agent-a", scope="SHARED",
              key="fixture_colour", value="teal", allowed_agents={"agent-b"})
    store.put("mem-private", owner="agent-a", scope="PRIVATE",
              key="fixture_colour", value="decoy-red")
    return store


def test_adoption_receipt_and_decoy_absent():
    store = _store()
    result = store.adopt(agent_id="agent-b", key="fixture_colour")
    assert result["status"] == "adopted" and result["value"] == "teal"
    assert result["receipt"]["memory_id"] == "mem-shared"
    assert result["receipt"]["consumer"] == "agent-b"
    assert "decoy-red" not in str(result)
    denied = store.adopt(agent_id="agent-c", key="fixture_colour")
    assert denied["status"] == "missing_evidence" and denied["value"] is None


def test_removed_fact_missing_evidence_not_invented():
    store = _store()
    assert store.remove("mem-shared", owner="agent-a") is True
    gone = store.adopt(agent_id="agent-b", key="fixture_colour")
    assert gone["status"] == "missing_evidence" and gone["value"] is None


def test_bare_string_allowed_agents_rejected():
    store = MemoryAdoptionStore()
    with pytest.raises(ValueError):
        store.put("m", owner="o", scope="SHARED", key="k", value=1,
                  allowed_agents="agent-b")


def test_remove_strip_normalized_and_owner_checked():
    store = _store()
    # Padded identity is the same identity (no silent no-op).
    with pytest.raises(AdoptionPermissionError):
        store.remove(" mem-shared ", owner="agent-b")
    # Non-owner refusal leaves the record adoptable.
    assert store.adopt(agent_id="agent-b", key="fixture_colour")["value"] == "teal"
    assert store.remove(" mem-shared ", owner=" agent-a ") is True
    assert store.adopt(agent_id="agent-b", key="fixture_colour")["status"] == \
        "missing_evidence"
    # Absent record is a stated False, not an error.
    assert store.remove("mem-shared", owner="agent-a") is False


def test_remove_requires_owner_and_typed_identity():
    store = _store()
    with pytest.raises(ValueError):
        store.remove("mem-shared")
    for bad in (["mem-shared"], None, 7, "  ", "mem\ud800", "x" * 300):
        with pytest.raises(ValueError):
            store.remove(bad, owner="agent-a")
    with pytest.raises(ValueError):
        store.remove("mem-shared", owner=["agent-a"])
    with pytest.raises(ValueError):
        store.remove("mem-shared", owner="agent-a", requester="agent-b")
    # requester alias works for the owner.
    assert store.remove("mem-shared", requester="agent-a") is True


def test_dict_allowed_agents_rejected_not_key_iterated():
    store = MemoryAdoptionStore()
    with pytest.raises(ValueError):
        store.put("m", owner="agent-a", scope="SHARED", key="k", value=1,
                  allowed_agents={"agent-b": False})
    assert store.adopt(agent_id="agent-b", key="k")["status"] == \
        "missing_evidence"


def test_surrogate_identities_and_value_rejected():
    store = MemoryAdoptionStore()
    bad_puts = [
        dict(memory_id="m\ud800", owner="a", scope="PRIVATE", key="k", value=1),
        dict(memory_id="m", owner="a\ud800", scope="PRIVATE", key="k", value=1),
        dict(memory_id="m", owner="a", scope="PRIVATE", key="k\ud800", value=1),
        dict(memory_id="m", owner="a", scope="PRIVATE", key="k",
             value="x\ud800"),
        dict(memory_id="m", owner="a", scope="SHARED", key="k", value=1,
             allowed_agents={"b\ud800"}),
        dict(memory_id="m", owner="a", scope="PRIVATE", key="k",
             value={"nested": ["x\ud800"]}),
    ]
    for kwargs in bad_puts:
        with pytest.raises(ValueError):
            store.put(**kwargs)
    # Invalid adopt identities are missing evidence, never echoed.
    result = store.adopt(agent_id="b\ud800", key="k")
    assert result["status"] == "missing_evidence"
    assert result["receipt"]["consumer"] is None


def test_precedence_owner_private_then_shared_then_universal():
    store = MemoryAdoptionStore()
    store.put("mem-universal", owner="agent-z", scope="UNIVERSAL",
              key="k", value="universal")
    store.put("mem-shared", owner="agent-a", scope="SHARED", key="k",
              value="shared", allowed_agents={"agent-b"})
    store.put("mem-private", owner="agent-a", scope="PRIVATE", key="k",
              value="own-private")
    # Owner adopts their own private record over the SHARED grant.
    own = store.adopt(agent_id="agent-a", key="k")
    assert own["value"] == "own-private"
    assert own["receipt"]["memory_id"] == "mem-private"
    # Grantee adopts SHARED over UNIVERSAL.
    granted = store.adopt(agent_id="agent-b", key="k")
    assert granted["value"] == "shared"
    # Everyone else adopts UNIVERSAL; the private decoy never surfaces.
    other = store.adopt(agent_id="agent-c", key="k")
    assert other["value"] == "universal"
    assert "own-private" not in str(granted) + str(other)


def test_shadow_identities_are_the_same_identity():
    store = MemoryAdoptionStore()
    store.put("mem-café", owner="agent-a", scope="SHARED", key="k",
              value="teal", allowed_agents={"agent-b"})
    with pytest.raises(ValueError):  # NFD spelling is a duplicate
        store.put("mem-café", owner="agent-x", scope="PRIVATE",
                  key="k", value="hijack")
    assert store.remove(" mem-café ", owner="agent-a") is True


def test_generator_allowed_agents_and_value_isolation():
    store = MemoryAdoptionStore()
    value = {"items": ["teal"]}
    store.put("m", owner="agent-a", scope="SHARED", key="k", value=value,
              allowed_agents=(agent for agent in [" agent-b ", "agent-b"]))
    value["items"].append("mutated")
    result = store.adopt(agent_id="agent-b", key="k")
    assert result["value"] == {"items": ["teal"]}
    result["value"]["items"].append("mutated-again")
    assert store.adopt(agent_id="agent-b", key="k")["value"] == \
        {"items": ["teal"]}


def test_hostile_and_credential_inputs_refused_without_echo():
    class HostileStr(str):
        def strip(self, *args):  # pragma: no cover - must never run
            raise RuntimeError("caller-secret-text")

    store = MemoryAdoptionStore()
    with pytest.raises(ValueError) as caught:
        store.put(HostileStr("m"), owner="a", scope="PRIVATE", key="k",
                  value=1)
    assert "caller-secret-text" not in str(caught.value)
    with pytest.raises(ValueError):
        store.put("m", owner="a", scope="PRIVATE", key="k",
                  value=float("nan"))
    with pytest.raises(ValueError):
        store.put("m", owner="a", scope="PRIVATE", key="k", value=object())
    secret = "sk-" + "a" * 24
    with pytest.raises(ValueError) as caught:
        store.put(secret, owner="a", scope="PRIVATE", key="k", value=1)
    assert secret not in str(caught.value)
    # Benign token-boundary identities still work.
    store.put("secretary-1", owner="tokenizer-1", scope="PRIVATE",
              key="token-1", value="ok")
    assert store.adopt(agent_id="tokenizer-1", key="token-1")["value"] == "ok"


def test_infinite_duplicate_allowed_agents_generator_terminates():
    store = MemoryAdoptionStore()
    pulls = [0]

    def duplicates():
        while True:
            pulls[0] += 1
            yield "agent-b"

    try:
        store.put("m1", owner="agent-a", scope="SHARED", key="k",
                  value="teal", allowed_agents=duplicates())
        raise AssertionError("infinite duplicates must be refused")
    except ValueError:
        pass
    assert pulls[0] <= 256 * 16 + 1
    assert store.adopt(agent_id="agent-b", key="k")["status"] == "missing_evidence"


def test_allowed_agents_base_exception_propagates_store_unchanged():
    store = MemoryAdoptionStore()
    store.put("m0", owner="agent-a", scope="PRIVATE", key="k0", value="teal")

    def exploding():
        yield "agent-b"
        raise KeyboardInterrupt

    try:
        store.put("m1", owner="agent-a", scope="SHARED", key="k",
                  value="teal", allowed_agents=exploding())
        raise AssertionError("KeyboardInterrupt must propagate")
    except KeyboardInterrupt:
        pass
    assert store.adopt(agent_id="agent-b", key="k")["status"] == "missing_evidence"
    assert store.adopt(agent_id="agent-a", key="k0")["status"] == "adopted"


def test_encoded_credential_assignments_refused_benign_ok():
    store = MemoryAdoptionStore()
    for bad in ("s.e.c.r.e.t=abc12345", "%73ecret=abc12345",
                "%2573ecret=abc12345", "s_e_c_r_e_t: abc12345"):
        try:
            store.put("m-bad", owner="agent-a", scope="PRIVATE",
                      key="k", value=bad)
            raise AssertionError(f"encoded credential accepted: {bad!r}")
        except ValueError as exc:
            assert "abc12345" not in str(exc)
        try:
            store.put(bad, owner="agent-a", scope="PRIVATE",
                      key="k", value="teal")
            raise AssertionError(f"encoded credential id accepted: {bad!r}")
        except ValueError:
            pass
    store.put("secretary-1", owner="tokenizer-1", scope="SHARED",
              key="k", value="teal", allowed_agents={"token-1"})
    assert store.adopt(agent_id="token-1", key="k")["status"] == "adopted"
