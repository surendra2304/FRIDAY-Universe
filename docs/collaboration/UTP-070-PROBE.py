"""UTP-070 probe: freshness receipts. Run from IntelX/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from intelx.freshness_receipts import FreshnessStore
except ImportError:
    FreshnessStore = None
check("freshness store API exists", FreshnessStore is not None)
if FreshnessStore:
    store = FreshnessStore()
    store.write(source="synthetic-feed", observed_at="2026-12-24T10:00:00Z",
                revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
    delivered = store.consume(consumer="digest",
                              delivered_at="2026-12-24T10:02:00Z")
    failed = store.write(source="synthetic-feed",
                         observed_at="2026-12-24T11:00:00Z", revision="rev-2",
                         attempted_at="2026-12-24T11:01:00Z", fail=True)
    fresh = store.freshness()
    print(fresh)
    check("one record reads back with source/observed/revision",
          delivered["record"]["authoring_revision"] == "rev-1"
          and delivered["source_observed_at"] == "2026-12-24T10:00:00Z")
    check("consumer correlation present",
          delivered["consumer_correlation"] == "digest:synthetic-feed:rev-1")
    check("failed write does not advance persisted/delivered",
          failed["last_successfully_persisted_at"] == "2026-12-24T10:01:00Z"
          and failed["last_delivered_at"] == "2026-12-24T10:02:00Z"
          and fresh["record"]["authoring_revision"] == "rev-1")
    check("observation and attempt shown separately",
          fresh["source_observed_at"] == "2026-12-24T10:00:00Z"
          and fresh["last_attempted_processing_at"] == "2026-12-24T11:01:00Z")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
