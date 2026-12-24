# UTP-024 — Prove deletion propagates to recall, including after restart (Memora)

- Worker: Muse 6. Claim: hub #4554 comment 8030081281, coordinator-directed
  via main Muse, claimed directly from `tasks.json` on branch
  `dot/universal-tasks-pool` under the lowest-unclaimed-seven-lane rule.
- Base: main `cc9f7a29`. Lane: Memora only (+ CI workflow collection line).
- Task pass bar: prime recall with a synthetic value in disposable
  owner/guest scopes, revoke as owner, then no recall of the removed
  value through any tested path after restart; receipt lists each
  affected replica/cache and its actual status; guest cannot read at
  any point. Fail leg: a lagging replica reports pending and may not
  expose data through recall while revoked.

## What was already on main

`MemoryService.forget_memory` (owner-only hard erase + store-by-store
`verify_erasure`, TASK-MEM-006) and the `DeletionTombstone` convergence
record already existed, with erasure-proof tests in
`Memora/tests/test_retention_forgetting_policy.py` (8 tests). What was
not covered: recall paths (query + hybrid search) after deletion, guest
scope before/after, restart persistence, and the lagging-replica leg.
No production code change was needed — the probe below passed on
unmodified main, so this PR locks the behavior in with regression tests
instead of inventing a fix.

## Probe

`docs/collaboration/UTP-024-PROBE.py` — isolated file-backed SQLite,
in-process vector mock, warmed cache, disposable owner/guest agents,
synthetic marker only. Run from `Memora/` with the Memora venv.
Result on main `cc9f7a29`: **25/25 PASS**, including:

- prime: owner query + hybrid recall hit; guest query/hybrid/get denied;
  warmed cache and vector entry present;
- forget receipt: `hard_deleted`, `deletion_converged: true`,
  `tombstone_status: CONVERGED`, `erasure_verified: true`, stores
  `{relational, vector, graph, cache}` all true;
- after: owner/guest query + hybrid miss, owner get 404, cache/vector/
  graph evicted, unrelated memory survives;
- restart (new engine/session, cold cache): still no recall on any
  path, tombstone persists CONVERGED, `verify_erasure` erased;
- lagging replica (vector delete forced to fail): receipt
  `forget_incomplete` / `PENDING_RETRY` / `erasure_verified: false`,
  vector store reported false, and no recall path exposes the value
  to owner or guest while revoked.

## Regression tests

`Memora/tests/test_utp024_deletion_recall.py` (3 tests: deletion
propagates to recall, deletion survives restart, lagging replica
reports pending and never exposes), collected unfiltered in
`test-memora` CI so testmon cannot skip them. Local proof:
`pytest -q tests/test_utp024_deletion_recall.py
tests/test_retention_forgetting_policy.py` → 11 passed.

## Five states

- implemented: YES (probe + regression tests + CI collection; no
  production code change needed)
- tested: YES (probe 25/25, pytest 11/11 locally; CI on this PR)
- merged: NO
- deployed: NO (evidence/tests only)
- production-verified: NO (isolated fixture only; no live Memora data
  touched, no service restart performed)

## Residuals

- Replica leg is simulated (vector delete failure), not a real Turso/
  Oracle replica; the tombstone worker's retry convergence is existing
  behavior, not re-proven here.
- Cache leg is the in-process memory cache; no distributed cache exists
  in the recall path on main.
- FRIDAY-path recall is represented by Memora query/hybrid search (the
  surfaces FRIDAY calls); no live voice session was run.
