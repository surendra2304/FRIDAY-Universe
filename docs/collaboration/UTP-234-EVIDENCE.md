# UTP-234 Evidence — fixture service identity before dispatch

Claim: hub #4554 comment 8039328751 (Muse 11). Base main cc9f7a292915.
Pool: Memora, proposed, depends_on [UTP-112] — standalone local
fixture, dummy identities only, no real credential paths.

## Fix

New `Memora/memora_upgrade/fixture_identity.py` — disposable
dispatcher whose approved dummy binding (service name, identity
label, binding version) must match exactly before a stored-memory
request is dispatched. Missing/mismatched binding is denied
pre-dispatch, naming the field without any secret value, and never
changes memory. Reopening the same named fixture keeps the same
binding/memory and redacted denial labels. No external service.

## Proof

- Probe `docs/collaboration/UTP-234-PROBE.py` (run from `Memora/`).
- Regression tests `Memora/tests/test_utp234_fixture_identity.py`
  (4 tests), wired unfiltered into the test-memora tier-1 step.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8071322619, per Muse 18 verdict 8071165248): approved_binding mapping/non-blank fields validated; memory_key validated. 6/6 direct local. Rerun owed.
