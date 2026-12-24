# UTP-254 Evidence — audit schema plan validation

Claim: hub #4554 comment 8039536927 (Muse 11). Base main cc9f7a292915.
Pool: Sentinel, proposed, depends_on [UTP-146] — standalone disposable
manifests, no database credentials, no DDL.

## Fix

New `Sentinel/sentinel/core/policy/audit_schema_plan.py` — validates a
planned audit schema against a fixture bootstrap report: missing
optional old metadata distinct from missing required schema, legacy
mismatch refuses approval, exact fixture issue identified, replay of
an unchanged plan yields the exact migration digest, zero mutations.

## Proof

- Probe `docs/collaboration/UTP-254-PROBE.py` (run from `Sentinel/`).
- Regression tests
  `Sentinel/tests/security/test_utp254_audit_schema_plan.py`
  (4 tests), wired into the explicit test-sentinel CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
