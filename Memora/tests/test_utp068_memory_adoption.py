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


def test_credential_identities_refused_without_echo():
    import pytest
    cohort = ["secret-1", "token-1", "password-1", "api-key-1", "mnemonic-1",
              "passphrase-1", "seed-1", "otp-1", "pin-1", "masterkey-1",
              "passw0rd-1", "s3cret-1", "private-key-1", "access-token-1",
              "refresh-token-1", "bearer-1", "ghp_x", "admin:hunter2",
              "https://user:pass@host/x", "caf\u00e9-secret", "s.e.c.r.e.t-1",
              "%73ecret-1"]
    for bad in cohort:
        store = MemoryAdoptionStore()
        for kwargs in ({"memory_id": bad}, {"owner": bad}, {"key": bad}):
            args = {"memory_id": "mem-1", "owner": "agent-a", "key": "fixture_colour"}
            args.update(kwargs)
            with pytest.raises(ValueError) as exc:
                store.put(args["memory_id"], owner=args["owner"], scope="SHARED",
                          key=args["key"], value="teal", allowed_agents={"agent-b"})
            assert bad not in str(exc.value)
        with pytest.raises(ValueError):
            store.put("mem-1", owner="agent-a", scope="SHARED", key="fixture_colour",
                      value="teal", allowed_agents={bad})
        result = _store().adopt(agent_id=bad, key="fixture_colour")
        assert result["status"] == "missing_evidence" and bad not in str(result)
        result = _store().adopt(agent_id="agent-b", key=bad)
        assert result["status"] == "missing_evidence" and bad not in str(result)


def test_benign_lookalikes_still_adopt():
    store = MemoryAdoptionStore()
    store.put("mem-shared", owner="author-1", scope="SHARED",
              key="secretary-notes", value="teal",
              allowed_agents={"tokenizer", "monkey", "keyboard"})
    result = store.adopt(agent_id="tokenizer", key="secretary-notes")
    assert result["status"] == "adopted" and result["value"] == "teal"


def test_credential_root_compounds_refused_without_echo():
    import pytest
    cohort = ["secretvalue", "tokenvalue", "passwordvalue", "apikeyvalue",
              "keyvalue", "authvalue", "otpcode", "pincode", "sessionid",
              "thesecret", "secretkey", "sessiontoken", "bearertoken",
              "mysecretvalue", "thesecretvalue"]
    for bad in cohort:
        store = MemoryAdoptionStore()
        with pytest.raises(ValueError) as exc:
            store.put(bad, owner="agent-a", scope="SHARED",
                      key="fixture_colour", value="teal",
                      allowed_agents={"agent-b"})
        assert bad not in str(exc.value)
        result = _store().adopt(agent_id=bad, key="fixture_colour")
        assert result["status"] == "missing_evidence" and bad not in str(result)
        result = _store().adopt(agent_id="agent-b", key=bad)
        assert result["status"] == "missing_evidence" and bad not in str(result)
