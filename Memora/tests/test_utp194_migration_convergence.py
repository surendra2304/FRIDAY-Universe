"""UTP-194: migration convergence preserves event-feed state."""

import pytest

from memora.migration_convergence import converge

EVENTS = [{"id": "evt-1", "payload": "a"}, {"id": "evt-2", "payload": "b"}]


def test_both_histories_same_head_preserved_replay_zero():
    results = []
    for history in ("legacy-a", "legacy-b"):
        snap = {"history": history, "events": [dict(e) for e in EVENTS]}
        out = converge(snap, target="local-fixture",
                       expected_target="local-fixture")
        results.append(out)
        assert out["head"] == "converged-head-v1"
        assert [e["id"] for e in out["snapshot"]["events"]] == ["evt-1", "evt-2"]
        assert all(e["lifecycle"] == "active"
                   for e in out["snapshot"]["events"])
        replay = converge(out["snapshot"], target="local-fixture",
                          expected_target="local-fixture")
        assert replay["changes"] == 0
    assert results[0]["snapshot"] == results[1]["snapshot"]


def test_mismatched_target_and_lineage_rejected():
    snap = {"history": "legacy-a", "events": []}
    with pytest.raises(ValueError):
        converge(snap, target="other", expected_target="local-fixture")
    with pytest.raises(ValueError):
        converge({"history": "unknown", "events": []},
                 target="local-fixture", expected_target="local-fixture")


def test_invalid_inputs_typed_value_error():
    snap = {"history": "legacy-a", "events": [{"id": "e1"}]}
    cases = [
        (snap, "   ", "   "),
        ("x", "t", "t"),
        ({"history": "legacy-a", "events": "abc"}, "t", "t"),
        ({"history": "legacy-a", "events": ["x"]}, "t", "t"),
        ({"history": "legacy-a",
          "events": [{"id": "e1"}, {"id": "e1"}]}, "t", "t"),
        ({"history": "legacy-a", "events": [{}]}, "t", "t"),
    ]
    for snapshot, target, expected in cases:
        try:
            converge(snapshot, target=target, expected_target=expected)
        except ValueError:
            continue
        raise AssertionError((snapshot, target))
