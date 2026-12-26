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


def test_m16_nan_and_surrogate_rejected():
    r = attribute_evidence({"evidence_id": float("nan"), "declared_producer": "p", "event_writer": "w"}, {"p": ["w"]})
    assert r["verified"] is False
    r = attribute_evidence({"evidence_id": "e1", "declared_producer": "\ud800", "event_writer": "w"}, {"p": ["w"]})
    assert r["verified"] is False


def test_m16_bare_string_declarations_rejected():
    r = attribute_evidence({"evidence_id": "e1", "declarations": "p", "event_writer": "w"}, {"p": ["w"]})
    assert r["verified"] is False


def test_m16_exact_dict_record_required():
    class Hostile(dict):
        pass
    r = attribute_evidence(Hostile(evidence_id="e1", declared_producer="p", event_writer="w"), {"p": ["w"]})
    assert r["verified"] is False


def test_m16_exact_str_producer_required():
    class Hostile(str):
        pass
    r = attribute_evidence({"evidence_id": "e1", "declared_producer": Hostile("p"), "event_writer": "w"}, {"p": ["w"]})
    assert r["verified"] is False


def test_m16_batch_bare_string_rejected():
    results = attribute_batch("p", {"p": ["w"]})
    assert results[0]["verified"] is False


def test_m16_huge_int_id_rejected():
    r = attribute_evidence({"evidence_id": 10**400, "declared_producer": "p", "event_writer": "w"}, {"p": ["w"]})
    assert r["verified"] is False


def test_m16_padded_evidence_id_unknown():
    from intelx.agents.evidence_producer import attribute_evidence

    out = attribute_evidence({"evidence_id": " ev-1 ", "producer": "p1", "event_writer": "w1"}, {"p1": ["w1"]})
    assert out["verified"] is False
    assert out["status"] == "unknown"


def test_m16_padded_producer_unknown():
    from intelx.agents.evidence_producer import attribute_evidence

    out = attribute_evidence({"evidence_id": "ev-1", "producer": " p1 ", "event_writer": "w1"}, {"p1": ["w1"]})
    assert out["verified"] is False
    assert out["status"] == "unknown"


def test_m16_padded_writer_unknown():
    from intelx.agents.evidence_producer import attribute_evidence

    out = attribute_evidence({"evidence_id": "ev-1", "producer": "p1", "event_writer": " w1 "}, {"p1": ["w1"]})
    assert out["verified"] is False
    assert out["status"] == "unknown"


def test_m16_padded_permitted_writer_unknown():
    from intelx.agents.evidence_producer import attribute_evidence

    out = attribute_evidence({"evidence_id": "ev-1", "producer": "p1", "event_writer": "w1"}, {"p1": [" w1 "]})
    assert out["verified"] is False
    assert out["status"] == "unknown"


def test_m16_non_ascii_writer_unknown():
    from intelx.agents.evidence_producer import attribute_evidence

    out = attribute_evidence({"evidence_id": "ev-1", "producer": "p1", "event_writer": "w1é"}, {"p1": ["w1é"]})
    assert out["verified"] is False
    assert out["status"] == "unknown"


def test_m16_credential_identities_never_verified():
    import json as _json
    for bad in ("sk.live_abc123", "ghp.abc123", "xoxb_abc123", "eyJabc.def.ghi", "\u0301\u0302"):
        result = attribute_evidence({"evidence_id": "e1", "producer": bad, "event_writer": "writer-a"}, {bad: ["writer-a"]})
        assert result["verified"] is False, bad
        assert bad not in _json.dumps(result), bad
