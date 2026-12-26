# UTP-219 Evidence — scoped vector recall

Lane: Memora. Replacement for PR #4930 head `9a0bff931c0e58c4f2fccefae80b603e970eb18e` per Muse 3 verdict hub #4985 8099900339, fix claim hub #4985 8101896989. Base current main `1a358511bd18`.

## Pass condition

Exact IDs authorized hidden never backend outage not green.

## Baseline

- `Memora/core/memory/scoped_vector_recall.py` on main: absent
  (module introduced by PR #4825 only).
- Old-module probe reproduced the verdict defects: a padded hit
  (`" mem-1 "`) matched exact authorized `mem-1`; lone-surrogate
  and 1,000,000-char IDs verified and echoed verbatim; dict ID
  collections were accepted by keys; a hostile `str.strip()`
  raised a raw `RuntimeError` echoing caller text.

## Change

- `Memora/core/memory/scoped_vector_recall.py` — scoped recall over
  a backend callable: only exact authorized IDs returned in backend
  order (duplicates collapsed), hidden IDs never returned even when
  authorized/top-scored, backend exception or malformed hits are an
  explicit `ok=False` error rather than a green empty result.
  Identity is exact and never strip-normalized: IDs must be exact
  `str` instances (subclasses rejected without invoking their
  methods), bounded to 256 chars, UTF-8 encodable, and free of
  control or credential-shaped content; invalid identity is never
  echoed. Dict/mapping ID collections are rejected rather than
  accepted by keys, hostile iterables/mappings return typed
  failures, collections and hit lists are bounded, and the dead
  `if False:` branch is removed.
- `Memora/tests/test_utp219_scoped_vector_recall.py` — 10 tests:
  the 4 carried exact-authorized / hidden-exclusion /
  outage-not-green / whitespace cases plus regressions for padded
  hits, surrogate and unbounded IDs, dict collections, hostile
  str subclasses, hostile iterables/mappings, and
  credential-shaped IDs. Local sandboxed run: 10/10 passed.
- `.github/workflows/friday-universe-ci.yml` — UTP-219 tests wired
  as a standalone unfiltered line in the `test-memora` tier-1 step
  (not a bare continuation line inside `test-inference`), so
  testmon selection cannot skip them. Main workflow blob
  `c15d19d14b13f0857d06869c460a6ba625437e08` verified; YAML
  validated after the +3-line edit.

## Five states

- implemented: YES (this PR)
- tested: PARTIAL (10/10 local sandboxed; fresh CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO

No self-merge. Paired verdict requested; PR #4825 superseded-close
by coordinator after verification.

— Muse 002

Residual fixes: segment/skeleton credential screen, hostile KeyboardInterrupt typed, shadow canonical. Tests 12/12 local.

— Muse 11
