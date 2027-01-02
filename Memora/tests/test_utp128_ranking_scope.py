"""UTP-128: scope-filtered ranking, hidden never included."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from memora_upgrade.ranking_scope import rank_scoped

RECORDS = [
    {"id": "a", "scope": "team", "relevance": 0.5},
    {"id": "b", "scope": "team", "relevance": 0.9},
    {"id": "hidden", "scope": "team", "relevance": 1.0, "hidden": True},
    {"id": "other", "scope": "private", "relevance": 0.99},
]


def test_hidden_and_out_of_scope_never_included():
    result = rank_scoped(RECORDS, allowed_scope="team")
    ids = [r["id"] for r in result["ordering"]]
    assert ids == ["b", "a"]
    assert "hidden" not in ids and "other" not in ids
    assert result["considered"] == 2 and result["excluded"] == 2


def test_ordering_records_config_and_provenance():
    result = rank_scoped(RECORDS, allowed_scope="team",
                         config={"signal": "relevance", "order": "desc",
                                 "k": 2})
    assert result["config"] == {"signal": "relevance", "order": "desc",
                                "k": 2}
    assert result["provenance"] == "scope_filtered_before_ranking"
    assert result["scope"] == "team"
    assert all(r["scope"] == "team" for r in result["ordering"])


def test_empty_scope_is_empty_not_invented():
    result = rank_scoped(RECORDS, allowed_scope="nonexistent")
    assert result["ordering"] == [] and result["considered"] == 0


def test_nan_relevance_excluded():
    result = rank_scoped([{"id":"a","scope":"team","relevance":float("nan")},{"id":"b","scope":"team","relevance":0.5}], allowed_scope="team")
    assert [r["id"] for r in result["ordering"]] == ["b"]


def test_hidden_truthy_excluded():
    result = rank_scoped([{"id":"a","scope":"team","relevance":9,"hidden":"true"},{"id":"b","scope":"team","relevance":0.5}], allowed_scope="team")
    assert [r["id"] for r in result["ordering"]] == ["b"]


def test_m16_surrogate_and_oversize_id_scope_excluded():
    result = rank_scoped([
        {"id": "bad\ud800", "scope": "team", "relevance": 9},
        {"id": "x" * 1000000, "scope": "team", "relevance": 8},
        {"id": "ok", "scope": "team", "relevance": 0.5},
    ], allowed_scope="team")
    assert [r["id"] for r in result["ordering"]] == ["ok"]


def test_m16_config_extra_keys_and_huge_k_rejected():
    for config in ({"SECRETTOKEN": "x"}, {"k": 10 ** 400}):
        try:
            rank_scoped(RECORDS, allowed_scope="team", config=config)
        except ValueError:
            pass
        else:
            raise AssertionError(config)


def test_m16_padded_duplicate_both_excluded():
    result = rank_scoped([
        {"id": " a ", "scope": "team", "relevance": 9},
        {"id": "a", "scope": "team", "relevance": 8},
        {"id": "b", "scope": "team", "relevance": 0.5},
    ], allowed_scope="team")
    assert [r["id"] for r in result["ordering"]] == ["b"]


def test_m16_hidden_string_and_missing_relevance_excluded():
    result = rank_scoped([
        {"id": "a", "scope": "team", "relevance": 9, "hidden": "false"},
        {"id": "b", "scope": "team"},
        {"id": "c", "scope": "team", "relevance": 0.5},
    ], allowed_scope="team")
    assert [r["id"] for r in result["ordering"]] == ["c"]


def test_m16_hostile_record_typed_excluded_no_secret():
    from collections.abc import Mapping as _Mapping
    class Hostile(_Mapping):
        def __getitem__(self, key):
            raise RuntimeError("SECRET-VALUE")
        def __iter__(self):
            raise RuntimeError("SECRET-VALUE")
        def __len__(self):
            return 1
    result = rank_scoped([Hostile(),
                          {"id": "c", "scope": "team", "relevance": 0.5}],
                         allowed_scope="team")
    assert [r["id"] for r in result["ordering"]] == ["c"]
    assert "SECRET" not in str(result)


def test_m16_exact_relevance():
    class HostileFloat(float):
        def __float__(self):
            raise RuntimeError("caller text")

    records = [{"id": "x", "scope": "team", "relevance": HostileFloat(1.0)}]
    result = rank_scoped(records, allowed_scope="team")
    assert result["considered"] == 0


def test_m16_credential_and_combining_id_scope_never_ranked():
    bad = "sk-" + "A" * 24
    for value in [bad, "api%2Dkey%3Dvalue", "\u0301\u0302"]:
        result = rank_scoped([
            {"id": value, "scope": "team", "relevance": 9},
            {"id": "ok", "scope": "team", "relevance": 0.5},
        ], allowed_scope="team")
        assert [r["id"] for r in result["ordering"]] == ["ok"]
        assert value not in str(result)
        try:
            rank_scoped(RECORDS, allowed_scope=value)
        except ValueError:
            pass
        else:
            raise AssertionError(value)


def test_m16_out_of_scope_never_ranked():
    result = rank_scoped(RECORDS, allowed_scope="private")
    assert [r["id"] for r in result["ordering"]] == ["other"]
