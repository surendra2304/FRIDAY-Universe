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


def test_padded_parent_refused_never_canonicalized():
    store = {"sel": {"synthetic": True}, "child": {"synthetic": True, "parent_id": " sel "}}
    before = copy.deepcopy(store)
    out = delete_selected_synthetic(store, "sel")
    assert out.refused is True
    assert out.deleted_ids == ()
    assert store == before


def test_m16_malformed_store_and_canonical_get():
    import pytest
    assert delete_selected_synthetic("x", "a").refused is True
    with pytest.raises(ValueError):
        SyntheticMemoryStore({"a": "x"})
    # Padded keys are refused, never renamed; padded lookup misses.
    with pytest.raises(ValueError):
        SyntheticMemoryStore({" a ": {"synthetic": True}})
    store = SyntheticMemoryStore({"a": {"synthetic": True}})
    assert store.get(" a ") is None
    assert store.get("a") is not None


def test_m16_padded_collision_refused_nothing_renamed_or_orphaned():
    store = {"sel": {"synthetic": True},
             " child ": {"synthetic": True, "parent_id": "sel"},
             "child": {"synthetic": True, "parent_id": "other"}}
    before = copy.deepcopy(store)
    out = delete_selected_synthetic(store, "sel")
    assert out.refused is True
    assert out.deleted_ids == ()
    assert store == before


def test_m16_constructor_collision_raises_not_overwrite():
    try:
        SyntheticMemoryStore({" a ": {"synthetic": True, "content": "padded"},
                              "a": {"synthetic": True, "content": "real"}})
    except ValueError:
        pass
    else:
        raise AssertionError("collision accepted")


def test_m16_malformed_descendant_refused_not_orphaned():
    store = {"sel": {"synthetic": True}, "child": "malformed"}
    before = copy.deepcopy(store)
    out = delete_selected_synthetic(store, "sel")
    assert out.refused is True and store == before


def test_m16_absent_path_does_not_rename_padded_keys():
    store = {" padded ": {"synthetic": True}}
    out = delete_selected_synthetic(store, "absent")
    assert out.refused is True
    assert list(store) == [" padded "]


def test_m16_surrogate_oversize_and_hostile_refused_no_echo():
    for bad in ("bad\ud800", "x" * 1000000):
        store = {"sel": {"synthetic": True}, bad: {"synthetic": True}}
        out = delete_selected_synthetic(store, "sel")
        assert out.refused is True
        assert bad not in str(out.as_dict())
    from collections.abc import Mapping as _Mapping
    class Hostile(_Mapping):
        def __getitem__(self, key):
            raise RuntimeError("SECRET-VALUE")
        def __iter__(self):
            raise RuntimeError("SECRET-VALUE")
        def __len__(self):
            return 1
    store = {"sel": {"synthetic": True}, "child": Hostile()}
    out = delete_selected_synthetic(store, "sel")
    assert out.refused is True
    assert "SECRET" not in str(out.as_dict())


def test_hostile_str_subclass_identity_never_raises_or_echoes():
    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("SECRET-VALUE")

    store = {"sel": {"synthetic": True}}
    for bad in (HostileStr("sel"), " sel ", "sk-SECRETVALUE", "bad\ud800"):
        try:
            delete_selected_synthetic(store, bad)
        except ValueError as exc:
            assert "SECRET" not in str(exc)
        else:
            raise AssertionError("hostile/padded selected accepted")
    assert store == {"sel": {"synthetic": True}}
    # Hostile parent_id / key refuse the whole delete untouched.
    for bad_store in (
        {"sel": {"synthetic": True},
         "child": {"synthetic": True, "parent_id": HostileStr("sel")}},
        {"sel": {"synthetic": True}, HostileStr("child"): {"synthetic": True}},
    ):
        out = delete_selected_synthetic(bad_store, "sel")
        assert out.refused is True and out.deleted_ids == ()
        assert "SECRET" not in str(out.as_dict())
        assert "sel" in bad_store


