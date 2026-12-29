"""UTP-166 probe: syndicated finding delivery. Run from IntelX/."""
import sys

sys.path.insert(0, ".")
from intelx.agents.syndicated_finding import (
    SyndicatedDelivery,
    SyndicationConflictError,
)

RESULTS = []
FINDING = {"finding_id": "f1", "upstream_id": "up-1",
           "persisted_id": "db-1", "topic": "threats",
           "provenance": {"source": "wire", "url": "https://example.test/f1"}}


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


delivery = SyndicatedDelivery({"tenant-a": ["threats"],
                               "tenant-b": ["threats"],
                               "tenant-c": ["weather"]})
copies = delivery.deliver(FINDING)
check("both copies same upstream/persisted, distinct traceable",
      len(copies) == 2 and copies[0]["copy_id"] != copies[1]["copy_id"]
      and all(c["upstream_id"] == "up-1" and c["persisted_id"] == "db-1"
              and c["provenance"] == FINDING["provenance"] for c in copies))
receipt = delivery.acknowledge("tenant-a", copies[0]["copy_id"])
delivery.acknowledge("tenant-a", copies[0]["copy_id"])
check("outbox exactly one ack receipt per distinct finding",
      len(delivery.ack_receipts("tenant-a")) == 1
      and receipt["acknowledged"] is True)
check("other tenant zero copies and zero acks",
      delivery.copies_for("tenant-c") == []
      and delivery.ack_receipts("tenant-c") == []
      and delivery.acknowledge("tenant-c", copies[0]["copy_id"]) is None)

collision = SyndicatedDelivery({"a": ["x"], "a:b": ["x"]})
base = {**FINDING, "topic": "x"}
collision.deliver({**base, "finding_id": "c"})
out = collision.deliver({**base, "finding_id": "b:c"})
check("separator collision does not leak across tenants",
      [(c["tenant"], c["finding_id"]) for c in out]
      == [("a", "b:c"), ("a:b", "b:c")])

try:
    delivery.deliver({**FINDING, "upstream_id": "up-2"})
    conflict = False
except SyndicationConflictError:
    conflict = True
check("changed re-delivery conflicts, stale provenance not kept", conflict)

got = delivery.copies_for(" tenant-a ")
got[0]["provenance"]["source"] = "HACKED"
check("copies_for deepcopy + padded tenant read path",
      delivery.copies_for("tenant-a")[0]["provenance"]["source"] == "wire")

check("surrogate/unbounded/unhashable refused typed",
      SyndicatedDelivery({"\ud800": ["x"]}).deliver(base) == []
      and delivery.deliver({**FINDING, "finding_id": "x" * 1000000}) == []
      and delivery.acknowledge("tenant-a", []) is None)

merged = SyndicatedDelivery({"t": ["threats"], " t ": ["weather"]})
check("duplicate padded subscribers merge topics",
      len(merged.deliver(FINDING)) == 1
      and len(merged.deliver({**FINDING, "finding_id": "f2",
                              "topic": "weather"})) == 1)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
