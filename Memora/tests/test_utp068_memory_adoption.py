"""UTP-068: authorized agent actually adopts a shared memory."""
from app.memory_adoption import MemoryAdoptionStore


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
    store.remove("mem-shared")
    gone = store.adopt(agent_id="agent-b", key="fixture_colour")
    assert gone["status"] == "missing_evidence" and gone["value"] is None


def test_bare_string_allowed_agents_rejected():
    import pytest
    store = MemoryAdoptionStore()
    with pytest.raises(ValueError):
        store.put("m", owner="o", scope="SHARED", key="k", value=1, allowed_agents="agent-b")


def test_m16_unauthorized_never_adopts():
    store = _store()
    result = store.adopt(agent_id="agent-c", key="fixture_colour")
    assert result["status"] == "missing_evidence"
    assert result["value"] is None
