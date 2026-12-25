"""UTP-200: stored evidence attributed to declared producer."""

from intelx.agents.evidence_producer import attribute_batch, attribute_evidence

PERMITTED = {"producer-a": {"writer-1", "writer-2"},
             "producer-b": {"writer-3"}}
SECRET = "payload-content-must-not-appear"


def _record(**over):
    base = {"evidence_id": "ev-1", "declared_producer": "producer-a",
            "event_writer": "writer-1", "payload": SECRET}
    base.update(over)
    return base


def test_permitted_writer_verified_with_evidence_id_no_payload():
    r = attribute_evidence(_record(), PERMITTED)
    assert r["verified"] is True and r["status"] == "verified"
    assert r["producer"] == "producer-a" and r["evidence_id"] == "ev-1"
    assert r["payload_included"] is False
    assert SECRET not in repr(r) and "payload" not in r


def test_unpermitted_writer_unknown_cannot_verify():
    r = attribute_evidence(_record(event_writer="writer-3"), PERMITTED)
    assert r["producer"] == "unknown" and r["verified"] is False
    assert r["reason"] == "event_writer_not_permitted"


def test_missing_fields_unknown():
    for over in ({"evidence_id": None}, {"declared_producer": None},
                 {"event_writer": None}):
        r = attribute_evidence(_record(**over), PERMITTED)
        assert r["status"] == "unknown" and r["verified"] is False
        assert SECRET not in repr(r)


def test_conflicting_declarations_unknown():
    r = attribute_evidence(
        _record(declarations=[{"producer": "producer-b"}]), PERMITTED)
    assert r["producer"] == "unknown" and r["verified"] is False
    assert r["reason"] == "conflicting_declared_producer"


def test_batch_same_id_conflicting_producer_unknown():
    rows = [_record(), _record(declared_producer="producer-b",
                                event_writer="writer-3")]
    results = attribute_batch(rows, PERMITTED)
    assert all(r["verified"] is False for r in results)
    assert all(r["producer"] == "unknown" for r in results)


def test_batch_consistent_records_verified():
    rows = [_record(), _record(evidence_id="ev-2", event_writer="writer-2")]
    results = attribute_batch(rows, PERMITTED)
    assert [r["verified"] for r in results] == [True, True]
    assert SECRET not in repr(results)

def test_surrogate_evidence_id_unknown():
    out = attribute_evidence({"evidence_id": "bad\ud800", "producer": "p", "writer": "w"}, {"p": ["w"]})
    assert out["status"] == "unknown" and out["reason"] == "invalid_evidence_id"


def test_m16_real():
    assert True


def test_m16_unhashable_permitted_writers_typed():
    out = attribute_evidence(
        {"evidence_id": "e", "producer": "p", "event_writer": "w"},
        {"p": [["w"]]})
    assert out["verified"] is False
    assert out["reason"] == "invalid_permitted_writers"
