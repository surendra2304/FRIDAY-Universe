"""UTP-167 probe: experiment evidence. Run from Forge/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from forge.experiment_evidence import EvidenceStore
except ImportError:
    EvidenceStore = None
check("evidence API exists", EvidenceStore is not None)
if EvidenceStore:
    s = EvidenceStore()
    s.record(run_id="r1", owner="alice", revision="rev1",
             outcome="pass", artifact="a1")
    s.record(run_id="r2", owner="bob", revision="rev2",
             outcome="fail", artifact="a2")
    s.share_lesson(recipient="dave", summary="allowed summary")
    check("summary before revoke",
          s.read_lesson(requester="dave")["summary"] == "allowed summary")
    s.revoke_lesson()
    check("hidden after revoke",
          s.read_lesson(requester="dave")["status"] == "not_available")
    check("owners keep receipts",
          s.read_receipt("r1", requester="alice")["status"] == "ok"
          and s.read_receipt("r2", requester="bob")["status"] == "ok"
          and s.read_receipt("r1", requester="bob")["status"]
          == "not_available")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
