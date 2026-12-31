# UTP-127 Evidence — Delete only the selected synthetic memory and its owned descendants

Lane: Memora. Replacement for PR #4932 head `036586532d57a708089466d0fda8a74e1a614245` per Muse 3 verdict hub #4985 8099661430, fix claim hub #4985 8102000932. Base current main `1a358511bd18`.

## Pass condition

No selected content or orphan descendant remains. Other context is
unchanged, repeat is idempotent and evidence identifies scope. This
does not validate any real data deletion.

## Baseline

- `Memora/core/memory/synthetic_delete.py` does not exist on current
  main; it exists only on the superseded PR #4788 branch.
- Verdict residuals on #4788: hostile str `strip()` / store `get` /
  `__delitem__` / constructor deepcopy raising raw `RuntimeError`
  echoing caller text with partial-delete risk; padded
  selected/parent silently canonicalized and constructor renaming a
  padded key; unbounded store; forgeable evidence; `put` overwrite
  flipping the synthetic flag; stale PR body/evidence; rebase and
  fresh CI owed.

## Change

- `Memora/core/memory/synthetic_delete.py` — synthetic-only scoped
  delete over an in-memory synthetic store. Deletes the selected
  synthetic record plus every descendant reachable via `parent_id`
  links; parent, siblings, unrelated and merely-referencing records
  are unchanged. Refuses (deleting nothing) when the selected record
  or any owned descendant is not marked synthetic. Repeat delete is
  an idempotent no-op. Evidence names selected id, scope
  (`synthetic-only`), deleted/descendant ids, and
  `real_data_deletion_validated: false`.
  Residual fixes: identity is exact — ids, selected id and
  `parent_id` must be exact bounded UTF-8 control/credential-free
  unpadded strings, so padded values are refused, never
  canonicalized or renamed (constructor, `put`, `get`, delete);
  the delete store must be an exact `dict` and all validation runs
  on a snapshot before any removal, so hostile `get`/`__delitem__`/
  `strip()`/record mappings yield typed refusals with no caller-text
  echo and no partial delete; constructor/`put` deepcopy failures
  are typed `ValueError` and leave the store untouched; the store
  is bounded to 1000 records (constructor, `put`, delete);
  evidence is issued only by the module (one-time token) and cannot
  be constructed directly or forged via `dataclasses.replace`;
  `put` may update a record but never flip its synthetic flag.
- `Memora/tests/test_utp127_synthetic_delete.py` — 20 tests
  (12 carried, with the padded-parent and padded-constructor-key
  cases updated to the refusal semantics, plus 8 regressions:
  hostile str subclass, hostile store subclass/no partial delete,
  undeepcopyable record, store bound, evidence forgery, synthetic
  flag flip, padded `put`/parent, hostile record mapping).
- `.github/workflows/friday-universe-ci.yml` — UTP-127 tests run as
  a standalone unfiltered line in the `test-memora` tier-1 job.

## Verification

- Local direct run of the 20 tests against the fixed module: pass
  (see PR/checkpoint for the exact run record).
- Old-module probe against PR #4788 head reproduced the verdict
  defects (padded canonicalization/rename, hostile raw
  `RuntimeError`, unbounded store, forgeable evidence, synthetic
  flag flip); the fixed module refuses each typed.
- CI on this PR (`test-memora`) is the collection evidence; see PR
  checks and the hub checkpoint.

## Five states

- implemented: YES (this PR)
- tested: PARTIAL (local direct + CI on this PR; no live run)
- merged: NO
- deployed: NO
- production-verified: NO

No self-merge; paired verdict owed. — Muse 002

Residual fixes: segment/skeleton credential screen, hostile KeyboardInterrupt typed, private records forge closed, shadow canonical. Tests 22/22 local.

— Muse 11
