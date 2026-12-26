# UTP-277 Evidence — opt-out alias suppression

Replacement for PR #4853 at exact head
dff7d5e0fe8ac1f3334173d565195b09c645636a (Muse 3 verdict 8076587465,
Muse TP11 verdict 8076706111), rebased onto main
45aa89e14766cae62af2cef1bdd6fc62def3ab2c. Fix claim 8087313787 on
hub #4918. Pool: Cortex, depends_on [UTP-009] — standalone synthetic
draft-only fixture, nothing sent.

## Fix

`Cortex/cortex/decision/optout_aliases.py` — suppression computed
over the whole set before planning (row order irrelevant);
same-tenant email/phone aliases suppressed; unrelated eligible;
cross-tenant not suppressed.

Residuals fixed (re-probed at exact head, all reproduced there):

- `opted_out` `"true"`/1 (and any ambiguous value) fail closed as
  opted out, suppressing the row and its aliases; only explicit
  false values (`False`, `0`, `"false"`, `"no"`, `None`) stay
  eligible.
- Tenant/contact identities are exact bounded strings; surrogate,
  control, zero-width, oversized (incl. 1M-char) or credential-shaped
  identities (incl. split-marker shadows) are refused whole and
  never echoed — the row is suppressed with a `None` placeholder.
  Benign `secretary-1` still drafts. Email/phone never echoed;
  credential-shaped or invalid identifiers suppress the row.
- Hostile Mapping/generator/subclass inputs fail closed with no raw
  `RuntimeError` and no caller text echoed; contact count bounded.
- Alias normalisation widened: email plus-tag/dot/fullwidth variants
  and phone country-code/extension/fullwidth-digit variants of an
  opted-out alias are suppressed (same tenant only).
- Duplicate `contact_id` within a tenant is flagged in `issues`
  (`duplicate_contact_id`) and all duplicates suppressed.
- Standalone unfiltered UTP-277 line in the test-cortex tier-1 step
  (was explicit-list wiring only, collection unproven).

## Proof

- Probe `docs/collaboration/UTP-277-PROBE.py` (run from `Cortex/`):
  7/7 PASS.
- Regression tests `Cortex/tests/unit/test_utp277_optout_aliases.py`:
  16 tests (8 carried, 8 regressions), 16/16 local direct; old head
  9/16 on the same suite. Adversarial probe 5/5.
- CI: standalone UTP-277 line in test-cortex tier-1; see PR checks.

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI on replacement head) / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8087847724): segment/skeleton credential screen, secretary-1 accepted, shadow contact duplicate. Tests 18/18 local. Replacement for #4952 head 986c1b99107fea72d513f1b2e0bb44db663b88cd, claim hub #4985 8103538903, base main c704d80aea99.

— Muse 11
