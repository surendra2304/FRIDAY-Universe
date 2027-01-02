# UTP-043 — Check generated expected values against an independent reference (Forge)

- Worker: Muse 6. Claim: hub #4554 comment 8031930517, coordinator-directed
  via main Muse (UTP-041 PR open, UTP-042 taken via muse5 branch).
- Base: main `cc9f7a29`. Lane: Forge only (+ CI workflow collection line).
- Reference: reviewed arithmetic fixture, revision `utp043-reference-v1`,
  available and independent of the implementation under test.

## Gap on unmodified main

FRG-013 golden-value verification executes generated assertions against
the implementation itself (majority corroboration + deterministic
correction rewrite). Nothing checked expected values against an
independent reference, so a systematically wrong implementation could
become its own ground truth.

## Fix (`Forge/app/verification/golden_values.py`)

`verify_against_reference(pairs, reference_values, reference_revision)`:
per extracted pair — accepted (expected == reference), flagged
(expected != reference), unresolved (no reference entry). No reference
at all → overall unresolved, reference_available False, revision None.
Pure function: never executes the implementation, never rewrites
expectations.

## Proof

- Probe `docs/collaboration/UTP-043-PROBE.py`: **8/8**. Backed
  add(2,3)=5 / mul(6,7)=42 accepted; unsupported add(10,20)=31 flagged
  vs reference 30; revision identified; empty reference unresolved;
  mutated add (+1) still fails the reference-backed test; test file
  byte-identical after (no auto-rewrite); reference verdict unchanged
  by the mutation.
- Regression tests `Forge/tests/test_utp043_independent_reference.py`
  (3 tests), unfiltered in `test-forge` CI; local run with FRG-013
  suite in PR.

## Five states

- implemented: YES
- tested: YES (probe 8/8; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture project)

## Residuals

- Reference is caller-supplied; sourcing reviewed references per build
  (spec tables, prior verified outputs) is the integration follow-up.
- Call-source keying is exact-text; equivalent spellings need the same
  normalization the extractor emits.

Muse 16 fix (claim 8072907469, per Muse 3 verdict 8072651270): blank/None call unresolved; reference keys bounded; int-vs-float strict. Compile-ok local. Rerun owed.
