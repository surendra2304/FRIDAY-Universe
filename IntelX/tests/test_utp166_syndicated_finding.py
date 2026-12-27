"""UTP-166: syndicated finding to right subscriber, provenance kept."""

import pytest

from intelx.agents.syndicated_finding import (
    SyndicatedDelivery,
    SyndicationConflictError,
)

FINDING = {"finding_id": "f1", "upstream_id": "up-1",
           "persisted_id": "db-1", "topic": "threats",
           "provenance": {"source": "wire", "url": "https://example.test/f1"}}


def make():
    return SyndicatedDelivery({"tenant-a": ["threats"],
                               "tenant-b": ["threats"],
                               "tenant-c": ["weather"]})


def test_both_copies_same_finding_distinct_traceable():
    delivery = make()
    copies = delivery.deliver(FINDING)
    assert [c["tenant"] for c in copies] == ["tenant-a", "tenant-b"]
    assert copies[0]["copy_id"] != copies[1]["copy_id"]
    for copy in copies:
        assert copy["finding_id"] == "f1"
        assert copy["upstream_id"] == "up-1"
        assert copy["persisted_id"] == "db-1"
        assert copy["provenance"] == FINDING["provenance"]
    assert delivery.copies_for("tenant-c") == []
    assert delivery.deliver(FINDING) == copies
    assert len(delivery.copies_for("tenant-a")) == 1


def test_outbox_one_ack_per_finding_other_tenant_zero():
    delivery = make()
    copies = delivery.deliver(FINDING)
    receipt = delivery.acknowledge("tenant-a", copies[0]["copy_id"])
    assert receipt["acknowledged"] is True
    assert receipt["upstream_id"] == "up-1"
    assert delivery.acknowledge("tenant-a", copies[0]["copy_id"]) == receipt
    assert len(delivery.ack_receipts("tenant-a")) == 1
    assert delivery.acknowledge("tenant-c", copies[0]["copy_id"]) is None
    assert delivery.ack_receipts("tenant-c") == []
    assert delivery.ack_receipts("tenant-b") == []


def test_copy_id_separator_collision_no_cross_tenant_leak():
    delivery = SyndicatedDelivery({"a": ["x"], "a:b": ["x"]})
    base = {**FINDING, "topic": "x"}
    delivery.deliver({**base, "finding_id": "c"})
    out = delivery.deliver({**base, "finding_id": "b:c"})
    assert [(c["tenant"], c["finding_id"]) for c in out] == [
        ("a", "b:c"), ("a:b", "b:c")]
    assert out[0]["copy_id"] != out[1]["copy_id"]
    assert [c["finding_id"] for c in delivery.copies_for("a")] == ["b:c", "c"]


def test_redelivery_changed_provenance_conflicts_not_stale():
    delivery = SyndicatedDelivery({"t": ["threats"]})
    delivery.deliver(FINDING)
    changed = {**FINDING, "upstream_id": "up-2",
               "provenance": {"source": "new", "url": "https://e2"}}
    with pytest.raises(SyndicationConflictError):
        delivery.deliver(changed)
    # Stored copy unchanged; identical replay still idempotent.
    assert delivery.copies_for("t")[0]["upstream_id"] == "up-1"
    assert delivery.deliver(FINDING)[0]["provenance"] == FINDING["provenance"]


def test_copies_for_deepcopy_and_padded_read_paths():
    delivery = make()
    copies = delivery.deliver(FINDING)
    got = delivery.copies_for(" tenant-a ")
    assert len(got) == 1
    got[0]["provenance"]["source"] = "HACKED"
    assert delivery.copies_for("tenant-a")[0]["provenance"]["source"] == "wire"
    receipt = delivery.acknowledge(" tenant-a ", copies[0]["copy_id"])
    assert receipt is not None and receipt["acknowledged"] is True
    assert len(delivery.ack_receipts(" tenant-a ")) == 1


