"""UTP-127: delete only the selected synthetic memory and its owned
descendants.

Pass: no selected content or orphan descendant remains. Other context
is unchanged, repeat is idempotent and evidence identifies scope.
This does not validate any real data deletion.
"""

import copy

from core.memory.synthetic_delete import SyntheticMemoryStore, delete_selected_synthetic


def _store():
    return SyntheticMemoryStore(
        {
            "parent": {"content": "parent context", "synthetic": True},
            "selected": {
                "content": "selected secret synthetic content",
                "parent_id": "parent",
                "synthetic": True,
            },
            "child": {
                "content": "child content",
                "parent_id": "selected",
                "synthetic": True,
            },
            "grandchild": {
                "content": "grandchild content",
                "parent_id": "child",
                "synthetic": True,
            },
            "sibling": {
                "content": "sibling context",
                "parent_id": "parent",
                "synthetic": True,
            },
            "unrelated": {"content": "unrelated context", "synthetic": True},
            "referencer": {
                "content": "mentions selected",
                "references": ["selected"],
                "synthetic": True,
            },
        }
    )


def test_delete_selected_and_owned_descendants_only():
    store = _store()
    before = store.snapshot()
    evidence = store.delete_selected("selected")

    assert evidence.deleted_ids == ("child", "grandchild", "selected")
    assert evidence.descendant_ids == ("child", "grandchild")
    assert evidence.scope == "synthetic-only"
    assert evidence.real_data_deletion_validated is False
    assert evidence.refused is False

    # No selected content or orphan descendant remains.
    assert store.ids() == ["parent", "referencer", "sibling", "unrelated"]
    remaining_contents = [r["content"] for r in store.snapshot().values()]
    assert "selected secret synthetic content" not in remaining_contents
    assert "child content" not in remaining_contents
    assert "grandchild content" not in remaining_contents
    for record in store.snapshot().values():
        assert record.get("parent_id") not in {"selected", "child", "grandchild"}

    # Other context is unchanged, byte-for-byte.
    for record_id in ("parent", "sibling", "unrelated", "referencer"):
        assert store.get(record_id) == before[record_id]


def test_repeat_delete_is_idempotent_and_evidence_identifies_scope():
    store = _store()
    first = store.delete_selected("selected")
    after_first = store.snapshot()
    second = store.delete_selected("selected")

    assert second.deleted_ids == ()
    assert second.already_absent is True
    assert second.selected_id == first.selected_id == "selected"
    assert second.scope == "synthetic-only"
    assert second.real_data_deletion_validated is False
    assert store.snapshot() == after_first
    assert second.as_dict()["selected_id"] == "selected"


def test_non_synthetic_selected_is_refused_and_nothing_deleted():
    store = _store()
    store.put("real", {"content": "real record", "synthetic": False})
    before = copy.deepcopy(store.snapshot())
    evidence = store.delete_selected("real")
    assert evidence.refused is True
    assert evidence.deleted_ids == ()
    assert "not marked synthetic" in evidence.refusal_reason
    assert store.snapshot() == before


def test_non_synthetic_descendant_blocks_delete_without_orphaning():
    store = _store()
    store.put(
        "real-child",
        {"content": "real child", "parent_id": "selected", "synthetic": False},
    )
    before = copy.deepcopy(store.snapshot())
    evidence = store.delete_selected("selected")
    assert evidence.refused is True
    assert evidence.deleted_ids == ()
    assert "real-child" in evidence.refusal_reason
    assert store.snapshot() == before


def test_absent_selected_is_idempotent_no_op():
    store = _store()
    before = store.snapshot()
    evidence = store.delete_selected("never-existed")
    assert evidence.already_absent is True
    assert evidence.deleted_ids == ()
    assert store.snapshot() == before


def test_padded_parent_deleted():
    store = {"sel": {"synthetic": True}, "child": {"synthetic": True, "parent_id": " sel "}}
    out = delete_selected_synthetic(store, "sel")
    assert out.deleted_ids == ("child", "sel")


def test_m16_malformed_store_and_canonical_get():
    import pytest
    assert delete_selected_synthetic("x", "a").refused is True
    with pytest.raises(ValueError):
        SyntheticMemoryStore({"a": "x"})
    store = SyntheticMemoryStore({" a ": {"synthetic": True}})
    assert store.get(" a ") is not None
