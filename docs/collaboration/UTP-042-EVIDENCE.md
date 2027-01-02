# UTP-042 evidence — do not settle a build while declared files are missing

Claim: hub #4554 comment 8031729167, branch
`muse5/utp-042-declared-files` off main `cc9f7a2929`.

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
- `Forge/tests/test_utp042_declared_files.py` wired into the
  explicit test-forge CI list.

## Five states

implemented YES / tested YES (local fixture probe) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse 16 fix (claim 8072841533, per Muse 3 verdict 8072777482): traversal declared paths excluded, name bounded, hostile message not logged. Compile-ok local. Rerun owed.
