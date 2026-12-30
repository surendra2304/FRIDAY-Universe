"""UTP-200: stored evidence attributed to declared producer."""

import math
from collections.abc import Mapping

from intelx.agents.evidence_producer import attribute_batch, attribute_evidence

PERMITTED = {"producer-a": {"writer-1", "writer-2"},
             "producer-b": {"writer-3"}}
SECRET = "payload-must-never-appear"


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
    out = attribute_evidence(
        {"evidence_id": "bad\ud800", "producer": "p", "writer": "w"},
        {"p": ["w"]})
    assert out["status"] == "unknown"
    assert out["reason"] == "invalid_evidence_id"
    assert out["evidence_id"] is None


def test_m16_unhashable_permitted_writers_typed():
    out = attribute_evidence(
        {"evidence_id": "e", "producer": "p", "event_writer": "w"},
        {"p": [["w"]]})
    assert out["verified"] is False
    assert out["reason"] == "invalid_permitted_writers"


def test_m16_real_whitespace_and_padded_duplicate_permitted():
    # Replaces the former vacuous test_m16_real: padded producer/writer
    # strip-match, and padded duplicate permitted entries collapse
    # instead of false-invalidating the attribution.
    out = attribute_evidence(
        {"evidence_id": " ev-9 ", "declared_producer": " producer-a ",
         "event_writer": " writer-1 "},
        {"producer-a": ["writer-1", " writer-1 ", "writer-1"]})
    assert out["verified"] is True
    assert out["evidence_id"] == "ev-9"
    assert out["producer"] == "producer-a"
    assert out["event_writer"] == "writer-1"


def test_surrogate_producer_and_writer_never_verify_or_echo():
    bad = "bad\ud800name"
    out = attribute_evidence(_record(declared_producer=bad),
                             {bad: ["writer-1"]})
    assert out["verified"] is False
    assert out["reason"] == "invalid_declared_producer"
    assert bad not in repr(out)
    out = attribute_evidence(_record(event_writer=bad),
                             {"producer-a": [bad]})
    assert out["verified"] is False
    assert out["reason"] == "invalid_event_writer"
    assert bad not in repr(out)
    out = attribute_evidence(_record(), {"producer-a": [bad]})
    assert out["verified"] is False
    assert out["reason"] == "invalid_permitted_writers"
    assert bad not in repr(out)


def test_unbounded_and_untyped_evidence_ids_invalid():
    for bad_id in (math.nan, ("ev", 1), b"ev-1", 10**400, "x" * 1_000_000,
                   1.5, True, ["ev-1"]):
        out = attribute_evidence(_record(evidence_id=bad_id), PERMITTED)
        assert out["verified"] is False, bad_id
        assert out["reason"] == "invalid_evidence_id", bad_id
        assert out["evidence_id"] is None
    # Bounded integer IDs still verify.
    out = attribute_evidence(_record(evidence_id=42), PERMITTED)
    assert out["verified"] is True and out["evidence_id"] == 42


class _HostileMapping(Mapping):
    def __getitem__(self, key):
        raise RuntimeError("hostile getitem secret-text")

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0


def test_hostile_mapping_returns_typed_unknown():
    out = attribute_evidence(_HostileMapping(), PERMITTED)
    assert out["verified"] is False and out["reason"] == "invalid_record"
    assert "secret-text" not in repr(out)
    out = attribute_evidence(_record(), _HostileMapping())
    assert out["verified"] is False
    assert out["reason"] == "invalid_permitted_writers"
    out = attribute_evidence(
        _record(declarations=[_HostileMapping()]), PERMITTED)
    assert out["verified"] is False
    assert out["reason"] == "invalid_declarations"
    results = attribute_batch([_HostileMapping(), _record()], PERMITTED)
    assert results[0]["verified"] is False
    assert results[0]["reason"] == "invalid_record"
    assert results[1]["verified"] is True


def test_dict_permitted_writers_not_accepted_by_keys():
    out = attribute_evidence(_record(), {"producer-a": {"writer-1": True}})
    assert out["verified"] is False
    assert out["reason"] == "invalid_permitted_writers"


class _HostileStr(str):
    def strip(self, *args):
        raise RuntimeError("hostile strip secret-text")


def test_hostile_str_subclass_never_raises_or_echoes():
    bad = _HostileStr("producer-a")
    out = attribute_evidence(_record(declared_producer=bad), PERMITTED)
    assert out["verified"] is False
    assert out["reason"] == "invalid_declared_producer"
    out = attribute_evidence(_record(evidence_id=_HostileStr("ev-1")),
                             PERMITTED)
    assert out["verified"] is False
    assert out["reason"] == "invalid_evidence_id"
    assert "secret-text" not in repr(out)


def test_secret_shaped_producer_never_echoed():
    bad = "sk-" + "A" * 24
    out = attribute_evidence(_record(declared_producer=bad), {bad: ["w"]})
    assert out["verified"] is False
    assert bad not in repr(out)


def test_hostile_batch_iterable_typed():
    def gen():
        yield _record()
        raise RuntimeError("hostile generator secret-text")

    results = attribute_batch(gen(), PERMITTED)
    assert results == [{"evidence_id": None, "producer": "unknown",
                        "status": "unknown", "verified": False,
                        "reason": "invalid_records",
                        "payload_included": False}]


def test_m16_credential_separator_variants_never_verify_or_echo():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "api+key=x", "bearer.x", "github-pat-x", "xoxb_x", "eyJabc.def", "s\u043a_live_x", "\u0301\u0302"):
        result = attribute_evidence({"evidence_id": "ev1", "producer": bad, "event_writer": bad}, {bad: [bad]})
        assert result["verified"] is False, bad
        assert bad not in _json.dumps(result), bad


def test_muse3_residual_secret_variants_and_benign():
    import json as _json
    for bad in ("secret-1","token-1","auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","s\u0435cret-1","\uff53ecret-1"):
        for rec in (_record(declared_producer=bad),_record(event_writer=bad),_record(evidence_id=bad)):
            out=attribute_evidence(rec,{bad:[bad],"producer-a":["writer-1",bad]})
            assert out["verified"] is False,bad
            assert bad not in _json.dumps(out),bad
    for good in ("task-1","risk-1","secretary-1","monkey-1","keyboard-1","author-1"):
        out=attribute_evidence({"evidence_id":good,"producer":good,"event_writer":good},{good:[good]})
        assert out["verified"] is True,good

def test_batch_keyboardinterrupt_typed_and_shadow_and_int_str_conflict():
    def gen():
        yield _record()
        raise KeyboardInterrupt("caller-text")
    out=attribute_batch(gen(),PERMITTED)
    assert out[0]["reason"]=="invalid_records" and "caller-text" not in repr(out)
    # shadow producer/writer identity
    out=attribute_evidence({"evidence_id":"A_B","producer":"Producer_A","event_writer":"Writer.1"},{"producer-a":["writer-1"]})
    assert out["verified"] is True and out["producer"]=="producer-a" and out["evidence_id"]=="a-b"
    rows=[_record(evidence_id=1),_record(evidence_id="1",declared_producer="producer-b",event_writer="writer-3")]
    results=attribute_batch(rows,PERMITTED)
    assert all(r["verified"] is False for r in results)
    assert all(r["reason"]=="conflicting_declared_producer" for r in results)


def test_m16_plural_credential_producer_refused():
    for bad in ("secrets", "tokens"):
        r = attribute_evidence(_record(declared_producer=bad), {bad: {"writer-1"}})
        assert r["verified"] is False, bad
        assert bad not in repr(r)
