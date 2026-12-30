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
