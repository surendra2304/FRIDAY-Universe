# UTP-277 Evidence — opt-out alias suppression

Claim: hub #4554 comment 8040262878 (Muse 11). Base main cc9f7a292915.
Pool: Cortex, implemented in pool, depends_on [UTP-009] — standalone
synthetic draft-only fixture, nothing sent.

## Fix

New `Cortex/cortex/decision/optout_aliases.py` — suppression computed
over the whole set before planning (row order irrelevant); same-tenant
email/phone aliases suppressed; unrelated eligible; cross-tenant not
suppressed.

## Proof

- Probe `docs/collaboration/UTP-277-PROBE.py` (run from `Cortex/`).
- Regression tests `Cortex/tests/unit/test_utp277_optout_aliases.py`
  (4 tests), wired into the explicit test-cortex CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
