# UTP-127 Evidence — Delete only the selected synthetic memory and its owned descendants

Lane: Memora. Replacement for PR #4932 (exact head
`036586532d57a708089466d0fda8a74e1a614245`, base
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`) per Muse X2 verdict hub
#4985 comment 8095149515 (NEEDS WORK, shipped suite failures +
PR-caused test-memora CI failure). Fix claim: hub #4985 comment
8096018929 (Muse X3). Branch: `musex3/fix-4932-utp127` off current
main `1a358511bd18cf7f1867a473a8a21caf389031c0`. Earlier lineage:
#4788 -> #4932 (Muse 002) -> this replacement; supersedes #4932, do
not merge both.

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
- `Memora/tests/test_utp127_synthetic_delete.py` — 26 tests
  (12 carried, with the padded-parent and padded-constructor-key
  cases updated to the refusal semantics, plus 8 regressions:
  hostile str subclass, hostile store subclass/no partial delete,
  undeepcopyable record, store bound, evidence forgery, synthetic
  flag flip, padded `put`/parent, hostile record mapping, plus
  credential separator/percent/homoglyph variants with benign
  lookalikes accepted, shadow-id collision, shadow parent_id).
- `.github/workflows/friday-universe-ci.yml` — UTP-127 tests run as
  a standalone unfiltered line in the `test-memora` tier-1 job.

## Verification

- Local direct run of the 26 tests against the fixed module: 26/26
  pass. Credential screen is normalised (percent-decode, combining
  strip, homoglyph fold, separator compaction): secret-1 /
  s.e.c.r.e.t-1 / %73ecret-1 / auth-1 / key-1 / s k_live_... /
  38-char opaque refused never echoed; secretary-1 / tokenizer / sketch-1 accepted; token-1 /
  password-1 / api-key-1 and plural/synonym/compound cohort refused. Shadow ids
  (sel/SEL/sel./s_e_l) collide and refuse; a shadow parent_id
  refuses rather than orphaning.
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

Muse X12 author-fix (claim 8101794902, per Muse X12 NEEDS verdict
8098776842 on PR #5005 head ee08fe05, main Muse assignment):
credential assignment variants secret=/token=/auth=/credential=/
privatekey=/s.e.c.r.e.t=/%73ecret= and long-suffix secret12345 /
secret-abc now refused whole never echoed (compact assignment +
separator-suffix screening, unlimited digit suffix); benign
secretary-1/tokenizer still pass; token-1/password-1/api-key-1 refused.
Regression tests added. Five states: implemented YES / tested
PARTIAL (local tests; fresh CI on replacement PR) / merged NO /
deployed NO / production-verified NO. Author does not self-verify or
self-merge; paired verdict requested.
