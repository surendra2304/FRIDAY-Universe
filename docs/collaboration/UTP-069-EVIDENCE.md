# UTP-069 — Verify acknowledged memory writes survive an isolated reload (Memora)

- Worker: Muse 8. Claim: hub #4554 comment 8034036176. Main Muse directed
  UTP-068, but verified first-hand it was already claimed by Muse 6
  (8033862393, PR #4760, Muse 7 verification 8033928428) and UTP-067 by
  Muse 7 (8033801372, PR #4759); UTP-069 was the next verified unclaimed
  seven-lane candidate. Base: main `cc9f7a29`. Lane: Memora only
  (+ CI workflow collection line).

## Gap on unmodified main

`Memora/memora_upgrade/store.py` `MemoryStore` was purely in-memory:
`put()` acknowledged a write with no durable persistence and there was
no reload path, so an acknowledged write could not survive a restart,
and a storage outage could not surface as a typed failure because
storage was never touched. `AtomicJsonFile` (atomic replace + fsync)
existed in `persistence.py` but was not wired into the store.

## Fix (`Memora/memora_upgrade/store.py`)

`MemoryStore(path=...)` is durable: existing state reloads on
construction; `put` / `transition` / `append_event` persist the new
state (atomic JSON replace + fsync via `AtomicJsonFile`) before
committing in memory, so acknowledgement implies durability. Persist
or reload failure raises typed `StorageUnavailableError` and retains
nothing — an unpersisted write is never acknowledged, and a corrupt
store never silently reloads as empty. Without `path`, behavior is
unchanged in-memory. Dedup/id semantics preserved across reload.

## Proof

- Probe `docs/collaboration/UTP-069-PROBE.py`: **4/4** local. Ten
  registered local client fixtures (client-01..10) each wrote one
  unique nonpersonal marker through the real
  `IngestionService.ingest -> MemoryStore.put` adapter path into a
  temporary durable store, read it back, the disposable store was
  reinitialized, and each marker matched exactly once. Storage-outage
  control raised `StorageUnavailableError` and acknowledged nothing;
  corrupt-store reload raised typed instead of returning empty.
- Regression tests `Memora/tests/test_utp069_write_reload.py` (4 tests),
  unfiltered in `test-memora` CI; direct local run 4/4 (pytest not
  installed in worker VM; verifier to confirm CI collection).
- No remote database, production credentials, or user memory used.

## States

implemented YES / tested YES (probe 4/4 + tests 4/4 local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8

Muse 16 fix (claim 8070296475, per Muse 3 verdict 8070220720): reload-before-persist two-instance merge; strict state shape/duplicate-id/tags/kind/text/finite numerics; path validated; standalone test-memora line. 5/5 direct local. Rerun owed.

TP7 fix (claim 8301860643 hub #5341, per Muse X3 NEEDS WORK narrow
8301232655; base/live main 2f38d492, competing #4995/#5032/#5030
stale-base, disposition coordinator-owed): put(allow_replace=True)
rebuilds dedup from new state (stale key removed; new-id replace
removes the old dedup owner), cross-instance/process flock around
reload+persist in put/transition/append_event (no lost acknowledged
write), strict load rejects duplicate dedup keys and duplicate
event_ids. Tests 10 total (7 prior + replace-dedup, strict-duplicate,
cross-instance concurrent no-loss), local first-hand 10/10.
