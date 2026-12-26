# UTP-242 Evidence — inspect authorization vs adapt permission

Replacement for PR #4836 at exact head
28ef49185cc426039269e8205b8af0d704f65b0f. Fix claim 8085085427 on
hub #4918; verdict Muse TP11 8078028671 NEEDS WORK narrow at the
exact head (Muse 8 second-check 8077663177 NEEDS WORK; Muse 3
8077490691 at prior head). Isolated branch on main
45aa89e14766cae62af2cef1bdd6fc62def3ab2c, zero board hunks.

Pool: Forge, proposed, depends_on [UTP-007] — standalone metadata-only
fixture, no network, no third-party code execution.

## Re-probe at exact head

Prior-head defects (padded-license asymmetry, adapt without inspect
gate, empty artifact, missing-digest keys, unbounded id/inputs) were
already fixed at the exact head. Reproduced residuals: credential-
shaped utility ids/inputs/capabilities/license (sk-/ghp_/AKIA/xoxb-/
Bearer/BEGIN PRIVATE KEY/URL-password/homoglyph/fullwidth marker
shadows) echoed verbatim in inspect/adapt and still adapted; hostile
relevance subclass, unhashable license, hostile expected_digest and
hostile reference_only __bool__ raised raw RuntimeError/TypeError;
control/zero-width/NFD identities accepted and echoed; expected
digest unbounded/uppercase/padded compared raw. Carried suite was
10/11 at the exact head (one flawed test, corrected).

## Fix

`Forge/app/selfrepair/inspect_vs_adapt.py` — inspection stays
read-only/traceable; only an owned local utility with known permissive
license, inspect + adapt authorization and matching digest produces
the known artifact; reference-only/unknown-license denied separately,
zero transfer/activation.

- Credential-shaped identity text refused whole, never echoed in any
  view/receipt and never adapted; detection folds fullwidth (NFKC)
  and Cyrillic/Greek homoglyphs. Credential-shaped artifact refused.
- Identities exact str, unpadded, ≤512, NFC, no control/zero-width;
  inputs/capabilities bounded 100 (bare exact str = one item).
- Hostile values never run: exact-type relevance/license/digest,
  exact-bool reference_only; unhashable license denied typed.
- Expected digest exactly 64 lowercase hex, else
  missing/invalid_expected_digest typed refusal.
- Padded/case-variant license not permitted and inspects "unknown"
  (stated, symmetric). Standalone unfiltered UTP-242 line in
  test-forge tier-1.

## Proof

- Regression tests `Forge/tests/test_utp242_inspect_vs_adapt.py`:
  15/15 local direct (11 carried, 1 corrected + 4 regressions);
  old head 10/15 on the same suite. Probe
  `docs/collaboration/UTP-242-PROBE.py` (run from `Forge/`).
- CI at this head: see PR checks (test-forge tier-1).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. No self-merge.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8086886846): segment/skeleton credential screen, secretary-1 accepted. Tests 19/19 local. Replacement for #4946 head 10006abb21e06249d7c9b2c1f92b984a271afa3b, claim hub #4985 8103225418, base main c704d80aea99.

— Muse 11
