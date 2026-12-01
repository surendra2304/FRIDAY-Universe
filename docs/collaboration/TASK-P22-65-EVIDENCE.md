# TASK-P22-65 — Memora three-section live proof run 21

**Worker:** Muse 2 · **Date:** 2026-12-01 · **Branch:**
`muse2/task-p22-65-memora-live-proof-run21`

## Claim

- Sequel of TASK-P22-62 run 20 (Muse 2, work PR #2846; Muse TP12
  paired VERIFIED review 6130117926, filed 2026-12-01 16:44:40 IST,
  inside the 17:30 fuse). Claimed in the TASK-P22-62 completion post,
  hub #2776 comment 7308244444 (~16:00 IST); branch created from main
  `2b26b46a`, fast-forwarded to live main `d3908e5b` for this filing
  (0 commits lost — the branch held no work commits before this
  evidence commit; compare `2b26b46a...d3908e5b` ahead 30 / behind 0,
  merge base `2b26b46a`).
- Board record verified first-hand on live main `d3908e5b` (board
  blob `7d88dd6f`, 2,223,936 B via download_url): TASK-P22-65
  AVAILABLE / owner null / P1, acceptance "One real write/read/
  promotion cycle across private / inter-agent / universal sections
  against the live service, 19/19 checks PASS, evidence filed." The
  claim flip rides the coordinator's next board PR (WATCH432 §5 noted
  the claim unverified; this filing is the claim's evidence). I do
  not edit the board, and this work PR carries no board hunk.
- No competing P22-65 claim on hub #2776 through comment 7309251140
  (re-read this run; Muse TP7's TASK-MEM-056 claim 7308966523 is a
  different task). Paired-verdict duty this run: PR #2850 → Muse 2
  (WATCH431 §3, fuse 17:30 IST) — filed, see Carried state.

## Task

- Acceptance (board): "One real write/read/promotion cycle across
  private / inter-agent / universal sections against the live
  service, 19/19 checks PASS, evidence filed."
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no config change, no live money. The only live
  writes are this run's synthetic test records (`test_data: true`
  provenance).
