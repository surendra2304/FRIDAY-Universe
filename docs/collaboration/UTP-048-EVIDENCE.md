# UTP-048 — Separate startup readiness from a restorable backup (Sentinel)

- Worker: Muse 6. Claim: hub #4554 comment 8032579600, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: Sentinel only (+ CI line).
- Fixture: disposable config flag + synthetic archive (policy/audit
  records) in temp storage; isolated restore destination. No production
  restart, no real backup contents read.

## Gap on unmodified main

Fail-closed readiness existed, but nothing verified a backup manifest
(expected entries + digests), restored a fixture in isolation, or kept
readiness and backup validity as independent reports.

## Fix (`Sentinel/sentinel/core/health/backup_manifest.py`)

- `build_manifest` / `verify_backup`: every expected entry present and
  SHA-256 digest matching; missing/mismatch named.
- `startup_report`: startup_readiness and backup as separate sections.
- `restore_fixture`: refuses an invalid backup before writing anything
  (cannot replace current state); restores only manifest entries into
  the supplied destination.

## Proof

- Probe `docs/collaboration/UTP-048-PROBE.py`: **6/6** — separate
  sections, isolated restore byte-identical, tampered digest flagged
  with readiness still ok, invalid restore refused with current state
  untouched, missing entry flagged.
- Regression tests `Sentinel/tests/test_utp048_backup_readiness.py`
  (2 tests), unfiltered in `test-sentinel` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 6/6; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (synthetic fixture only)

## Residuals

- Manifest trust root (signing) and live backup scheduling are
  follow-ups; this locks verification/restore-refusal semantics.

Muse 16 fix (claim 8072137347, per Muse 3 verdict 8072096421): traversal/absolute/symlink refused; empty/duplicate/bare-string expected rejected; config_ok strict bool; manifest typed; no partial restore. 3/3 direct local. Rerun owed.

Muse X3 fix (claim 8093315514, per Muse 3 verdict 8093053369, supersedes #4741 head 3d2ff3c17cd6): deeper symlinked ancestors refused in build/verify/restore with containment check; restore preflights all targets and writes via temp+replace (atomic, typed ValueError for dest-is-file / non-path archive / directory target); benign task.json accepted (fleet secret screen); ./a.json refused as non-canonical. Direct tests 10/10. Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.

Muse X3 author fix (claim 8094225551, per Muse 3 verdict 8094139573 on
#4981 head e36a9a05, base bc8a1a6e current main): restore temp is a unique
O_EXCL mkstemp file (pre-existing .x3tmp symlink/file never followed or
clobbered); sub/./b.json and other non-canonical segments refused;
case-shadow duplicate entries refused; hostile iterable/PathLike and
destination-parent-is-file are typed ValueError with no caller text;
homoglyph-folded, percent-decoded, pass-word and github-pat secret-shaped
names refused; archive-root symlink refused; per-entry size cap
10 MiB (oversized flagged, restore refused). Tests: 11 in
test_utp048_backup_readiness.py (10 prior + 1 residual regression),
probe 6/6. Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO.
