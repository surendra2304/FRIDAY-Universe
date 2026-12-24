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
