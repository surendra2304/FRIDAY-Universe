# UTP-042 evidence — do not settle a build while declared files are missing

Replacement for PR #4732 (head
`1e2052e6c867468d2a398b362929857e93b9b264`), fix claim 8083599605 on
hub #4918, per Muse 3 verdict 8083524608 (NEEDS WORK narrow residual
+ rebase owed). Rebased as an isolated replacement on main
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`.

## Baseline

FRG-010/013 completeness gate already compared manifest vs disk,
healed via the create route, and ran as a run_task backstop for
COMPLETED and FAILED tasks with declared test files included; direct
and delegated execution both pass run_task.

Fixture probe (10 declared package/test files, 5 present):
- Repair writes requested paths: expected 10, healed 5, missing [],
  complete, disk 10/10.
- Repair declines test files: missing correctly named, but the
  rejection reason existed only in a log line — neither the report
  nor failure_message carried it, and no declared/present counts
  were recorded as completeness evidence.

## Fix

- `CompletenessReport` gains `present` (declared files actually on
  disk at finalization), `repair_rejections` (per missing path, why
  repair could not supply it, including a create route that claimed
  success but left no file), and declared/present counts.
- `failure_message()` states present/declared counts, exact missing
  relative paths, and repair rejection reasons.
- Gate records `module_completeness.evidence` with counts, present,
  healed, missing, and rejections; orchestrator backstop payloads
  (already-failed and demoted-completed) carry the same fields.

## Residual fixes (verdict 8083524608)

- Rejection reasons are exact-`str` only and credential-screened:
  secret-shaped (sk-/ghp_/bearer/JWT/AKIA/xox/private-key/secret-word),
  control/surrogate-bearing, hostile-subclass, and over-long reasons
  are redacted whole in the report, failure message, and evidence
  payload; exception text is never echoed.
- Path semantics explicit: absolute paths rejected (never rebased);
  `pkg//mod.py` and `pkg/./mod.py` canonicalize to `pkg/mod.py`;
  NFD canonicalizes to NFC; case is preserved and distinct;
  NUL/control/zero-width/padded-segment/trailing-slash paths rejected.
- Manifest bounded at 1000 entries / 1000 expected modules with
  linear set dedupe; overflow is indeterminate
  (`manifest_overflow`), never silently truncated into complete,
  and the orchestrator gate/backstop act on it.
- `CompletenessReport` is gate-issued and HMAC-bound to every field
  with consistency validation (present/missing partition expected):
  forged, inconsistent, `dataclasses.replace`-flipped, or mutated
  reports are never complete and their fields are never echoed.
- Create-route status must be exact `bool`: `ok=NaN`/`1`/string
  results never count as healed.
- Standalone unfiltered UTP-042 line in the test-forge tier-1 job
  (collection/execution proven, not testmon-gated).

## Tests

`Forge/tests/test_utp042_declared_files.py`: 11 tests (3 carried
fixture tests, 2 carried manifest/traversal tests, 6 regressions:
secret redaction, hostile subclass + NaN status, path semantics,
manifest overflow, forged report, replace/mutation flip).
Local direct run: 11/11; adversarial probe 13/13. The old head
scores 5/11 on the new suite.

## Five states

implemented YES / tested PARTIAL (local + CI tier-1; not live) /
merged NO / deployed NO / production-verified NO. Paired
verification requested; worker does not merge own PR.

— Muse 002
