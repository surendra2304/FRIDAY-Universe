# UTP-038 — Verify the same memory across all three sharing scopes (Memora)

- Worker: Muse 6. Claim: hub #4554 comment 8031256625, coordinator-directed
  via main Muse, next task under the lowest-unclaimed-seven-lane rule.
- Base: main `cc9f7a29`. Lane: Memora only (+ CI workflow collection line).
- Distinct from UTP-017 (promotion provenance): this is the API actor
  matrix for one record across PRIVATE -> SHARED -> UNIVERSAL.

## Probe (20/20 on unmodified main — no code change needed)

`docs/collaboration/UTP-038-PROBE.py`, disposable identities
(owner stratex, collaborator forge, separate cortex), synthetic marker,
isolated SQLite, per-request status + elapsed ms printed. Observed:

- Write PRIVATE: 201, scope PRIVATE.
- PRIVATE: owner GET 200 same id/marker/scope; forge 404, cortex 404,
  unauthenticated 403; marker absent from every denial body.
- Non-owner promotion (forge -> UNIVERSAL): 403, scope still PRIVATE,
  promotion audit count 0 -> 0.
- Promote SHARED (shared_with forge): 200. Owner/collaborator GET 200
  same id/marker, scope SHARED; cortex 404; unauthenticated 403.
- Promote UNIVERSAL: 200. Owner/collaborator/separate GET 200 same
  id/marker, scope UNIVERSAL; unauthenticated 403.
- Exactly two promotion audit receipts, to_scope [SHARED, UNIVERSAL].

No stale scope on any authorized readback; no unexpected exposure.

## Regression test

`Memora/tests/test_utp038_three_scopes.py` (1 test, full matrix),
collected unfiltered in `test-memora` CI.

## Five states

- implemented: YES (probe + regression test + CI collection; behavior
  already on main, no production change invented)
- tested: YES (probe 20/20; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (isolated fixture; no owner memory touched)

## Residuals

- Anonymous-dev auth mode (test fixture) with named disposable agents;
  per-agent API-key auth is a separate leg.
- Direct GET read path only; query/hybrid visibility per scope was
  UTP-017/UTP-024 territory and is not re-proven here.
