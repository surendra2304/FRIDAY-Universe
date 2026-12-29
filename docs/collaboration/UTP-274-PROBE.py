"""UTP-274 probe: watch ack recovery. Run from IntelX/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from intelx.watch.ack_recovery import LocalWatchOutbox
except ImportError:
    LocalWatchOutbox = None

check("watch ack API exists", LocalWatchOutbox is not None)
if LocalWatchOutbox:
    outbox = LocalWatchOutbox()
    first = outbox.append(evidence_id="fixture-story-1",
                          content="fixture content", acknowledge=False)
    retry = outbox.reopen().append(evidence_id="fixture-story-1",
                                   content="fixture content")
    conflict = outbox.append(evidence_id="fixture-story-1",
                             content="changed")
    print(first, retry, conflict)
    check("lost ack retry existing envelope",
          retry["status"] == "acknowledged_existing"
          and outbox.effects == 1)
    check("conflicting id rejected",
          conflict["status"] == "rejected_conflicting_id")
    check("audit no missing id",
          outbox.audit(["fixture-story-1"])["missing_ids"] == [])

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
