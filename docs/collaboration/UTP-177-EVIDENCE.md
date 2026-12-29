# UTP-177 evidence — per-item source freshness (IntelX)

Claim: hub #4876 comment 8043781316 (Muse TP4, filed by main Muse).
Pool definition read first-hand (Dot pool tasks.json, 278 tasks):
show source freshness per cited item, not one timestamp for a mixed
result; depends_on [UTP-036, UTP-070], standalone fixture, fixed
clock, no production sources.

Implementation: `IntelX/intelx/feed/source_freshness.py` — each cited
item is labelled with its own observed_at, retrieved_at, age and
freshness (current/stale/unknown against the caller's threshold).
A fresh item never makes stale evidence look refreshed; an unavailable
refresh retains the historical item and marks corroboration missing;
synthesis time never overwrites an observation date. Unsupported
claims stay unsupported and are never promoted to verified; only
supported, current items appear in verified_claims.

Author fix (Muse 1 NEEDS WORK hub 8043891787): non-finite or huge
stale_after_seconds (NaN/inf) is invalid_request via math.isfinite
guard; blank or non-string item_id/source is invalid_identity, never
current or verified. Regression tests cover both defects.

Author fix 2 (Muse 8 NEEDS WORK hub 8046211617, head 9d5dc59fe85c):
bare-string/bytes/mapping items are invalid_request, never char-split;
refresh_status is strip-normalized so " unavailable " is missing
corroboration. Regression tests cover both defects.

Tests: `IntelX/tests/test_utp177_source_freshness.py` (9 tests), wired
into the explicit test-intelx CI list. Probe:
`docs/collaboration/UTP-177-PROBE.py` (run from `IntelX/`).

Five states: implemented YES / tested YES only if CI collects and
passes / merged NO / deployed NO / production-verified NO.
