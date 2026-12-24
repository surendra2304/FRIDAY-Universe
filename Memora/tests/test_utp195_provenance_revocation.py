"""UTP-195: provenance and derived-chain revocation."""

import pytest

from memora.provenance_revocation import ProvenanceStore


def _store():
    store = ProvenanceStore()
    store.add_root("parent", title="Lesson", version=1, scope="scope-a")
    store.derive("child", title="Lesson", version=2, scope="scope-b",
                 source_id="parent", source_version=1, grant_id="grant-1")
    store.derive("grandchild", title="Lesson", version=3, scope="scope-c",
                 source_id="child", source_version=2, grant_id="grant-2")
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
                     source_id="missing", source_version=1, grant_id="g")
    entry = store.revoke_branch("parent")
    assert entry["affected_ids"] == ["child", "grandchild"]
    assert store.retrieve("child", reader_scope="scope-b") is None
    assert store.retrieve("grandchild", reader_scope="scope-c") is None
    assert store.retrieve("unrelated", reader_scope="scope-b") is not None
    assert store.audit[-1]["affected_ids"] == ["child", "grandchild"]


def test_revoked_id_cannot_be_resurrected_or_overwritten():
    import pytest
    store = ProvenanceStore()
    store.add_root("root", title="T", version=1, scope="s")
    store.derive("child", title="C", version=1, scope="s",
                 source_id="root", source_version=1, grant_id="g")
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
    import pytest
    store = ProvenanceStore()
    store.add_root("root", title="T", version=1, scope="s")
    with pytest.raises(ValueError):
        store.derive("c", title="C", version=1, scope="s",
                     source_id="root", source_version=1, grant_id=" ")
    with pytest.raises(ValueError):
        store.add_root(" ", title="T", version=1, scope="s")
    with pytest.raises(ValueError):
        store.add_root("x", title=" ", version=1, scope=" ")
