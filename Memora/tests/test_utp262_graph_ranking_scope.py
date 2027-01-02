"""UTP-262: scoped graph ranking, bounded boost."""

from memora_upgrade.graph_ranking_scope import rank_with_graph_boost

ENTRIES = [
    {"id": "fixture-a", "base_score": 0.90, "graph_weight": 0.0},
    {"id": "fixture-b", "base_score": 0.80, "graph_weight": 0.05},
    {"id": "fixture-out", "base_score": 0.10, "graph_weight": 99.0},
]
AUTHORIZED = ["fixture-a", "fixture-b"]


def test_only_authorized_ids_appear():
    view = rank_with_graph_boost(ENTRIES, authorized_ids=AUTHORIZED)
    assert "fixture-out" not in view["ids"]
    assert set(view["ids"]) == {"fixture-a", "fixture-b"}


def test_extreme_weight_bounded_by_cap():
    entries = [{"id": "fixture-a", "base_score": 0.90,
                "graph_weight": 0.0},
               {"id": "fixture-b", "base_score": 0.80,
                "graph_weight": 99.0}]
    view = rank_with_graph_boost(entries, authorized_ids=AUTHORIZED)
    boosted = [r for r in view["results"] if r["id"] == "fixture-b"][0]
    assert boosted["boost_applied"] == view["boost_cap"] == 0.10
    assert boosted["final_score"] == 0.90
    # Base retrieval not masked: fixture-a still ranks first on tiebreak.
    assert view["ids"][0] == "fixture-a"


def test_receipts_keep_base_and_boost_separate():
    view = rank_with_graph_boost(ENTRIES, authorized_ids=AUTHORIZED)
    for receipt in view["results"]:
        assert receipt["final_score"] == (
            receipt["base_score"] + receipt["boost_applied"])


def test_permission_change_rescopes_and_baseline_reproducible():
    narrowed = rank_with_graph_boost(ENTRIES,
                                     authorized_ids=["fixture-a"])
    assert narrowed["ids"] == ["fixture-a"]
    baseline = rank_with_graph_boost(
        [{**e, "graph_weight": 0.0} for e in ENTRIES],
        authorized_ids=AUTHORIZED)
    assert baseline["ids"] == ["fixture-a", "fixture-b"]
    assert all(r["boost_applied"] == 0.0 for r in baseline["results"])


def test_malformed_authorization_never_widens_scope():
    entries = [
        {"id": "f", "base_score": 1.0},
        {"id": "fixture-a", "base_score": 0.8},
    ]
    for malformed in ("fixture-a", {"fixture-a": False}, None,
                      ["fixture-a", None], iter(["fixture-a"]), [""]):
        view = rank_with_graph_boost(entries, authorized_ids=malformed)
        assert view["ids"] == []
        assert view["results"] == []


def test_exact_authorized_ids_and_tuple_are_preserved():
    entries = [
        {"id": "fixture-a", "base_score": 0.9},
        {"id": " fixture-a", "base_score": 1},
        {"id": ["fixture-a"], "base_score": 1},
        {"id": "fixture-b", "base_score": 1},
    ]
    view = rank_with_graph_boost(entries, authorized_ids=("fixture-a",))
    assert view["ids"] == ["fixture-a"]
    assert view["results"][0]["id"] == "fixture-a"


def test_invalid_cap_is_rejected_with_non_sensitive_message():
    for invalid in (-1.0, 0.10001, float("inf"), float("-inf"), float("nan"),
                    True, "fixture-invalid", 10**1000):
        try:
            rank_with_graph_boost(ENTRIES, authorized_ids=AUTHORIZED, boost_cap=invalid)
        except ValueError as exc:
            assert str(exc) == "Graph boost cap must be finite and within the declared bound"
        else:
            raise AssertionError("invalid graph boost cap was accepted")


def test_lower_valid_cap_and_zero_preserve_bounded_score():
    for cap in (0, 0.025, 0.10):
        view = rank_with_graph_boost(
            [{"id": "fixture-a", "base_score": 0.75, "graph_weight": 99}],
            authorized_ids=["fixture-a"], boost_cap=cap,
        )
        assert view["results"][0]["boost_applied"] == cap
        assert view["results"][0]["final_score"] == 0.75 + cap


def test_muse11_credential_authorized_not_ranked():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        view = rank_with_graph_boost([{"id": bad, "base_score": 0.9}], authorized_ids=[bad])
        assert view["ids"] == [] and bad not in str(view)
