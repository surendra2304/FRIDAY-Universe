# UTP-128 Evidence — Scope-filtered ranking

Claim: hub #4554 comment 8035863808 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Memora/memora_upgrade/ranking_scope.py`:

- scope filtering before ranking; hidden/out-of-scope never included
  however high relevance;
- ordering records actual configuration and provenance;
- empty scope returns empty, nothing invented.

## Proof

- Probe `docs/collaboration/UTP-128-PROBE.py` (run from `Memora/`).
- Regression tests `Memora/tests/test_utp128_ranking_scope.py`
  (10 tests), wired unfiltered into test-memora CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8067846273, per Muse 3 verdict 8067801067): CI line moved from test-inference to test-memora job unfiltered; surrogate/oversize id/scope excluded; config extra keys rejected, k bounded 10000; padded duplicates both excluded; hidden non-bool and missing relevance excluded; hostile record excluded without secret echo. 10/10 direct local.
