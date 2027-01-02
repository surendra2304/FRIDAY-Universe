"""UTP-166: syndicated finding to right subscriber, provenance kept."""

from intelx.agents.syndicated_finding import SyndicatedDelivery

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
    # Re-delivery is idempotent: still one copy per tenant.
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
    # Other tenant cannot ack tenant-a's copy: zero receipts.
    assert delivery.acknowledge("tenant-c", copies[0]["copy_id"]) is None
    assert delivery.ack_receipts("tenant-c") == []
    assert delivery.ack_receipts("tenant-b") == []


def test_m16_wrong_subscriber_never_receives():
    delivery = make()
    delivery.deliver(FINDING)
    assert delivery.copies_for("tenant-c") == []



def test_m16_padded_finding():
    from intelx.agents.syndicated_finding import SyndicatedDelivery
    d=SyndicatedDelivery({"t1":["news"]})
    out=d.deliver({"finding_id":" f1 ","topic":" news ","provenance":" src ","upstream_id":" u1 ","persisted_id":" p1 "})
    assert out and out[0]["finding_id"]=="f1"


def test_m16_blank_provenance_ids_and_none_topics():
    delivery = SyndicatedDelivery({"tenant-a": None})
    finding = {"finding_id": "f1", "topic": "x", "provenance": "p",
               "upstream_id": " ", "persisted_id": "p1"}
    assert delivery.deliver(finding) == []


def test_m16_dict_provenance_and_padded_alias():
    delivery = SyndicatedDelivery({"t": ["x"]})
    finding = {"finding_id": " f1 ", "topic": "x",
               "provenance": {"source": "wire", "url": "https://e"},
               "upstream_id": "u", "persisted_id": "p"}
    out = delivery.deliver(finding)
    assert out[0]["provenance"] == finding["provenance"]
    assert delivery.deliver({**finding, "finding_id": "f1"}) == out
