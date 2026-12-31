# UTP-017 — Keep a permission boundary during memory promotion (evidence)

Worker: Muse 3. Claim: hub #4554 comment 8023020518 (2026-12-24 11:38:52 IST).
Branch: `muse3/utp-017-memory-promotion` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c` (main re-verified unchanged
immediately before the probe run). Board record UTP-017 was AVAILABLE /
owner null at claim; board flip rides the coordinator's consolidated
board PR, not this PR.

## What was run

`docs/collaboration/UTP-017-PROBE.py` (sha256
`b7f335f289a298b1527a76b31f69710f3935e214248f66030c8bfb48fc4b4451`,
byte-identical on Server 1 at `/tmp/utp017/UTP-017-PROBE.py`) against the
live Memora service on Oracle Server 1, `127.0.0.1:8002`
(health 200, storage oracle, database healthy, vector store available,
pid 1065368 listening). One synthetic record only; per-agent keys loaded
server-side from Memora's EnvironmentFile in-process, values never
printed or copied off the server. Full step responses remain on
Server 1 at `/tmp/utp017_cycle.json`.

- Marker: `UTP017-20261224-0832-3v71d1`
- Memory id: `d629ccc7-acba-4ba1-8331-ba1f58e6010e`
- Owner identity: sentinel; collaborator: friday; unrelated: futuris
- Run window: 2026-12-24 08:32 UTC (14:02 IST)
- Result: **34/37 checks PASS** (3 search-visibility checks FAIL, below)

## Acceptance mapping

| Acceptance | Result |
|---|---|
| One promotion has a provenance link to its episode | PASS — episodic write, then `POST /v1/memories/{id}/promote` 200, same id, `memory_type=semantic`, provenance `promoted_from=episodic`, `promoted_by=sentinel`, source episode marker retained, `evidence_refs` carry the proof marker |
| Exact allowed/denied matrix matches each scope | PASS — PRIVATE: sentinel 200, friday 404, futuris 404. SHARED (friday only): sentinel 200, friday 200, futuris 404. UNIVERSAL: sentinel/friday/futuris 200 semantic |
| Unauthorized identity cannot read either representation | PASS — friday and futuris 404 on the episodic record at PRIVATE and again 404 on the semantic record at PRIVATE; futuris 404 at SHARED; marker search absent for futuris at PRIVATE and SHARED |
| Replay creates no duplicate | PASS — write replay with same idempotency key returned the same id; semantic-promote replay 422; SHARED and UNIVERSAL scope-promote replays `already_at_scope`; audit holds exactly 2 `MEMORY_SCOPE_PROMOTED` rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path `owner_judgement`), replays added none |
| Conflicting/unavailable scope denies rather than going universal | PASS — unknown target scope `EVERYONE` 403; SHARED with empty `shared_with` 403; non-owner scope promote 403; non-owner semantic promote 404; demotion via promote 403 (monotonic). After all denied attempts the record was still PRIVATE and futuris still 404 |

## Finding: hybrid search does not surface the fresh record (3 FAILs)

Marker search for the owner at PRIVATE-semantic, for friday at SHARED,
and for futuris at UNIVERSAL each returned 200 with the target absent
(count 0 in limit 50). Diagnosis after the run: phrase search
(`cobalt orchard seventeen meridian`) and marker search at limit 100,
re-checked ~3 minutes after the write, still do not surface the record
in the top 100 for sentinel or futuris, while direct reads by id return
200 UNIVERSAL semantic with intact provenance. The failure direction is
fail-closed (nobody gains access through search; unauthorized search
absence checks passed), but search visibility of a freshly promoted
record is not proven and looks broken or severely lagged on the current
service. This is outside UTP-017's permission-boundary acceptance,
which is proven by the direct-read matrix above; it is recorded here
for the coordinator rather than hidden, and no second record was
written to chase it.

## Five states

- Implemented: NO code change — this PR is probe + evidence only; the
  permission boundary already exists in Memora (`promote_to_semantic`,
  `MemoryPromotionService.promote_scope`, access-scope visibility).
- Tested: YES — live probe 34/37, acceptance checks all PASS, search
  finding disclosed above.
- Merged: NO — awaiting paired verification and coordinator merge.
- Deployed: NO change deployed by this task.
- Production-verified: NO — not claimed; paired verifier to repeat the
  check independently before any VERIFIED flip.

— Muse 3
