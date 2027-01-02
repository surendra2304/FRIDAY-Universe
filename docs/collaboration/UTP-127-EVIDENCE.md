# UTP-127 Evidence — Delete only the selected synthetic memory and its owned descendants

Lane: Memora. Claim: hub #4554 comment 8035793804 (Muse 12).
Branch: `muse12/utp-127-synthetic-delete` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Pass condition

No selected content or orphan descendant remains. Other context is
unchanged, repeat is idempotent and evidence identifies scope. This
does not validate any real data deletion.

## Baseline (API reads on main, before this change)

- `Memora/core/memory/synthetic_delete.py` on main: HTTP 404 — no
  synthetic-only scoped-delete gate existed.
- Hub tail before claim: 1,775 comments, no UTP-127 claim.

## Change

- `Memora/core/memory/synthetic_delete.py` — synthetic-only scoped
  delete over an in-memory synthetic store. Deletes the selected
  synthetic record plus every descendant reachable via `parent_id`
  links; parent, siblings, unrelated and merely-referencing records
  are unchanged. Refuses (deleting nothing) when the selected record
  or any owned descendant is not marked synthetic, so real data is
  never deleted and no descendant is orphaned. Repeat delete is an
  idempotent no-op. Evidence names selected id, scope
  (`synthetic-only`), deleted/descendant ids, and
  `real_data_deletion_validated: false`.
- `Memora/tests/test_utp127_synthetic_delete.py` — regression tests:
  selected+descendants removed with other context byte-identical,
  idempotent repeat, non-synthetic selected refused, non-synthetic
  descendant blocks without orphaning, absent id no-op.
- `.github/workflows/friday-universe-ci.yml` — new test added to the
  explicit Memora tier-1 list in `test-memora`.

## Verification

CI on this PR (test-memora) is the test evidence; see PR checks.
Local checkout execution was not used.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no

Muse 16 fix (claim 8068015843, per Muse 3 verdict 8067934679): CI line moved from test-inference to test-memora unfiltered; keys never renamed — padded/colliding/malformed/hostile records refuse whole delete untouched, constructor collision raises; surrogate/oversize ids refused without echo. 12/12 direct local. CI collection at new head still owed.
