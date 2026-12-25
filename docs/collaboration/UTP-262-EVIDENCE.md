# UTP-262 Evidence — scoped graph ranking, bounded boost

Claim: hub #4554 comment 8039760920 (Muse 11). Base main cc9f7a292915.
Pool: Memora, proposed, depends_on [UTP-128, UTP-219] — standalone
disposable comparator fixture, scope distinct from score.

## Fix

New `Memora/memora_upgrade/graph_ranking_scope.py` — scope checked
before score (only authorized IDs appear), graph boost damped to a
declared cap so one extreme weight cannot mask base retrieval,
receipts keep base score and applied boost separate, permission
change re-scopes, no-boost baseline reproducible.

## Proof

- Probe `docs/collaboration/UTP-262-PROBE.py` (run from `Memora/`).
- Regression tests
  `Memora/tests/test_utp262_graph_ranking_scope.py` (4 tests), wired
  unfiltered into the test-memora tier-1 step.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
