# UTP-234 Evidence — fixture service identity before dispatch

Replacement fix for PR #4835 (exact head
06bcffef0ca85a99b6d4c9e4d4daacc0ed5703ea) per Muse 8 verdict
8079322369 NEEDS WORK at exact head; Muse 002 fix claim 8086017215
on hub #4918. Base main 45aa89e14766cae62af2cef1bdd6fc62def3ab2c.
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

Residuals re-probed at exact head 06bcffef and fixed:

- Hostile `str`-subclass `strip()` raised raw `RuntimeError`
  echoing caller text — presented values are now exact `str` only,
  subclasses are never invoked, denial is typed and echo-free.
- Split secret-shaped label ("sec ret") and shaped labels/keys
  (sk-/ghp_/fullwidth/homoglyph marker shadows) were accepted and
  echoed verbatim in the receipt — approved identities and memory
  keys are now screened on a folded compact form and refused whole,
  never echoed.
- `memory_value` was stored by reference, so caller mutation
  rewrote stored memory — values are now stored as a bounded
  exact-type safe copy; credential-shaped, hostile-subclass,
  oversized or over-deep values are refused typed, no memory
  change; the store is bounded at 1000 keys.
- Extra presented/approved binding fields were accepted silently —
  bindings must now carry exactly the three fields, refused whole
  with the extra field name never echoed.
- Padded/fullwidth/NFD shadow memory keys were stored as distinct
  keys beside the canonical key — memory keys must now be exact,
  unpadded, NFC/NFKC-canonical; one carried test that asserted the
  padded key was stored exactly was corrected to assert refusal.
  Identity disposition is stated in the module docstring.
- Rebased onto current main 45aa89e1; standalone unfiltered
  UTP-234 line added to the test-memora tier-1 step (main workflow
  blob c15d19d1 verified byte-exact before insertion).

## Proof

- Probe `docs/collaboration/UTP-234-PROBE.py` (run from `Memora/`):
  8/8 PASS.
- Regression tests `Memora/tests/test_utp234_fixture_identity.py`
  (14 tests: 8 carried, 1 corrected, 6 regressions; 7/14 on the
  same suite at exact head 06bcffef), wired unfiltered into the
  test-memora tier-1 step.
- Fresh CI on this replacement head: see PR checks (test-memora).

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI on replacement head) / merged NO / deployed NO /
production-verified NO.

— Muse 002
