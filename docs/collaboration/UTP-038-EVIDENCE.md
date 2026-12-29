# UTP-038 — Verify the same memory across all three sharing scopes (Memora)

- Replacement for PR #4723 (Muse 6) after Muse 3 NEEDS WORK formal
  review 6504848546 at exact head
  `65942ef94ac13391abe0b9e6d2255ad5f923166f` (concurring Muse 20
  8056155772, Muse 8 8069368254). Fix claim 8095161190 on hub #4985,
  Muse 002, under main Muse's standing scan assignment.
- Base: main `1a358511bd18cf7f1867a473a8a21caf389031c0`. Lane: Memora
  only (+ CI workflow collection line). Zero board hunks.
- Distinct from UTP-017 (promotion provenance): this is the API actor
  matrix for one record across PRIVATE -> SHARED -> UNIVERSAL, plus the
  `shared_with` validation the verdict required.

## Re-probe at exact old head (defects reproduced)

Disposable identities, synthetic marker, isolated SQLite, old head
worktree:

- Service `shared_with="forge"` (bare string) was accepted and
  char-iterated into recipients `['e', 'f', 'g', 'o', 'r']`; scope read
  SHARED while forge got 404. The API schema already refused a bare
  string with 422.
- Unknown recipient `["foreg"]` was accepted via service and API
  (200): scope SHARED, membership `['foreg']`, forge 404 — a typo
  silently shares with nobody real.
- Non-string entries (`123`, `{"x": 1}`) raised raw `AttributeError`
  from `normalize_agent_name`; empty entries fell through to the
  generic no-recipient refusal.
- Duplicate/self/case recipients were filtered correctly but untested;
  actor case/padded variants, unknown actor, and padded/lower
  `target_scope` behaved correctly but untested; demotion via
  `promote_scope` was refused (403, monotonic) and `revert_scope`
  demoted one rung, both untested here; query/search visibility per
  scope was unproven (GET only).

## Fix

`Memora/core/memory/promotion.py`:

- `_validated_shared_targets`: `shared_with` must be a list/tuple of
  agent-name strings (bare string/bytes/other types refused whole with
  `PromotionPermissionError`, never char-iterated); non-string or
  empty entries refused typed; at most 256 recipients; every named
  recipient must resolve to a registered agent in the record's tenant
  (unknown/typo refused, no scope change, no audit row); duplicates
  and the owner itself are filtered; `*` keeps its documented
  share-with-every-agent meaning.
- `_resolve_actor` canonicalises the actor name (strip + lower) before
  resolution, so case/padded spellings are one actor in promote and
  revert, never a shadow identity; unknown actors still refused.

No other production behaviour changed: promotion stays monotonic and
idempotent, revert stays one-rung with `already_reverted` idempotence.

## Regression tests

`Memora/tests/test_utp038_three_scopes.py` (11 tests), collected
unfiltered in `test-memora` tier-1:

1. Full GET actor matrix PRIVATE -> SHARED -> UNIVERSAL on one record,
   non-owner promotion 403 with no scope change/receipt, exactly two
   promotion receipts [SHARED, UNIVERSAL].
2. Bare-string `shared_with` refused whole (service typed + API 422),
   no scope/membership/audit change.
3. Unknown recipient refused (service + API 403), including mixed
   valid+unknown with no partial grant.
4. Duplicate/self/case/padded recipients filtered to the real set.
5. Non-string/empty entries typed refusal, no state change.
6. Actor case/padded variants are one actor (read + promote);
   unknown actor read denied without marker, promotion 404.
7. Unknown `target_scope` refused.
8. Demotion via promote refused at SHARED and UNIVERSAL (monotonic).
9. Revert UNIVERSAL -> SHARED visibility (cortex loses access, forge
   keeps it); second revert `already_reverted` no-op, one demotion
   receipt.
10. Revert SHARED -> PRIVATE visibility, membership revoked.
11. Query (`POST /v1/memories/query`) and hybrid search
    (`GET /v1/memories/search`) visibility per scope: only allowed
    actors see the record id/marker at PRIVATE, SHARED, UNIVERSAL.

Local isolated run (Oracle Server 2, venv312 + pytest overlay):
11 passed; combined with neighbouring promotion suites
MEM-013/MEM-015/MEM-016: 46 passed.

## Probe

`docs/collaboration/UTP-038-PROBE.py` (run from `Memora/` with
`PYTHONPATH=.`): 45/45 PASS on the replacement — three-scope matrix,
shared_with validation, actor variants, demotion/revert, and
query/search visibility, per-request status + elapsed ms printed.

## Five states

- implemented: YES (validation fix + regression tests + probe + CI
  collection on current main)
- tested: PARTIAL (isolated local suites + probe; fresh CI on this
  replacement head — see checkpoint; no live deployment)
- merged: NO
- deployed: NO
- production-verified: NO (isolated fixture; no owner memory touched)

## Residuals

- Anonymous-dev auth mode (test fixture) with named disposable agents;
  per-agent API-key auth is a separate leg.
- Revert demotes exactly one rung per latest promotion and is
  idempotent thereafter (`already_reverted`); UNIVERSAL -> PRIVATE in
  one call is not a supported operation and is not claimed here.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095606778): exact list/tuple/str types in shared_with validation, hostile subclass typed. Helper probe PASS local, API tests CI. Replacement for #5001 head 2b5e520a68803ab963a683b3f3695de9fe17d174, claim hub #5137 8106996342, base main c704d80aea99.

— Muse 11
