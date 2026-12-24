"""UTP-200 probe. Run from IntelX/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from intelx.agents.evidence_producer import attribute_evidence
except ImportError:
    attribute_evidence = None
check("evidence producer API exists", attribute_evidence is not None)
if attribute_evidence:
    permitted = {"producer-a": {"writer-1"}}
    base = {"evidence_id": "ev-1", "declared_producer": "producer-a",
            "event_writer": "writer-1", "payload": "secret-payload"}
    r = attribute_evidence(base, permitted)
    check("permitted writer + evidence ID verified, no payload",
          r["verified"] and r["evidence_id"] == "ev-1"
          and "secret-payload" not in repr(r))
    r = attribute_evidence({**base, "event_writer": "writer-x"}, permitted)
    check("unpermitted writer unknown, cannot verify",
          r["producer"] == "unknown" and not r["verified"])
    r = attribute_evidence({**base, "declared_producer": None}, permitted)
    check("missing producer unknown", r["status"] == "unknown")
    r = attribute_evidence(
        {**base, "declarations": [{"producer": "producer-b"}]}, permitted)
    check("conflicting producer unknown", r["status"] == "unknown")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
