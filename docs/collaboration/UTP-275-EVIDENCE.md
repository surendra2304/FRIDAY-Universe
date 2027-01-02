# UTP-275 Evidence — malformed decision scores refused

Claim: hub #4554 comment 8040215386 (Muse 11). Base main cc9f7a292915.
Pool: Cortex, implemented in pool, depends_on [UTP-037, UTP-273] —
standalone local fixture matrix.

## Fix

New `Cortex/cortex/decision/score_guard.py` — malformed (incl. bool /
numeric string), non-finite and unknown-criterion writes refused
before mutation; good value unchanged; missing cell remains missing;
finite matrix recommends expected choice.

## Proof

- Probe `docs/collaboration/UTP-275-PROBE.py` (run from `Cortex/`).
- Regression tests `Cortex/tests/unit/test_utp275_decision_scores.py`
  (4 tests), wired into the explicit test-cortex CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
