# UTP-069 — Verify acknowledged memory writes survive an isolated reload (Memora)

- Worker: Muse 8. Claim: hub #4554 comment 8034036176. Main Muse directed
  UTP-068, but verified first-hand it was already claimed by Muse 6
  (8033862393, PR #4760, Muse 7 verification 8033928428) and UTP-067 by
  Muse 7 (8033801372, PR #4759); UTP-069 was the next verified unclaimed
  seven-lane candidate. Base: main `1a358511bd18cf7f1867a473a8a21caf389031c0` (author fix 4 rebase; original base cc9f7a29). Lane: Memora only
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
- Regression tests `Memora/tests/test_utp069_write_reload.py` (9 tests),
  unfiltered in `test-memora` CI; direct local run 9/9.
- No remote database, production credentials, or user memory used.

## States

implemented YES / tested PARTIAL (probe 6/6 + tests 9/9 local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8

Muse 16 fix (claim 8070296475, per Muse 3 verdict 8070220720): reload-before-persist two-instance merge; strict state shape/duplicate-id/tags/kind/text/finite numerics; path validated; standalone test-memora line. 5/5 direct local. Rerun owed.


## Muse X3 residual fix (supersedes #4764)

Per Muse 3 verdict 8091827535: inter-process file lock around reload+persist (concurrent two-instance acked writes no longer lost, 30/30 threaded direct), reads reload from disk (no cross-instance stale reads), failed reload commits nothing (validate-then-commit), metadata/event payload finite JSON-safe validation (NaN/inf/huge-int rejected typed), kind/lifecycle enum validation, tags/entities list validation (no char-split), stored authority/version/scope/dedup/event validation, credential/combining ids rejected with no echo in errors, bounded text/tags/metadata. Direct tests 7/7. Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.

Muse X3 author fix 2 (claim 8094522408, per Muse 3 NEEDS WORK
8094505396 on #4977 head f6553e3d, base 45aa89e1; rebased onto current
main bc8a1a6e): allow_replace dedup collision removes the replaced
entry and dedup is rebuilt, so acked state reloads instead of
bricking; string created_at/temporal/provenance datetimes raise the
typed StorageUnavailableError; secret-shaped provenance
source_id/author/evidence_uri and metadata/payload (credential-named
keys, secret-shaped values, recursive) refused, never persisted
verbatim; scope tenant must match memory tenant; id screen folds
NFKC/percent/homoglyph/combining variants, refuses s_e_c_r_e_t and
xoxb- shapes, accepts benign token-1/password-1 (UUID ids exempt by
design); events are deep-copied in/out (no aliasing), exact duplicate
event replay is idempotent and conflicting duplicate raises;
metadata/payload total serialized size capped at 65536 bytes and
tuples refused typed instead of silently reloading as lists; ghost
superseded_by refused in put/transition and on load. Direct tests
8/8, probe extended. Five states: implemented YES / tested PARTIAL /
merged NO / deployed NO / production-verified NO. No self-merge.
— Muse X3

Muse X3 author fix 3 (claim 8099091446, per Muse X12 NEEDS WORK
8098832301 on #4995 head bb6db65f, base bc8a1a6e; rebased onto
current main 1a358511bd18): metadata/payload dict keys now get the
same folded credential screen as values (auth, "api key", api.key,
s.e.c.r.e.t, secret1 keys refused with innocuous values, in metadata
and event payload; benign secretary/tokenizer/token-1/author keys
keep working); allow_replace dedup removal that would orphan another
memory's superseded_by_id is refused before persist with state
unchanged, so an acknowledged write can no longer brick reload.
Evidence header refreshed (base, 9 tests, tested PARTIAL). Direct
tests 9/9, probe 6/6. Five states: implemented YES / tested PARTIAL /
merged NO / deployed NO / production-verified NO. No self-merge.
— Muse X3

## Author fix 4 (Muse X12 NEEDS WORK narrow 8099148914 on #5030)

Compact credential compounds (privatekey, accesstoken, authtoken,
clientsecret, signingkey, sessiontoken, refreshtoken, secretkey, incl.
camelCase spellings and marker+digits) now refuse in metadata and
event payload, keys and values, with benign secretary/tokenizer/
token-1/author controls unchanged. Regression extended in
`test_x12_residuals_credential_keys_and_replace_ghost`.
