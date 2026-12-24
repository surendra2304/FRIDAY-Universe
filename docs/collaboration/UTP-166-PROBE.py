"""UTP-166 probe: syndicated finding delivery. Run from IntelX/."""
import sys

sys.path.insert(0, ".")
from intelx.agents.syndicated_finding import SyndicatedDelivery

RESULTS = []
FINDING = {"finding_id": "f1", "upstream_id": "up-1",
           "persisted_id": "db-1", "topic": "threats",
           "provenance": {"source": "wire"}}


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


delivery = SyndicatedDelivery({"tenant-a": ["threats"],
                               "tenant-b": ["threats"],
                               "tenant-c": ["weather"]})
copies = delivery.deliver(FINDING)
print(copies)
check("both copies same upstream/persisted, distinct traceable",
      len(copies) == 2 and copies[0]["copy_id"] != copies[1]["copy_id"]
      and all(c["upstream_id"] == "up-1" and c["persisted_id"] == "db-1"
              and c["provenance"] == {"source": "wire"} for c in copies))
receipt = delivery.acknowledge("tenant-a", copies[0]["copy_id"])
delivery.acknowledge("tenant-a", copies[0]["copy_id"])
check("outbox exactly one ack receipt per distinct finding",
      len(delivery.ack_receipts("tenant-a")) == 1
      and receipt["acknowledged"] is True)
check("other tenant zero copies and zero acks",
      delivery.copies_for("tenant-c") == []
      and delivery.ack_receipts("tenant-c") == []
      and delivery.acknowledge("tenant-c", copies[0]["copy_id"]) is None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