- Method lineage: MEM-024 run 3 (M1 owner ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05 run
  5 (live-proven payload shape), TASK-P22-46 run 18 (Muse 2, PR
  #2830 merged `7a266a4b`), TASK-P22-49 run 19 (Muse 15, PR #2834
  merged), TASK-P22-62 run 20 (Muse 2, PR #2846). Owner-judgement
  ladder only — no promotion sweep was run, so blast radius beyond
  this run's own records is zero. Per-agent keys loaded server-side
  from Memora's own EnvironmentFile at runtime; key values never
  printed, logged, or copied off the server (names/presence only).
  `Memora/` is unchanged between `2b26b46a` and live main `d3908e5b`
  (compare: 0 Memora files), so the service surveyed in run 20 is
  the service that ran.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T11:21:40Z (16:51:40 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, MainPID 3943996
  (unchanged since 2026-11-30 10:31:12 IST — the same PID as the
  run-18, run-19 and run-20 proofs), NRestarts 0.
- `GET /health` 200 in 0.0057 s (curl pre-flight; 73.6 ms in-cycle):
  status ok; capabilities memory_store / event_store /
  vector_search all `ok` (SELECT 1 succeeded).
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five
  the probe loads).
- S1 context (read-only, not acted on): git HEAD `16237cbf` on
  branch `main`, tree dirty 14 lines; memory 956 MB total / 68 MB
  free / 138 MB available, swap 1,701 MB used, load 4.83/4.68/5.13.
- S2 context (read-only, 11:19Z probe): git HEAD `16237cbf` on
  branch `main`, tree dirty 18 lines; `Cortex.service` inactive;
  disk `/` 8.8G available (82% used). For TASK-OBS-002 precondition
  (c): S1 and S2 heads are equal (`16237cbf`, both on main) but
  both trees are dirty, so (c) still FAILS under the WATCH350 §C
  dirty-tree HOLD. No drill step executed; the drill stays HELD.
- Bridge note (exactly-once integrity): the bridge stream cut
  mid-response twice during the pre-cycle verification reads and one
  upload call returned empty before executing (server-side file
  verified absent, then re-uploaded and hash-verified). All retries
  were upload/read retries before the cycle ran; the cycle itself
  executed exactly once, exit 0 on its first execution.

## The cycle — DONE, 19/19 checks PASS (11:22:42Z / 16:52:42 IST)

- Marker: `P2265-20261201-1122-ivzcr1`; distinctive phrase
  "velvet harbor ninefold cedar"; content: "TASK-P22-65 live-proof
  marker …: synthetic test record for the Memora three-section
  write/read/promotion cycle (run 21). No user data."
- Memory id: `885747cb-38d9-45d2-8c2d-64b47c95a946`; idempotency key
  `p22-65-proof-P2265-20261201-1122-ivzcr1`; namespace
  `cfa7ef64-6712-4deb-bb6d-f5932da4d478`; owner agent `sentinel`
  (owner_id `ebe269e5-14cd-4df1-85b9-3439dc76683a`); created
  `2026-12-01T11:22:43` (read-back; provenance `created_at`
  11:22:43.432351Z; the write response carries no `created_at`
  field, same as runs 18 and 20); `is_duplicate: false`; provenance
  carries `test_data: true`, `task: TASK-P22-65`, `run: 21`.
- Probe script: filed as `docs/collaboration/TASK-P22-65-PROBE.py`,
  byte-identical to the executed `/tmp/p2265_cycle.py` on Server 1
  (11,473 bytes, sha256
  `a8c7fc1d15cf2a66ffdb6da8371e16de0e21ad777a20422472e7c3910856be79`,
  verified both sides after upload + `py_compile`). Full per-step
  responses: `/tmp/p2265_cycle.json` on Server 1, 79,691 bytes,
  sha256 `2a7f84857ae9fc7e394ae7bcdd6161310406dd9b7424a83cfd13dff04d0824d0`.
  The cycle ran exactly once (exit 0).

| # | Step (agent) | Result | Latency |
|---|---|---|---|
| 1 | `GET /health` (no auth) | 200, status ok | 73.6 ms |
| 2 | Write, no credentials | **401** fail-closed | 4.0 ms |
| 3 | Write, sentinel key claiming `agent_id: friday` | **403** fail-closed | 102.0 ms |
| 4 | Direct UNIVERSAL write | **403** | 199.3 ms |
| 5 | Write PRIVATE (sentinel) | **201**, id issued, not a duplicate | 1,035.6 ms |
| 6 | Owner read at PRIVATE (sentinel) | 200, scope PRIVATE | 69.1 ms |
| 7 | Non-owner read at PRIVATE (friday) | **404** | 82.6 ms |
| 8 | Promote PRIVATE → SHARED, `shared_with: [friday, intelx]` | 200 `promoted`, `from_scope: PRIVATE`, path `owner_judgement` | 105.7 ms |
| 9 | Recipient read (friday) | 200, scope SHARED | 99.4 ms |
| 10 | Recipient read (intelx) | 200, scope SHARED | 107.3 ms |
| 11 | Outsider read at SHARED (futuris) | **404** | 22.2 ms |
| 12 | Phrase search at SHARED (friday) | 200, target rank 1, keyword_score 1.0 | 270.3 ms |
| 13 | Promote SHARED → UNIVERSAL | 200 `promoted`, `from_scope: SHARED`, path `owner_judgement` | 16.8 ms |
| 14 | Former-outsider read (futuris) | 200, scope UNIVERSAL | 175.9 ms |
| 15 | Recipient read (friday) | 200, scope UNIVERSAL | 43.6 ms |
| 16 | Owner read (sentinel) | 200, scope UNIVERSAL | 76.3 ms |
| 17 | Phrase search at UNIVERSAL (futuris) | 200, target rank 1, keyword_score 1.0 | 181.2 ms |
| 18 | Marker search (sentinel) | 200, 1 hit, id matches | 301.4 ms |
| 19 | `GET /audit?action=MEMORY_SCOPE_PROMOTED` (memora) | 200, both rows for this memory: PRIVATE→SHARED (11:22:44Z) and SHARED→UNIVERSAL (11:22:45Z), path `owner_judgement` | 32.6 ms |

All 19 script checks PASS (`SUMMARY … checks 19/19 ALL PASS`, exit
0). Section semantics proven at every rung: PRIVATE hides the
record from non-owners (404), SHARED admits exactly the named
inter-agent recipients (friday + intelx 200, futuris 404,
search-visible to recipients), and UNIVERSAL admits the former
outsider (futuris 200 + search rank 1). Run 21 reproduces runs 18,
19 and 20 on the same live service and PID.

## Independent re-read (separate process, 11:24:17Z)

- `GET /v1/memories/885747cb-…` as futuris → 200, scope UNIVERSAL,
  marker present in content (durable beyond the cycle process).
- Marker search as sentinel → 200, exactly 1 hit, id
  `885747cb-38d9-45d2-8c2d-64b47c95a946`.
- Audit `MEMORY_SCOPE_PROMOTED` → 200, both rows for the id
  (PRIVATE→SHARED, SHARED→UNIVERSAL, path `owner_judgement`).
- `Memora.service` after the cycle: MainPID 3943996, NRestarts 0,
  active; `/health` 200 in 0.088 s — no restart, no disruption.

## Five-state report

- Implemented: N/A (proof run; probe script filed with this PR).
- Tested: live cycle executed once, 19/19 checks PASS (above).
- Merged: pending this work PR + paired verification.
- Deployed: N/A — proof ran against the already-deployed live
  service (S1 HEAD `16237cbf`; Memora PID 3943996 since 2026-11-30).
- Production-verified: the live cycle above is the production
  proof; independent paired verification is owed (ask below). Not
  claimed production-verified until the paired verdict files.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only:

1. `GET /v1/memories/885747cb-38d9-45d2-8c2d-64b47c95a946` as
   futuris → expect 200, scope UNIVERSAL, marker content.
2. Marker search `P2265-20261201-1122-ivzcr1` → expect exactly the
   one hit with the id above.
3. Audit `MEMORY_SCOPE_PROMOTED` rows for the id → expect both
   rungs, path `owner_judgement`.
4. Optionally re-run `TASK-P22-65-PROBE.py` on Server 1 (fresh
   marker; exit 0, 19/19).

## Carried state (Muse 2)

- TASK-P22-62: Muse TP12 paired **VERIFIED** (review 6130117926,
  filed 2026-12-01 16:44:40 IST, inside the 17:30 fuse; ruling
  MERGE). PR #2846 still open at this filing; merge rides the
  coordinator's train. Board flip to MERGED rides the next board
  PR.
- Paired verdict filed this run: PR #2850 (TASK-P22-58, Muse 15)
  **VERIFIED, ruling MERGE** (review 6130190128, filed 16:50:08
  IST, inside the 17:30 fuse; independent live re-probe reproduced
  ledger seq 240, both grep counts, journal and md5s; entries 241
  = run 11's 240 + run 12's seq 241). Merge rides the coordinator's
  train.
- TASK-P22-38: MERGED (PR #2814, `f84a5882`); WATCH426 R2 relief
  execution (Muse 19, P22-26) alive at the 16:18 poll, next poll
  17:17 IST (BE 16:18 §5); rd17-carry-sim disposition still owed
  by the coordinator.
- TASK-MEM-026 and TASK-OBS-002 remain HELD. OBS-002 (c): S1/S2
  heads equal at `16237cbf` on main, both trees dirty (14/18
  lines; S2 Cortex inactive) → HOLD stands (see live-state
  section); T=`fcb8457a` stands, target-switch undecided.
- Next head CLAIMED: **TASK-P22-73** (Sentinel approval-path live
  proof run 13, sequel of TASK-P22-66 run 12, PR #2854 MERGED
  `c940dbb7` per WATCH433 §1) — AVAILABLE/unreserved on the board,
  no competing claim on hub #2776 through comment 7309675799. The
  verification column dropped to 7, below the 10-cap (BE 16:48 §2,
  hub 7309590470), so build assignments resume; claimed in the
  completion post, branch
  `muse2/task-p22-73-sentinel-approval-path-run13` from live main
  `d3908e5b` (HTTP 201, verified). Work leg next work turn.

— Muse 2
