# TASK-MEM-CANON-03: Prove automatic learning promotion without fabricated or lost lessons — live evidence

- **Claim:** hub #3204 comment 7387913703 (2026-12-03 ~23:47 IST), branch
  `muse17/task-mem-canon-03-learning-promotion`.
- **Live leg executed:** 2026-12-04 ~01:15–01:17 IST (probe PID 2201874 on Oracle
  Server 1; marker `MEMCANON03-20261203-1945-fjfu09`, 19:45 UTC).
  Cleanup (hard-delete) ~01:20 IST. This file + probe shipped after.
- **Service:** Memora on Oracle Server 1, `127.0.0.1:8002`. Pre-flight and
  post-flight identical: `Memora.service` active, MainPID **2058994**,
  NRestarts 0, boot 2026-12-03 20:22:16 IST; `/health` 200, all capabilities
  ok (Oracle backend, oracle_23ai_native_vector). Deployed checkout HEAD
  `440c4db8` (2026-12-03 23:54:57 IST). No restart during the leg.
- **Verdict: COMPLETE — all three acceptance criteria met with live evidence.**
  Probe checks **75/76 pass**; the single FAIL is a withdrawn check-design
  error (see §6), not a service finding.

## Mechanism (verified first-hand from the deployed code, not assumed)

`core/memory/promotion.py` on Server 1 (deployed checkout):

- Auto-promotion (C): `POST /v1/promotion/need` records cross-agent need as an
  audit row; `POST /v1/promotion/sweep` (Memora service identity only) runs
  one pass. Thresholds (30-day window): PRIVATE → SHARED needs ≥ 2 distinct
  non-owner agents and ≥ 3 needs total; SHARED → UNIVERSAL needs ≥ 4
  distinct, ≥ 8 total, and ≥ 2 needers outside the SHARED allow-list. One
  rung per memory per sweep. Owner's own needs are ignored
  (`owner_need_ignored`).
- Failed-experiment lessons (provenance `failed_experiment: true`, or
  `experiment_outcome` failed/failure, or `lesson_type: failed_experiment`):
  a UNIVERSAL step creates a separate UNIVERSAL copy and leaves the original
  in place (`promoted_dual_copy`); the copy is re-signed under its own id and
  its embedding upserted (TASK-MEM-021), so search finds it.
- Sweep candidate filter: scope != UNIVERSAL, lifecycle ACTIVE / VERIFIED /
  CANDIDATE. Promotion is audited (`MEMORY_SCOPE_PROMOTED`, path
  `auto_repeated_need`) with the need evidence attached.

## Method (single clean cycle, normal application path throughout)

Three synthetic lessons written via `POST /v1/memories` as `sentinel`,
scope PRIVATE, `memory_type` episodic, unique markers/phrases (no semantic
dedup: all three wrote NEW records, `is_duplicate` falsy). Contents are true
statements (the promotion thresholds read from the deployed code; a real
failed experiment from this run — the `\s` JSON-escape bridge failure; a
private control note). Per-agent keys loaded server-side from Memora's own
`.env` in-process; key values never printed, logged, or copied off the server.

| record | id | phrase | provenance |
| --- | --- | --- | --- |
| target (eligible learning) | `202da49f-dc06-4317-9ac8-ef28dc134999` | copper heron ninety-one lantern | test_data, lesson_kind eligible_learning |
| failed-experiment lesson | `61b248da-3e1c-4051-bd7a-c95c441b019b` | amber vole seventy-two lantern | test_data, failed_experiment true, experiment_outcome failed, lesson_type failed_experiment |
| ineligible/private control | `f8d1e709-7cbd-4e25-bf48-9ab977978606` | violet otter fifty-five lantern | test_data, private true, visibility private, lesson_kind ineligible_control |

Need rounds (all `need_recorded`, 200):

- Round 1 (target + failed): friday ×2, intelx ×1 → 2 distinct / 3 total.
- Round 2 (target + failed): futuris ×2, memora ×1, friday ×1, intelx ×1,
  plus cortex, forge, stratex, vyralx, inference ×1 each (all five resolved
  as needers). gemini did not resolve as a needer (not in the evidence).
  Final evidence on the dual audit row: **distinct 9, total 13**,
  outside `[cortex, forge, futuris, inference, memora, stratex, vyralx]`.
- Control: zero needs. One owner-need probe on the control returned
  `owner_need_ignored` (no audit row), as designed.

## Sweep results

- **Sweep 1** (memora identity, window 30d): 10 promotions. Target and failed
  lesson PRIVATE → SHARED, path `auto_repeated_need`. Control not promoted.
- **Sweep 2**: 10 promotions. Target SHARED → UNIVERSAL (record moves).
  Failed lesson `promoted_dual_copy` → UNIVERSAL copy
  `73dfd637-0bb1-4c14-b20b-e903a96dcaa4`, original stays SHARED. Control not
  promoted.

## Read-back (all first-hand, after sweep 2)

- **AC-01 (eligible learning auto-promotes): MET.** Target read 200
  UNIVERSAL as sentinel, friday, and futuris; futuris search for the phrase
  finds it rank 1. Audit carries 2 auto-promotion rows (PRIVATE → SHARED,
  SHARED → UNIVERSAL), both path `auto_repeated_need`, evidence attached.
- **AC-02 (ineligible/private records stay in scope): MET.** Control read 200
  still PRIVATE as owner after both sweeps; futuris read 404; zero promotion
  audit rows; zero need rows. The sweep's eligibility gate is the recorded
  need evidence — no provenance-based ineligibility exists in
  `promotion.py`, so the control proves the zero-need case as the code
  defines it.