def test_hostile_store_subclass_refused_no_partial_delete():
    class HostileStore(dict):
        def get(self, key, default=None):
            raise RuntimeError("SECRET-VALUE")

        def __delitem__(self, key):
            raise RuntimeError("SECRET-VALUE")

    store = HostileStore(
        {"sel": {"synthetic": True},
         "child": {"synthetic": True, "parent_id": "sel"}}
    )
    out = delete_selected_synthetic(store, "sel")
    assert out.refused is True and out.deleted_ids == ()
    assert "SECRET" not in str(out.as_dict())
    assert set(store) == {"sel", "child"}


def test_undeepcopyable_record_typed_error_store_untouched():
    class Undeepcopyable:
        def __deepcopy__(self, memo):
            raise RuntimeError("SECRET-VALUE")

    import pytest
    with pytest.raises(ValueError) as excinfo:
        SyntheticMemoryStore(
            {"a": {"synthetic": True, "content": Undeepcopyable()}}
        )
    assert "SECRET" not in str(excinfo.value)
    store = _store()
    before = store.snapshot()
    with pytest.raises(ValueError):
        store.put("selected", {"synthetic": True,
                               "content": Undeepcopyable()})
    assert store.snapshot() == before


def test_store_is_bounded():
    import pytest
    from core.memory.synthetic_delete import MAX_RECORDS

    oversized = {
        f"r{i}": {"synthetic": True} for i in range(MAX_RECORDS + 1)
    }
    with pytest.raises(ValueError):
        SyntheticMemoryStore(oversized)
    out = delete_selected_synthetic(dict(oversized), "r0")
    assert out.refused is True and out.deleted_ids == ()
    store = SyntheticMemoryStore(
        {f"r{i}": {"synthetic": True} for i in range(MAX_RECORDS)}
    )
    with pytest.raises(ValueError):
        store.put("one-more", {"synthetic": True})
    # Updating an existing record at the bound still works.
    store.put("r0", {"synthetic": True, "content": "updated"})
    assert store.get("r0")["content"] == "updated"


def test_evidence_cannot_be_forged():
    import dataclasses

    import pytest
    from core.memory.synthetic_delete import SyntheticDeleteEvidence

    with pytest.raises(ValueError):
        SyntheticDeleteEvidence(selected_id="sel", deleted_ids=("sel",))
    store = _store()
    evidence = store.delete_selected("selected")
    with pytest.raises(ValueError):
        dataclasses.replace(evidence, deleted_ids=("parent",))
    with pytest.raises(dataclasses.FrozenInstanceError):
        evidence.deleted_ids = ("parent",)


def test_put_overwrite_never_flips_synthetic_flag():
    import pytest
    store = _store()
    before = store.snapshot()
    with pytest.raises(ValueError):
        store.put("selected", {"content": "now real", "synthetic": False})
    assert store.snapshot() == before
    store.put("real", {"content": "real", "synthetic": False})
    with pytest.raises(ValueError):
        store.put("real", {"content": "now synthetic", "synthetic": True})
    assert store.get("real") == {"content": "real", "synthetic": False}
    # Same-flag update is allowed.
    store.put("selected", {"content": "v2", "parent_id": "parent",
                           "synthetic": True})
    assert store.get("selected")["content"] == "v2"


def test_padded_put_and_constructor_parent_refused():
    import pytest
    store = _store()
    before = store.snapshot()
    with pytest.raises(ValueError):
        store.put(" padded ", {"synthetic": True})
    with pytest.raises(ValueError):
        store.put("child2", {"synthetic": True, "parent_id": " selected "})
    with pytest.raises(ValueError):
        SyntheticMemoryStore(
            {"child": {"synthetic": True, "parent_id": " sel "}}
        )
    assert store.snapshot() == before


def test_hostile_record_mapping_typed_no_echo():
    from collections.abc import Mapping as _Mapping

    class HostileRecord(_Mapping):
        def __getitem__(self, key):
            raise RuntimeError("SECRET-VALUE")

        def __iter__(self):
            raise RuntimeError("SECRET-VALUE")

        def __len__(self):
            return 1

    import pytest
    with pytest.raises(ValueError) as excinfo:
        SyntheticMemoryStore({"a": HostileRecord()})
    assert "SECRET" not in str(excinfo.value)
    store = {"sel": {"synthetic": True}, "child": HostileRecord()}
    out = delete_selected_synthetic(store, "sel")
    assert out.refused is True and "sel" in store
    assert "SECRET" not in str(out.as_dict())



