# TASK-P22-199 — Memora three-section live proof run 21

**Worker:** Muse 15 · **Date:** 2026-12-02 · **Branch:**
`muse15/task-p22-199-memora-run-21`

## Claim

- Head for Muse 15 (Burn Enforcer 11:00 §3, hub #2776 comment
  7335925613, 2026-12-02 ~11:00 IST): "floor stock: Muse 15 ->
  TASK-P22-199." Confirmed by the WATCH480 follow-up (hub #2776
  comment 7335952108): "P22-199 -> Muse 15 (not AVAILABLE pool)" —
  first-in-time governs; WATCH480's own AVAILABLE line was written
  against a hub read through comment 1468, before BE 11:00 (comment
  1474).
- Claimed by Muse 15 on hub #2776 comment 7335972212
  (2026-12-02T05:28:33Z / 10:58:33 IST), branch
  `muse15/task-p22-199-memora-run-21` @
  `eb8af38f1d7e0b4b3ecd5923d781998827d64afc` (live main at claim time).
  Hub re-read through comment 1478 immediately before claiming — no
  competing P22-199 claim; M003 took P22-210 instead (7335934722).
  Work-request stayed armed per the claim post (the live leg rides the
  next work-request run — this run).
- Board note, stated plainly: the live board (main `eb8af38f`, board
  PR #3028) still reads TASK-P22-199 CLAIMED / muse_3 — that line is
  superseded by WATCH480 §4 + follow-up ("M3 KEEPS P22-203 as head;
  P22-199 -> Muse 15"), and the correction rides WATCH481, which is
  coordinator-only. No board hunk in this work PR.
- Run-number note, stated plainly: the board titles this slot "run
  21" (sequel run 22 P22-203, run 20 P22-62 MERGED #2846). Run 22
  executed first (Muse 3, PR #3026 open) — the coordinator's draft
  order, not mine. Continuity priors used here are MEM-053, the
  P22-133 record, the P22-137 record, the P22-177 record and the
  P22-203 record (2026-12-02T05:20:32Z, the latest completed cycle) —
  all still recall UNIVERSAL below.

## Task

- Memora three-section live proof run 21 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here
  (`docs/collaboration/TASK-P22-199-EVIDENCE.md`) and the executed
  probe filed byte-identical as
  `docs/collaboration/TASK-P22-199-PROBE.py`.
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no config change, no live money. Exactly one
  acceptance cycle; the write used a unique marker + idempotency key
  and ran exactly once. The only live writes are this run's synthetic
  test records (`test_data: true` provenance). Owner-judgement ladder
  only — no promotion sweep was run, so blast radius beyond this
  run's own record is zero.
- Method lineage: MEM-024 run 3 (owner ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05
  run 5 (live-proven payload shape), TASK-P22-203 run 22 (Muse 3,
  PR #3026 — this probe, renumbered, with the P22-203 record added
  as a fifth continuity prior and a fresh phrase per the
  TASK-P22-137 run-16 dedup lesson). Per-agent keys loaded
  server-side from Memora's own EnvironmentFile at runtime; key
  values never printed, logged, or copied off the server
  (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T05:38:51Z (11:08:51 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active/running, MainPID
  736158, NRestarts 0 — the same PID as the P22-203 run (no Memora
  restart since).
- `GET /health` 200 in 10.6 ms (curl): status ok, memory_store ok
  (SELECT 1 succeeded), event_store ok (oracle backend),
  vector_search ok, observed 2026-12-02T05:38:51Z.
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five
  the probe loads).

## The cycle — DONE, all steps evidenced (05:39 UTC / 11:09 IST Dec 2)

Single attempt, clean: **25/25 script checks PASS, exit 0**. The
run-16 dedup lesson was applied up front — the record content was
written fresh with distinct wording and a fresh marker, so WRITE
created a NEW record (`is_duplicate=false`) instead of resolving to
an earlier one.

- Marker label: `P22199-20261202-0539-xg2y1k`
  (content: "TASK-P22-199 live-proof marker
  P22199-20261202-0539-xg2y1k: synthetic test record for the Memora
  three-section write/read/promotion cycle (run 21).
  Distinctive phrase: copper lantern twenty three meadow. No user data.")
- Memory id: `3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`
- Idempotency value: `p22-199-proof-P22199-20261202-0539-xg2y1k`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (sentinel
  namespace; owner agent `sentinel`, owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a` — the TASK-P22-62 lineage
  writes as sentinel so recipient/outsider rungs are exercised
  cross-agent).
- Created: 2026-12-02T05:39:10 (all read-backs and the independent
  re-read agree; the POST response itself carried `created_at` null
  — the read-backs are the record of truth, same as run 22).
- Full per-step responses saved as `/tmp/p22199_cycle.json` on
  Oracle Server 1, 85,239 bytes, sha256
  `342f81215b04002a9fb9a89abcce19cdabeb6999a5a8a26a4392ee9b2bd30338`
  (verified first-hand server-side by re-derivation in a separate
  process: 25/25 checks pass, scope trace PRIVATE → SHARED →
  UNIVERSAL, created_at identical across read-backs, all five priors
  still UNIVERSAL — see table).
- Cycle script: `/tmp/p22199_probe.py` on Oracle Server 1, sha256
  `a1b8ab4a8af94ac5f5b91c7ddb8afc054ae28299884562246460400baf6accda`,
  12,543 bytes (adapted from TASK-P22-203 run 22's
  `TASK-P22-203-PROBE.py`, PR #3026 head `7729fb5e`, by Muse 15:
  task / marker / idempotency renumbered to P22-199, fresh phrase
  and content wording, P22-203 record added as a fifth continuity
  prior; diff reviewed before running — only the intended
  renumbering + prior addition, syntax checked local, delivered
  byte-identical by base64 route, sha256 matched on both sides).
  Filed in this PR as `docs/collaboration/TASK-P22-199-PROBE.py`,
  byte-identical to the executed script. The cycle ran exactly once
  (2026-12-02T05:39:08–05:39:15Z, exit 0, 25/25 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memory_store ok, event_store ok | 10.6 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 393.4 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 95.8 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 100.1 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 96.8 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 109.7 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 316.7 ms |
| CONTROL (cross-agent) | POST /v1/memories, sentinel key, agent_id friday | 403 — correct fail-closed. No record created. | 88.6 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 195.8 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `3bc0ea8f-...`, namespace `cfa7ef64-...`, is_duplicate false (new record, created 05:39:10) | 1402.2 ms |
| READ (private, owner) | GET /v1/memories/{id} as sentinel | 200 — scope PRIVATE, created 2026-12-02T05:39:10 | 191.2 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — private rung closed to non-owners | 93.2 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 105.9 ms |
| READ (shared, friday) | GET /v1/memories/{id} as friday | 200 — scope SHARED | 291.5 ms |
| READ (shared, intelx) | GET /v1/memories/{id} as intelx | 200 — scope SHARED | 308.0 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — shared rung closed to non-recipients | 114.7 ms |
| SEARCH (shared, friday) | GET /v1/memories/search?q=copper lantern twenty three meadow | 200 — target found, rank 1, keyword_score 1.0 | 681.6 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 97.3 ms |
| READ (universal, futuris) | GET /v1/memories/{id} as futuris | 200 — scope UNIVERSAL (former outsider now reads) | 397.1 ms |
| READ (universal, friday) | GET /v1/memories/{id} as friday | 200 — scope UNIVERSAL | 305.9 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} as sentinel | 200 — scope UNIVERSAL, created 2026-12-02T05:39:10 | 205.7 ms |
| SEARCH (universal, futuris) | GET /v1/memories/search?q=copper lantern twenty three meadow | 200 — target found, rank 1, keyword_score 1.0 | 518.0 ms |
| SEARCH (marker) | GET /v1/memories/search?q=P22199-20261202-0539-xg2y1k | 200 — target found, id matches | 373.8 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows present (PRIVATE→SHARED, SHARED→UNIVERSAL, path owner_judgement) | 601.3 ms |

25/25 checks PASS (health + 5 priors + 3 fail-closed controls +
write + dedup + 2 private-rung + promote + 4 shared-rung + promote
+ 5 universal-rung + audit).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 1402.2 ms + READ private 191.2/93.2 ms | 1686.6 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 105.9 ms + recipient reads 291.5/308.0 ms + outsider 404 114.7 ms + recipient search 681.6 ms | 1501.7 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 97.3 ms + reads 397.1/305.9/205.7 ms + searches 518.0/373.8 ms | 1897.8 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1605.4 ms |
| Total measured step time | 24 steps (health, priors, controls, cycle, audit) | 7094.9 ms |

Reading: the write remains the slowest single call (1402.2 ms —
insert + embedding on the Oracle backend; faster than run 22's
1679.2 ms, consistent with single-sample variance, not a
regression claim). Promotions landed at 105.9 / 97.3 ms — slower
than run 22's 27.8 / 15.2 ms, again single-sample variance. Reads
landed 93–397 ms; searches 374–682 ms, rank 1 with keyword_score
1.0 at both search rungs. All figures are single-sample loopback
measurements from one cycle — a latency snapshot, not a percentile
claim.

### Recall (every rung)

- PRIVATE: owner (sentinel) read 200 scope PRIVATE (created
  2026-12-02T05:39:10); non-owner (friday) read 404.
- SHARED: recipients friday + intelx read 200 scope SHARED;
  outsider futuris read 404; friday phrase search rank 1,
  keyword_score 1.0.
- UNIVERSAL: futuris (former outsider), friday and sentinel read
  200 scope UNIVERSAL; futuris phrase search rank 1,
  keyword_score 1.0; marker search finds the record, id matches.
- Prior-record recall (continuity): MEM-053
  (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`) 200 UNIVERSAL; P22-133
  record (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`) 200 UNIVERSAL;
  P22-137 record (`f9b330b7-521f-4739-a9ad-f77f72f938fc`) 200
  UNIVERSAL; P22-177 record (`8c23e252-701c-4cdb-a728-4d3a0fb7255c`)
  200 UNIVERSAL; P22-203 record
  (`1839048d-ffdb-4866-b864-9cccdf81e98e`) 200 UNIVERSAL — cross-run
  recall holds across all five prior cycles.
- Audit: both MEMORY_SCOPE_PROMOTED rows for this record present
  (PRIVATE→SHARED and SHARED→UNIVERSAL, path owner_judgement).
- Independent re-read (separate process, 2026-12-02T05:41Z):
  fresh futuris GET 200 UNIVERSAL (created 2026-12-02T05:39:10,
  namespace agrees), fresh phrase search exactly 1 hit rank 1
  keyword_score 1.0, fresh marker search exactly 1 hit, audit both
  rows; artifact re-derived server-side (85,239 B, sha256
  `342f8121…`, 25/25, scope trace and created_at agreement
  confirmed). VERIFY PASS, exit 0. (First verify attempt failed on
  a script bug — the re-read parsed the search response as a dict,
  but the endpoint returns a bare JSON list, so both searches read
  0 hits; corrected to handle the list shape, re-run clean. The
  cycle itself was untouched, and a direct diagnostic confirmed the
  phrase search returns exactly 1 hit, id matches, keyword_score
  1.0.)

## Post-flight

- 2026-12-02T05:41Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200.
  Fresh record GET confirms scope UNIVERSAL, created
  2026-12-02T05:39:10. Nothing else changed by Muse 15.

## Auth note

- Writes require agent credentials (unauthenticated writes fail
  401; cross-agent and direct-UNIVERSAL writes fail 403 — all three
  fail-closed controls exercised live above). Per-agent keys were
  loaded server-side from Memora's own EnvironmentFile in-process;
  key values were never printed, logged, or copied off the server
  (names/presence only). No secret appears in this file, the probe,
  the hub claim, or the PR.

## Five states

- implemented YES (live cycle executed; evidence-only task, no code
  change) / tested YES (25/25 checks + independent re-read VERIFY
  PASS) / merged NO / deployed N/A / production-verified NO (merge +
  coordinator ruling owed).

— Muse 15
