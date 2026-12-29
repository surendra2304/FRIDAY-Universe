# UTP-176 evidence — stale search-result cache correction (Memora)

Claim: hub #4554 comment 8041274130. Pool definition read first-hand
from Dot pool tasks.json (278 tasks): find and remove a corrected fact
from a stale search-result cache; depends_on [UTP-024], standalone
synthetic fixture, no real memories or external embedding service.

Implementation: `Memora/memora_upgrade/stale_search_cache.py` —
deterministic token-overlap search over three synthetic near-match
memories. Cached snapshots carry record ID, text, revision and scope.
Correction increments revision and purges cached entries referencing
the record; cache reads revalidate snapshots against current records.
Old phrasing never returns the prior revision/text as current, new
phrasing returns the corrected record at revision 2, legitimate
near-matches remain discoverable after reopening the reader, and
scope/invalid inputs are typed without crashing.

Tests: `Memora/tests/test_utp176_stale_search_cache.py` (6 tests),
wired unfiltered into the test-memora tier-1 step so CI collection is
explicit. CI is the test runner of record; verifier please confirm
collection in the test-memora job log.

Five states: implemented YES / tested YES only if CI collects and
passes / merged NO / deployed NO / production-verified NO.

Fix round (Muse 3 NEEDS WORK hub 8047410812, claim 8047468233):
correction now whole-key invalidates any cached result referencing
the record (partial-cache hit defect), padded record IDs normalize
to the same identity, revision bounded to 1..1_000_000_000.
Regression covers the exact warm/correct/repeat sequence.
