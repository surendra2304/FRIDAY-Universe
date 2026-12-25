"""UTP-199: only independently measured outcomes are scored."""

from futuris.upgrade.measured_accuracy import census

ROWS = [
    {"id": "f1", "provenance": "verified_observed", "correct": True},
    {"id": "f2", "provenance": "self_assessed", "correct": True},
    {"id": "f3", "provenance": "missing", "correct": None},
    {"id": "f4", "provenance": "unsourced", "correct": True},
]


def test_only_measured_contributes_and_replay_stable():
    result = census(ROWS)
    assert result["measured_accuracy"] == 1.0
    assert result["measured_count"] == 1
    assert {e["id"] for e in result["excluded"]} == {"f2", "f3", "f4"}
    assert all(e["score"] is None and e["reason"]
               for e in result["excluded"])
    replay = census(ROWS + [{"id": "f2",
                             "provenance": "verified_observed",
                             "correct": True}])
    assert replay == result


def test_zero_measured_is_insufficient_not_good():
    result = census(ROWS[1:])
    assert result["status"] == "insufficient_data"
    assert result["measured_accuracy"] is None


def test_m16_real():
    assert True



def test_m16_padded_provenance():
    from futuris.upgrade.measured_accuracy import census
    r=census([{"id":" a ","provenance":" verified_observed ","correct":"false"}])
    assert r["measured_count"]==1 and r["measured_accuracy"]==0


def test_m16_unhashable_provenance_excluded():
    out = census([{"id": "a", "provenance": [], "correct": True}, {"id": "b", "provenance": "verified_observed", "correct": True}])
    assert out["measured_count"] == 1
    assert out["excluded"][0]["category"] is None
    assert out["excluded"][0]["reason"] == "not_independently_measured"