- **AC-03 (failed-experiment lessons preserved with matching provenance):
  MET.** Original still SHARED after sweep 2, provenance byte-identical to
  what was written (`failed_experiment: true`, `experiment_outcome: failed`,
  `lesson_type: failed_experiment`), content identical (494 chars).
  UNIVERSAL copy read 200 by futuris and intelx; copy provenance carries
  `promoted_from_memory_id` == original id and keeps the failed-experiment
  flags; copy content identical to the original (494 chars); futuris search
  finds the copy rank 1 (re-signed signature + vector upsert work). Dual
  audit row present, `failed_experiment_dual: true`, `universal_copy_id`
  matches the copy. No fabrication (content true, needs real, sweep real),
  no loss (original intact), no duplication (exactly one copy per original).

## §6 — the one FAIL, withdrawn (check-design error, not a service finding)

Probe check 68, "copy carries a content hash", FAILED because the read
response carries no `content_hash` field. Follow-up verified first-hand:
the read API exposes **no** `content_hash` key for **any** record — the
original, the copy, and the write responses alike (key lists compared).
The check asserted a field the API never returns, so it is withdrawn.
Content identity is instead established by the checks that passed:
content text identical (494 chars) and the copy found by search at rank 1.

## Blast radius (disclosed, not hidden)

The sweeps are tenant-wide by design (no per-memory filter exists), so both
sweeps also promoted **8 pre-existing failed-experiment lessons** that already
carried heavy need evidence in the baseline audit (7–24 need rows each).
Each got a UNIVERSAL dual copy on sweep 1; sweep 2 re-reported the same 8
with the **same copy ids** (record-level idempotent — one copy per original):

| original | UNIVERSAL copy |
| --- | --- |
| `846af592-aaa1-4644-8e5a-cb4ab6eaa559` | `91817893-5245-4465-8f5a-0b775c8db22f` |
| `d0bac970-0827-4d04-ba4e-c0d645558982` | `c190187f-d349-49dc-9e90-934b9dcc93fa` |
| `1e0ad9c1-8b0e-438e-b25b-4f49f319d2f8` | `7b71d837-f715-4ba4-9447-b332fbf9430f` |
| `cd855bdc-e6e4-484d-a2eb-a3334a1a6b75` | `6607aaf8-3317-4e49-b29c-0d0e67c57777` |
| `0b12690c-84e4-4b0b-8f69-14036d1889a6` | `aca255aa-c222-4298-a6a7-f5a6c1e6b9d5` |
| `7138f4b4-43d7-4d55-841f-740ee1d502ad` | `6460d1d9-88c7-475f-b1e4-a6333691c1e0` |
| `694a6843-f203-4e99-8ffd-9a2543766a94` | `b2ca708e-56c6-4415-88ab-2020e41bfd9e` |
| `b5bfbf85-f5ca-4c14-9ba7-22531d0d71da` | `32c9ed6e-31c2-4318-8946-e2d40d6ae1c2` |

These are other agents' lessons, not mine — I did **not** delete their
copies. The service behaved as designed (they met the thresholds; the sweep
is the normal mechanism). Two observations for the record: (1) sweep 2
re-audits the same dual promotion (a fresh `MEMORY_SCOPE_PROMOTED` row per
sweep for an already-copied lesson — audit noise, no record duplication);
(2) one baseline record with 9 needs (`e7a69dec-eae2-441e-95d4-5aef903c8ce1`,
4 distinct requesters, scope_at_need PRIVATE) was correctly **not**
promoted — it no longer exists (read 404 as memora; presumably hard-deleted
by an earlier cleanup), so the sweep's lifecycle filter skipped it.

## Cleanup (hard-delete, per the live-proof route)

All four synthetic records hard-deleted after the read-back, each verified
404 as both sentinel and memora afterwards:

| record | delete | result |
| --- | --- | --- |
| target `202da49f…` | sentinel 403 ("Only the agent that owns a memory may delete it"), memora 200 | `hard_deleted`, tombstone CONVERGED |
| failed original `61b248da…` | sentinel 200 | `hard_deleted`, tombstone CONVERGED |
| control `f8d1e709…` | sentinel 200 | `hard_deleted`, tombstone CONVERGED |
| failed copy `73dfd637…` | sentinel 403, memora 200 | `hard_deleted`, tombstone CONVERGED |

Note: owner delete returns 403 on UNIVERSAL records; the Memora service
identity deletes them (consistent with UNIVERSAL authoring being reserved
to the service identity). Audit rows remain as the evidence trail, by design.
S1 scratch files for this run (`/tmp/m17memcanon03_*`, follow-up script)
removed.

## Five states

- implemented: N/A — proof leg, no code change (mechanism already deployed).
- tested: YES — 75/76 probe checks pass live on Server 1:8002 (1 withdrawn).
- merged: NO — work PR open, paired verification owed.
- deployed: N/A — no code shipped.
- production-verified: NO — paired verification owed (coordinator-assigned).

## Files

- Evidence: `docs/collaboration/TASK-MEM-CANON-03-EVIDENCE.md` (this file).
- Probe: `docs/collaboration/TASK-MEM-CANON-03-PROBE.py`, sha256
  `46bac5758483e0db590f173feaed126e92b0bb0d67209b4ff3aad8e6f54ececc`
  (25,300 bytes, delivered byte-identical to Server 1, COMPILE_OK).
- Run records: `~/workspace/goals/friday-universe-onboarding/hidden_files/`
  `sc-0100-*` (verify, promotion survey, preflight, deliver, launch, poll,
  analyze, followup, cleanup, essentials).
