"""UTP-195: provenance and derived-chain revocation."""

import pytest

from memora.provenance_revocation import ProvenanceStore


def _grant(source, scope, nonce):
    return f"grant://{source}/{scope}/{nonce}"


def _store():
    store = ProvenanceStore()
    store.add_root("parent", title="Lesson", version=1, scope="scope-a")
    store.derive("child", title="Lesson", version=2, scope="scope-b",
                 source_id="parent", source_version=1,
                 grant_id=_grant("parent", "scope-b", "grant-1"))
    store.derive("grandchild", title="Lesson", version=3, scope="scope-c",
                 source_id="child", source_version=2,
                 grant_id=_grant("child", "scope-c", "grant-2"))
    store.add_root("unrelated", title="Lesson", version=1, scope="scope-b")
    return store


def test_provenance_scope_and_revocation():
    store = _store()
    child = store.retrieve("child", reader_scope="scope-b")
    assert child["source_id"] == "parent"
    assert child["source_version"] == 1
    assert store.retrieve("child", reader_scope="scope-a") is None
    with pytest.raises(ValueError):
        store.derive("orphan", title="X", version=1, scope="scope-a",
                     source_id="missing", source_version=1,
                     grant_id=_grant("missing", "scope-a", "g"))
    entry = store.revoke_branch("parent")
    assert entry["affected_ids"] == ["child", "grandchild"]
    assert store.retrieve("child", reader_scope="scope-b") is None
    assert store.retrieve("grandchild", reader_scope="scope-c") is None
    assert store.retrieve("unrelated", reader_scope="scope-b") is not None
    assert store.audit[-1]["affected_ids"] == ["child", "grandchild"]


def test_revoked_id_cannot_be_resurrected_or_overwritten():
    store = ProvenanceStore()
    store.add_root("root", title="T", version=1, scope="s")
    store.derive("child", title="C", version=1, scope="s",
                 source_id="root", source_version=1,
                 grant_id=_grant("root", "s", "g"))
    store.revoke_branch("root")
    with pytest.raises(ValueError):
        store.add_root("child", title="C2", version=2, scope="s")
    with pytest.raises(ValueError):
        store.add_root("root", title="T2", version=2, scope="s")
    assert store.retrieve("child", reader_scope="s") is None


def test_audit_not_externally_mutable():
    store = ProvenanceStore()
    store.add_root("root", title="T", version=1, scope="s")
    store.revoke_branch("root")
    store.audit.clear()
    assert len(store.audit) == 1


def test_whitespace_grant_and_fields_rejected():
    store = ProvenanceStore()
    store.add_root("root", title="T", version=1, scope="s")
    with pytest.raises(ValueError):
        store.derive("c", title="C", version=1, scope="s",
                     source_id="root", source_version=1, grant_id=" ")
    with pytest.raises(ValueError):
        store.add_root(" ", title="T", version=1, scope="s")
    with pytest.raises(ValueError):
        store.add_root("x", title=" ", version=1, scope=" ")


def test_version_exact_int_bounded():
    for bad in (True, 1.0, "1", None, float("nan"), 10 ** 400, -1, 0,
                1_000_001):
        store = ProvenanceStore()
        with pytest.raises(ValueError):
            store.add_root("r", title="T", version=bad, scope="s")
        assert store.retrieve("r", reader_scope="s") is None


def test_source_version_type_blind_match_refused():
    store = ProvenanceStore()
    store.add_root("parent", title="T", version=1, scope="scope-a")
    for bad in (True, 1.0, "1"):
        with pytest.raises(ValueError):
            store.derive("c", title="T", version=1, scope="scope-b",
                         source_id="parent", source_version=bad,
                         grant_id=_grant("parent", "scope-b", "g"))
    assert store.retrieve("c", reader_scope="scope-b") is None


def test_identity_canonicalised_and_bounded():
    store = ProvenanceStore()
    store.add_root(" parent ", title="T", version=1, scope=" scope-a ")
    assert store.retrieve("parent", reader_scope="scope-a") is not None
    with pytest.raises(ValueError):  # padded duplicate is the same record
        store.add_root("parent", title="T", version=1, scope="scope-a")
    for bad in ("bad\ud800", "x" * 129, "x" * 1_000_000, "a/b",
                "́́", "a\u200bb", "sk-" + "a" * 24, None, 123,
                ["parent"]):
        with pytest.raises(ValueError):
            store.add_root(bad, title="T", version=1, scope="s")
    store.add_root("token-1", title="T", version=1, scope="s")
    assert store.retrieve("token-1", reader_scope="s") is not None


def test_grant_bound_to_source_and_scope_single_use():
    store = ProvenanceStore()
    store.add_root("parent", title="T", version=1, scope="scope-a")
    store.add_root("other", title="T", version=1, scope="scope-a")
    with pytest.raises(ValueError):  # unbound free-form grant
        store.derive("c1", title="T", version=1, scope="scope-admin",
                     source_id="parent", source_version=1, grant_id="g")
    with pytest.raises(ValueError):  # grant for another scope: no widening
        store.derive("c1", title="T", version=1, scope="scope-admin",
                     source_id="parent", source_version=1,
                     grant_id=_grant("parent", "scope-b", "g"))
    with pytest.raises(ValueError):  # grant bound to another source
        store.derive("c1", title="T", version=1, scope="scope-b",
                     source_id="parent", source_version=1,
                     grant_id=_grant("other", "scope-b", "g"))
    store.derive("c1", title="T", version=1, scope="scope-b",
                 source_id="parent", source_version=1,
                 grant_id=_grant("parent", "scope-b", "g"))
    with pytest.raises(ValueError):  # same grant replayed
        store.derive("c2", title="T", version=1, scope="scope-b",
                     source_id="parent", source_version=1,
                     grant_id=_grant("parent", "scope-b", "g"))
    assert store.retrieve("c2", reader_scope="scope-b") is None


def test_revoke_unknown_typed_and_replay_idempotent():
    store = _store()
    before = len(store.audit)
    with pytest.raises(ValueError):
        store.revoke_branch("nope")
    with pytest.raises(ValueError):
        store.revoke_branch(["parent"])
    with pytest.raises(ValueError):
        store.revoke_branch(None)
    assert len(store.audit) == before  # no silent no-op audit entries
    entry = store.revoke_branch(" parent ")  # canonical identity
    assert entry["root_id"] == "parent"
    assert entry["affected_ids"] == ["child", "grandchild"]
    replay = store.revoke_branch("parent")
    assert replay == entry
    assert len(store.audit) == before + 1  # no duplicate audit entry


def test_retrieve_invalid_identity_returns_none():
    store = _store()
    assert store.retrieve(["parent"], reader_scope="scope-a") is None
    assert store.retrieve("parent", reader_scope=None) is None
    assert store.retrieve("bad\ud800", reader_scope="scope-a") is None


def test_hostile_subclass_refused_without_invoking():
    class Hostile(str):
        def __new__(cls):
            return super().__new__(cls, "root")

        def strip(self, *a):  # pragma: no cover - must not run
            raise RuntimeError("caller-secret-text")

    store = ProvenanceStore()
    with pytest.raises(ValueError) as exc:
        store.add_root(Hostile(), title="T", version=1, scope="s")
    assert "caller-secret-text" not in str(exc.value)
    assert store.retrieve(Hostile(), reader_scope="s") is None


def test_muse11_credential_root_refused():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        store = ProvenanceStore()
        with pytest.raises(ValueError):
            store.add_root(bad, title="T", version=1, scope="s")
