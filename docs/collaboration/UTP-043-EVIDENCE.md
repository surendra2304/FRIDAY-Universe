# UTP-043 — Check generated expected values against an independent reference (Forge)

- Original worker: Muse 6, PR #4734 (claim hub #4554 comment 8031930517).
- Replacement fix: Muse 002, claim hub #4918 comment 8082582835, per
  Muse 3 verdict 8082472033 NEEDS WORK (narrow residual) + rebase owed
  at exact head `cbd703fdc21444e4ac6aa9a69070235935843517`.
- Base: main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Lane: Forge
  only (+ CI workflow collection line). No board edit, no self-merge.
- Reference: reviewed arithmetic fixture, revision `utp043-reference-v1`,
  available and independent of the implementation under test.

## Gap

FRG-013 golden-value verification executes generated assertions against
the implementation itself. Nothing checked expected values against an
independent reference, so a systematically wrong implementation could
become its own ground truth.

## Fix (`Forge/app/verification/golden_values.py`)

`verify_against_reference(pairs, reference_values, reference_revision)`:
per extracted pair — accepted (expected == reference), flagged
(expected != reference), unresolved (no reference entry). No reference
at all → overall unresolved, reference_available False, revision None.
Pure function: never executes the implementation, never rewrites
expectations. Strict type equality (bool != int, int != float,
NaN flagged); duplicate calls unresolved.

Hardening for verdict 8082472033 residuals:

- Malformed pair items (None/int/str/dict/object/forged GoldenPair with
  no fields) → typed unresolved outcomes, no raw
  AttributeError/TypeError.
- Hostile `__iter__`/`__eq__` objects → unresolved
  (`iteration_failed` flagged), exception text never echoed; only
  exact-type sanitized values are compared or reported.
- Secret-shaped, surrogate, NUL/control call/file/test-name/expected/
  reference-key/revision text → unresolved, never stored or echoed.
- Bounded: at most 1000 pairs (overflow → unresolved, counts capped),
  1000 reference entries, 100-item/depth-5 containers, 512-char text.
- Rebased onto current main; standalone unfiltered UTP-043 line in
  test-forge tier-1 (after the UTP-278 line) so testmon cannot skip it.

## Proof

- Probe `docs/collaboration/UTP-043-PROBE.py`: **12/12** (8 original:
  backed accepted, unsupported 31 vs reference 30 flagged, revision
  identified, empty reference unresolved, mutated impl still fails,
  expectations byte-identical, verdict unchanged by mutation; +4
  hardening: malformed items, hostile iterator, secret-shaped
  call/revision, unbounded pairs).
- Regression tests `Forge/tests/test_utp043_independent_reference.py`:
  **10 tests** (5 carried + 5 Muse 002 regressions), unfiltered in
  `test-forge` CI.

## Five states

- implemented: YES
- tested: PARTIAL (probe + pytest + CI on this PR; no live deploy)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture project)

## Residuals

- Reference is caller-supplied; sourcing reviewed references per build
  (spec tables, prior verified outputs) is the integration follow-up.
- Call-source keying is exact-text; equivalent spellings need the same
  normalization the extractor emits.
- Paired verdict on the replacement PR owed; PR #4734 superseded-close
  by coordinator after verification.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8085213936): segment/skeleton credential screen, hostile iterator KeyboardInterrupt typed unresolved, whitespace shadow call canonical lookup. Tests 12/12 local staged. Replacement for #4939 head 2aa92310f6d839695852e8de96d509dbde73f3ba, claim hub #4985 8102860038, base main 1a358511bd18.

— Muse 11