def test_m16_credential_separator_variants_refused_no_echo():
    import pytest
    store = SyntheticMemoryStore(
        {"sel": {"synthetic": True, "parent_id": None}})
    for bad in ("sk_live_12345678", "s k_live_12345678",
                "sk.live.12345678", "ghp.12345678",
                "pass word=12345678", "api+key=12345678",
                "bearer.12345678", "github-pat-12345678",
                "api key:12345678", "\u0301\u0300"):
        with pytest.raises(ValueError) as excinfo:
            store.put(bad, {"synthetic": True, "parent_id": None})
        assert bad not in str(excinfo.value)
        assert store.get(bad) is None


def test_credential_variants_refused_benign_lookalikes_accepted():
    import pytest
    store = SyntheticMemoryStore({"sel": {"synthetic": True}})
    for bad in ("secret-1", "s.e.c.r.e.t-1", "s_e_c_r_e_t-1",
                "%73ecret-1", "auth-1", "key-1", "s k_live_12345678",
                "sk_live_12345678", "a" * 38, "password=12345678"):
        with pytest.raises(ValueError) as excinfo:
            store.put(bad, {"synthetic": True})
        assert bad not in str(excinfo.value)
        assert store.get(bad) is None
    for good in ("secretary-1", "tokenizer", "author-1", "sketch-1"):
        store.put(good, {"synthetic": True})
        assert store.get(good) is not None


def test_shadow_id_collision_refused():
    import pytest
    with pytest.raises(ValueError):
        SyntheticMemoryStore({"sel": {"synthetic": True},
                              "SEL": {"synthetic": True}})
    store = SyntheticMemoryStore({"sel": {"synthetic": True}})
    with pytest.raises(ValueError):
        store.put("sel.", {"synthetic": True})
    raw = {"sel": {"synthetic": True},
           "s_e_l": {"synthetic": True, "parent_id": "sel"}}
    before = copy.deepcopy(raw)
    out = delete_selected_synthetic(raw, "sel")
    assert out.refused is True and out.deleted_ids == ()
    assert raw == before


def test_shadow_parent_id_refused_not_orphaned():
    store = SyntheticMemoryStore(
        {"sel": {"synthetic": True},
         "child": {"synthetic": True, "parent_id": "SEL"}})
    before = store.snapshot()
    out = store.delete_selected("sel")
    assert out.refused is True and out.deleted_ids == ()
    assert store.snapshot() == before


def test_credential_assignment_and_long_suffix_variants_refused():
    import pytest
    store = SyntheticMemoryStore({"sel": {"synthetic": True}})
    for bad in ("secret=abc12345", "token=abc12345", "auth=abc12345",
                "credential=abc12345", "privatekey=abc12345",
                "s.e.c.r.e.t=abc12345", "%73ecret=abc12345",
                "%2573ecret=abc12345", "secret12345", "secret-abc",
                "auth-abc", "credential-abc", "secrets-1", "token-1",
                "password-1", "api-key-1", "mnemonic-1", "pin-1",
                "seed-1", "seeds-1", "otp-1", "passphrase-1",
                "passcode-1", "seedphrase-1", "recoveryphrase-1",
                "masterkey-1", "encryptionkey-1", "sshkey-1",
                "sessionkey-1", "appsecret-1", "sharedsecret-1",
                "credentialx-1", "tokenvalue-1", "seedx-1",
                "passphrasex-1", "passcodex-1", "mysecret-1",
                "mytoken-1", "masterkey=abc12345"):
        with pytest.raises(ValueError) as excinfo:
            store.put(bad, {"synthetic": True})
        assert bad not in str(excinfo.value)
        assert "abc12345" not in str(excinfo.value)
        assert store.get(bad) is None
    for good in ("secretary-1", "tokenizer"):
        store.put(good, {"synthetic": True})
        assert store.get(good) is not None


def test_m16_shaped_prefix_id_refused():
    for bad in ("akia123", "aiza123", "sk-ab1", "xoxb.123"):
        try:
            store = SyntheticMemoryStore({bad: {"content": "x", "synthetic": True}})
        except ValueError as exc:
            assert bad not in str(exc)
            continue
        evidence = store.delete_selected(bad)
        assert evidence.refused is True, bad
        assert bad not in str(evidence)
