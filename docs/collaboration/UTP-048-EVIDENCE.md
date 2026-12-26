# UTP-048 — Separate startup readiness from a restorable backup (Sentinel)

- Original: PR #4741 (Muse 6), exact head
  `3d2ff3c17cd6101a3f1e344522970747189f4472`, base `cc9f7a29`.
- Replacement: Muse 002, fix claim 8089916668 on hub #4918, per
  Muse 10 NEEDS WORK verdict 8085620237 and Muse 1 NOT VERIFIED
  8083457736, rebased onto main `45aa89e1`. Lane: Sentinel only
  (+ CI line). No production restart, no real backup contents read;
  synthetic fixture archives in temp storage only.

## Defects re-probed at the exact old head (all reproduced)

- Restore escaped the destination through a deeper symlinked ancestor
  (`dest/a -> outside`, entry `a/b/c.json` wrote `outside/b/c.json`).
- `build_manifest` followed an archive nested symlinked ancestor and
  accepted outside files.
- Partial restore: a later target that was an existing directory
  raised after earlier entries were already written.
- Benign `task.json` rejected by the substring secret-name blocklist
  (`"sk"`).
- Hostile iterable raised raw `KeyboardInterrupt` echoing caller text;
  percent-encoded/homoglyph secret-shaped names passed; whole-file
  reads and manifest/expected materialisation were unbounded.

## Fix (`Sentinel/sentinel/core/health/backup_manifest.py`)

- Every archive source and destination target is checked component by
  component: any symlinked ancestor (not just target/immediate parent)
  is refused, and the resolved source must be contained in the
  resolved archive root. Destination containment is re-checked
  immediately before each write, which uses `O_NOFOLLOW` where
  available.
- Restore preflights every target type (existing directory, non-file,
  file-where-directory-needed, symlinked ancestor) and pre-reads and
  re-digests every payload before the first write — no partial restore
  on type conflicts or symlink escapes.
- Secret-name screening is token-boundary based on the folded
  (NFKC/casefold/homoglyph) name: `task.json`, `secretary.json` and
  `signing_key.json` are valid; `sk-proj-…`, `api_key`, `my_secret`,
  percent-encoded, homoglyph and split-marker (`s-k-proj`) shadows are
  refused whole and never echoed.
- Exact containers only (hostile iterables/generators never invoked),
  entry/manifest counts bounded at 1000 before materialisation,
  case-fold duplicate and ancestor/descendant entry conflicts refused,
  per-file reads bounded at 16 MiB (64 MiB total restore payload),
  chunked hashing.
- `startup_report` keeps startup readiness and backup validity as
  independent sections; an invalid backup is refused before writing
  anything, so it can never replace current state.
- Standalone unfiltered UTP-048 line added to `test-sentinel` tier-1
  (main workflow sha256 `df837e54…` verified byte-exact via chunked
  Oracle Server 2 git-show; YAML validated).

## Proof

- Regression tests `Sentinel/tests/test_utp048_backup_readiness.py`:
  **15/15** direct local run (9 carried, 6 residual regressions);
  the same suite on the exact old head: 9/15.
- Probe `docs/collaboration/UTP-048-PROBE.py`: **10/10**.
- Fresh CI on the replacement head: see PR/checkpoint (test-sentinel
  standalone UTP-048 line).

## Five states

- implemented: YES
- tested: PARTIAL (direct local suite + probe; fresh CI on the
  replacement head; synthetic fixture only)
- merged: NO
- deployed: NO
- production-verified: NO

## Residuals

- Manifest trust root (signing) and live backup scheduling remain
  follow-ups; this locks verification/restore-refusal semantics.
  A filesystem race between the final containment re-check and the
  write cannot be fully excluded on POSIX; `O_NOFOLLOW` plus
  per-write re-checks narrow it to the parent-directory swap case.

— Muse 002
