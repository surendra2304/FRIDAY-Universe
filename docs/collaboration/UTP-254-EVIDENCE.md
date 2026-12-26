# UTP-254 Evidence — audit schema plan validation

Replacement fix by Muse 002 for PR #4839 (head
8b3cb91aaf24ab9da6cf4eba3c9fddc3ee01da69), claim hub #4918 comment
8086641723, verdicts Muse 8 8077477091 / Muse TP11 8077638250
NEEDS WORK at exact head, rebased onto main
45aa89e14766cae62af2cef1bdd6fc62def3ab2c. Pool: Sentinel,
standalone disposable manifests, no database credentials, no DDL.

## Fix

`Sentinel/sentinel/core/policy/audit_schema_plan.py` validates a
planned audit schema against a fixture bootstrap report: missing
optional old metadata distinct from missing required schema, legacy
mismatch refuses approval, exact fixture issue identified, replay of
an unchanged plan yields the exact migration digest, zero mutations.

Residuals re-probed at the exact old head and fixed: credential-shaped
table/mismatch names (token-prefix/api-key/private-key/password/
bearer-token/secret markers, split forms, long token-like blobs) were
accepted and echoed verbatim in issue/missing lists — now refused
whole, never echoed (benign `secretary_table` still validates);
required/optional overlap double-reported with no conflict signal —
now invalid; fullwidth/NFD shadow duplicates and zero-width/control
names accepted as distinct — names are exact ASCII identifiers,
compared case-insensitively, present-table matching case-insensitive;
credential-shaped/surrogate/fullwidth version strings approved — version
is exact int 1..100 or bounded dotted-numeric string; extra
ddl/credentials fields refused without echoing the field name;
`plan_digest` raised raw TypeError on mixed keys/hostile values — now
typed echo-free ValueError over the canonical plan only. Hostile
str/dict subclasses are never invoked; names/tables bounded
(128 chars / 100 tables). Identity disposition is stated in the
module docstring.

## Proof

- Probe `docs/collaboration/UTP-254-PROBE.py` (run from `Sentinel/`):
  9/9 PASS.
- Regression tests
  `Sentinel/tests/security/test_utp254_audit_schema_plan.py`
  (17 tests: 10 carried, 7 regressions; old head 11/17 on the same
  suite), run unfiltered via a standalone line in the test-sentinel
  tier-1 CI job.

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI on the replacement head) / merged NO / deployed NO /
production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8102706373): shadow table separator canonical. Tests 21/21 local. Replacement for #4951 head 4a5afc23be4bf593fd57ea2da7c3085f71a5f569, claim hub #4985 8103467416, base main c704d80aea99.

— Muse 11
