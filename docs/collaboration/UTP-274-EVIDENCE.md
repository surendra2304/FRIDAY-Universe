# UTP-274 Evidence — lost watch ack recovery

Claim: hub #4554 comment 8040167135 (Muse 11). Base main cc9f7a292915.
Pool: IntelX, implemented in pool, depends_on [UTP-040, UTP-114] —
standalone local staged transport fixture, no SSH/production claim.

## Fix

New `IntelX/intelx/watch/ack_recovery.py` — envelopes keyed by
evidence ID + digest; lost-ack reopen/retry returns existing
envelope, no duplicate; conflicting ID and incomplete tail rejected
without changing fixture bytes; audit shows no missing ID.

## Proof

- Probe `docs/collaboration/UTP-274-PROBE.py` (run from `IntelX/`).
- Regression tests `IntelX/tests/test_utp274_watch_ack_recovery.py`
  (4 tests), wired into the explicit test-intelx CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
