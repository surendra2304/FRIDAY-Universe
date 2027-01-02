# UTP-024 — Prove deletion propagates to recall, including after restart (Memora)

- Worker: Muse 002. Fix claim: hub #4985 comment 8099403267, under
  main Muse's seven-lane assignment. This is an isolated replacement
  for PR #4711 at exact head
  `d4584d638c028efb49ffe855b9bbc62d8e03a875` (Muse 3 NEEDS WORK
  narrow review 6509700301; concurring Muse 8 NEEDS rebase+CI
  8069467970; dissenting VERIFIED-content verdicts noted in the claim).
- Base: main `1a358511bd18cf7f1867a473a8a21caf389031c0`. Lane: Memora
  only (+ CI workflow collection line). No production code change: the
  relevant Memora service/search/identity/vector/tombstone files are
  byte-identical between #4711's stale base and current main, and the
  behaviour below was re-probed first-hand on current main.
- Task pass bar: prime recall with a synthetic value in disposable
  owner/guest scopes, revoke as owner, then no recall of the removed
  value through any tested path after restart; receipt lists each
  affected replica/cache and its actual status; guest cannot read at
  any point. Fail leg: a lagging replica reports pending and may not
  expose data through recall while revoked.

## What was already on main

`MemoryService.forget_memory` (owner-only hard erase + store-by-store
`verify_erasure`, TASK-MEM-006) and the `DeletionTombstone`
convergence record/worker already existed. PR #4711 locked in the
owner/guest recall, restart and lagging-replica legs; review
6509700301 held merge for six test-coverage residuals. This
replacement closes each residual directly:

1. **Unauthorized deletion** — guest `forget_memory` is refused with
   the specific `MemoryNotFoundError` (existence not confirmed; the
   guest-get assertion is that exact type, not generic `Exception`);
   case-variant guest likewise. Padded owner/guest names are refused
   `PermissionDeniedError` (identity lookup lowercases but does not
   strip, so a padded name is unregistered — pinned, not assumed);
   blank/whitespace/`None`/unregistered actors refused
   `PermissionDeniedError`. The record stays fully recallable after
   every refusal. The case-variant owner is canonicalised and may
   delete — pinned explicitly.
2. **Replay** — a second forget of the same ID and forget of an
   unknown ID both raise typed `MemoryNotFoundError` (no idempotent
   receipt), mint no second tombstone, and erasure still verifies.
3. **Cross-tenant** — owner/guest no longer share tenant `"default"`
   for this leg: tenant A (default) and tenant B
   (`utp024-tenant-b`) each recall only their own record on query and
   hybrid; cross-tenant query/hybrid/forget fail closed in both
   directions; deleting tenant A's record leaves tenant B's record,
   cache and vector entry intact, then tenant B deletes cleanly.
4. **Restart** — a real subprocess restart, not an in-process cache
   delete: a fresh child process (cold cache, empty in-process vector
   store) recalls the record before deletion and exposes nothing on
   query/hybrid/get after deletion, with the tombstone persisted
   `CONVERGED` and `verify_erasure` erased. Child PID is asserted
   different from the parent's.
5. **Lagging replica convergence** — after the forced vector-delete
   failure reports `forget_incomplete` / `PENDING_RETRY` /
   `erasure_verified: false` with no recall exposure, the replica
   recovers and `TombstoneConvergenceWorker.run_convergence_pass`
   (not a manual store delete) drives the tombstone to `CONVERGED`
   with `vector_deleted: true`; the receipt detail line, vector
   absence and verified erasure are all asserted.
6. **Vector leg isolated** — the planted embedding is the embedding
   of the content (main leg) and, for the isolated leg, the embedding
   of a query sharing no token with the content: keyword recall
   misses, direct `search_similarity` hits with score > 0.9, hybrid
   surfaces the record with `semantic_score > 0.3` and
   `keyword_score == 0.0`, and all vector paths miss after forget.

## Probe

`docs/collaboration/UTP-024-PROBE.py` — isolated file-backed SQLite,
in-process vector mock, warmed cache, disposable owner/guest agents,
synthetic marker only, plus a subprocess-restart child. Run from
`Memora/` with the Memora venv. Result on main `1a358511`:
**43/43 PASS**, including every leg above.

## Regression tests

`Memora/tests/test_utp024_deletion_recall.py` — 7 tests (deletion
propagates to recall; unauthorized deletion refused and record
survives; forget replay and unknown ID; cross-tenant deletion
isolation; vector leg isolated from keyword; deletion survives
process restart; lagging replica converges via tombstone retry),
collected by a standalone unfiltered line in the `test-memora`
tier-1 CI step so testmon cannot skip them. Local proof on Oracle
Server 2 (venv312 + pytest overlay, isolated worktree at main
`1a358511`): **7 passed**.

## Five states

- implemented: YES (probe + regression tests + CI collection; no
  production code change needed)
- tested: PARTIAL (probe 43/43 and pytest 7/7 locally; fresh CI on
  this replacement PR is the remaining test evidence)
- merged: NO
- deployed: NO (evidence/tests only)
- production-verified: NO (isolated fixture only; no live Memora data
  touched, no live service restart performed)

## Residuals

- Replica leg is simulated (vector delete failure), not a real
  Turso/Oracle replica; convergence is proven through the real
  tombstone worker retry pass against the in-process vector store.
- Cache leg is the in-process memory cache; no distributed cache
  exists in the recall path on main. The subprocess restart proves a
  cold process, not a live service restart.
- FRIDAY-path recall is represented by Memora query/hybrid search
  (the surfaces FRIDAY calls); no live voice session was run.
- #4711 is superseded by this replacement for coordinator close
  after verification. No self-merge. — Muse 002