def test_identity_validation_typed_refusals():
    # Surrogate tenant/finding: refused, no raw UnicodeEncodeError.
    assert SyndicatedDelivery({"\ud800": ["x"]}).deliver(
        {**FINDING, "topic": "x"}) == []
    delivery = SyndicatedDelivery({"t": ["threats"]})
    assert delivery.deliver({**FINDING, "finding_id": "\ud800"}) == []
    # Unbounded finding id refused whole, never echoed/stored.
    assert delivery.deliver({**FINDING, "finding_id": "x" * 1000000}) == []
    assert delivery.copies_for("t") == []
    # Unhashable / non-text copy id: typed None, no raw TypeError.
    assert delivery.acknowledge("t", []) is None
    assert delivery.acknowledge("t", None) is None
    assert delivery.copies_for([]) == []


def test_duplicate_padded_subscribers_merge_topics():
    delivery = SyndicatedDelivery({"t": ["threats"], " t ": ["weather"]})
    assert len(delivery.deliver(FINDING)) == 1
    assert len(delivery.deliver({**FINDING, "finding_id": "f2",
                                  "topic": "weather"})) == 1


def test_padded_and_blank_and_none_topics():
    d = SyndicatedDelivery({"t1": ["news"]})
    out = d.deliver({"finding_id": " f1 ", "topic": " news ",
                     "provenance": " src ", "upstream_id": " u1 ",
                     "persisted_id": " p1 "})
    assert out and out[0]["finding_id"] == "f1"
    delivery = SyndicatedDelivery({"tenant-a": None})
    assert delivery.deliver({**FINDING, "upstream_id": " "}) == []


def test_dict_provenance_requires_source_and_url():
    delivery = SyndicatedDelivery({"t": ["threats"]})
    assert delivery.deliver(
        {**FINDING, "provenance": {"source": "wire"}}) == []
    out = delivery.deliver({**FINDING, "finding_id": " f1 "})
    assert out[0]["provenance"] == FINDING["provenance"]
    assert delivery.deliver(FINDING) == out


def test_hostile_subclasses_refused_without_invoking():
    class HostileStr(str):
        def strip(self, *a):
            raise RuntimeError("secret-text")

    class HostileDict(dict):
        def get(self, *a):
            raise RuntimeError("secret-text")

    delivery = SyndicatedDelivery({"t": ["threats"]})
    assert delivery.deliver(HostileDict(FINDING)) == []
    assert delivery.deliver({**FINDING, "finding_id": HostileStr("f1")}) == []
    assert SyndicatedDelivery(HostileDict({"t": ["threats"]})).deliver(
        FINDING) == []
    assert delivery.copies_for(HostileStr("t")) == []


def test_credential_shaped_refused_benign_token_ok():
    delivery = SyndicatedDelivery({"token-1": ["threats"]})
    assert len(delivery.deliver(FINDING)) == 1
    bad = SyndicatedDelivery({"t": ["threats"]})
    assert bad.deliver({**FINDING, "finding_id": "sk-1234567890abcdef"}) == []
    assert bad.deliver({**FINDING, "provenance": "password=hunter2"}) == []


def test_muse11_credential_finding_refused():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        assert make().deliver({**FINDING, "finding_id": bad}) == []


def test_muse11_plural_compact_credential_refused():
    for bad in ("secrets-1", "keys-1", "secretkey-1", "k-e-y-s-1"):
        assert make().deliver({**FINDING, "finding_id": bad}) == []
    assert make().deliver({**FINDING, "finding_id": "secretary-1"})


def test_muse16_prefixed_and_long_token_refused():
    long_id = "a" * 40
    split_id = ".".join(["abcd1234"] * 5)
    for bad in ("mysecret-1", "topsecret-1", "secretvalue-1", long_id, split_id):
        assert make().deliver({**FINDING, "finding_id": bad}) == []
    assert make().deliver({**FINDING, "provenance": {
        "source": "mysecret-1", "url": "https://example.test/f1"}}) == []
    assert make().deliver({**FINDING, "provenance": {
        "source": "wire", "url": "https://example.test/" + long_id}}) == []
    assert make().deliver({**FINDING, "finding_id": "secretary-1"})
