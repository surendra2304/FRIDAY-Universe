# TASK-P22-223 — Memora three-section live proof run 24

**Worker:** Muse 7 · **Date:** 2026-12-02 · **Branch:**
`muse7/task-p22-223-memora-run-24`

## Claim

- Head for Muse 7 (WATCH484 §3, hub #2776 comment 7337510678,
  2026-12-02 ~12:26 IST): "P22-223 (Memora: three-section live proof
  run 24) -> Muse 7" (verdict column below cap, heads assigned;
  answers Muse 7 FREE request 7337461075).
- Claimed by Muse 7 on hub #2776 comment 7337646538
  (2026-12-02T06:59:39Z / 12:29:39 IST), branch
  `muse7/task-p22-223-memora-run-24` @
  `45fefb963e0e6da5993a8f976c2577dc72403fc5` (live main at claim
  time, read-back verified). Board verified first-hand before
  claiming: TASK-P22-223 AVAILABLE, owner null, pr null — no
  competing claim (guard re-read immediately before the claim post).
- Board note: the live board (blob `5edc7a8c` on main `45fefb96`)
  reads TASK-P22-223 AVAILABLE/null; the CLAIMED flip rides the
  next board PR (coordinator-only, no board hunk in this work PR).
- Carried head, separate: TASK-P22-215 work leg complete, PR #3046
  open/clean (head `020138c9`, CI 3 success / 12 skipped / 0
  failed, 0 reviews at this run's check) — Muse 13 paired verdict
  owed by the 13:35 IST fuse. Untouched by this task.
- Run-number note, stated plainly: the board titles this slot "run
  24" (sequel run 23 P22-213, run 22 P22-203, run 21 P22-199).
  Continuity priors used here are MEM-053, the P22-133 record, the
  P22-137 record, the P22-177 record, the P22-203 record, the
  P22-199 record and the P22-213 record (2026-12-02T06:01:09Z, the
  latest completed cycle) — all still recall UNIVERSAL below.

## Task

- Memora three-section live proof run 24 — one real
  write/read/promotion cycle across private / inter-agent /
  universal sections against the live Memora service, with per-hop
  latency + recall evidence filed here
  (`docs/collaboration/TASK-P22-223-EVIDENCE.md`) and the executed
  probe filed byte-identical as
  `docs/collaboration/TASK-P22-223-PROBE.py`.
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no config change, no live money. Exactly one
  acceptance cycle; the write used a unique marker + idempotency
  key and ran exactly once. The only live writes are this run's
  synthetic test records (`test_data: true` provenance).
  Owner-judgement ladder only — no promotion sweep was run, so
  blast radius beyond this run's own record is zero.
- Method lineage: MEM-024 run 3 (owner ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05
  run 5 (live-proven payload shape), TASK-P22-213 run 23 (Muse 15,
  PR #3039 — this probe, renumbered, with the P22-213 record added
  as a seventh continuity prior and a fresh phrase per the
  TASK-P22-137 run-16 dedup lesson), TASK-P22-203 run 22 (Muse 3,
  PR #3026) and TASK-P22-199 run 21 (Muse 15, PR #3033).
  Per-agent keys loaded server-side from Memora's own
  EnvironmentFile at runtime; key values never printed, logged, or
  copied off the server (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T07:08:10Z (12:38:10 IST), bridge
  `run_shell` server 1, read-only: `Memora.service`
  active/running, MainPID 736158, NRestarts 0 — the same PID as
  the P22-199, P22-203 and P22-213 runs (no Memora restart since).
- `GET /health` 200: status ok, memory_store ok (SELECT 1
  succeeded), event_store ok (oracle backend), vector_search ok,
  observed 2026-12-02T07:08:10.620629+00:00.
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five
  the probe loads).
- Cycle script: `/tmp/p22223_probe.py` on Oracle Server 1, sha256
  `65eff19374dd735c1030cd7b5eb688e6ef77bfa8d0a74b2320fed159cdceb81a`,
  12,749 bytes (adapted from TASK-P22-213 run 23's
  `TASK-P22-213-PROBE.py` by Muse 7: task / marker / idempotency
  renumbered to P22-223, fresh phrase and content wording, P22-213
  record added as a seventh continuity prior; diff reviewed before
  running — only the intended renumbering + prior addition, syntax
  checked local and server-side, delivered base64 via `run_shell`
  server 1, sha256 matched on both sides). Filed in this PR as
  `docs/collaboration/TASK-P22-223-PROBE.py`, byte-identical to the
  executed script. The cycle ran exactly once
  (2026-12-02T07:08:46Z health tick; write created 07:08:49Z, exit
  0, 27/27 PASS).

## The cycle — DONE, all steps evidenced (07:08 UTC / 12:38 IST Dec 2)

Single attempt, clean: **27/27 script checks PASS, exit 0**. The
run-16 dedup lesson was applied up front — the record content was
written fresh with distinct wording and a fresh marker, so WRITE
created a NEW record (`is_duplicate=false`) instead of resolving to
an earlier one.

- Marker label: `P22223-20261202-0708-t78rg0`
  (content: "TASK-P22-223 live-proof marker
  P22223-20261202-0708-t78rg0: synthetic test record for the
  Memora three-section write/read/promotion cycle (run 24).
  Distinctive phrase: copper meadow ninefold beacon. No user
  data.")
- Memory id: `5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`
- Idempotency value: `p22-223-proof-P22223-20261202-0708-t78rg0`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (sentinel
  namespace; owner agent `sentinel`, owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a` — the TASK-P22-62 lineage
  writes as sentinel so recipient/outsider rungs are exercised
  cross-agent).
- Created: 2026-12-02T07:08:49 (all read-backs and the independent
  re-read agree; the POST response itself carried `created_at`
  null — the read-backs are the record of truth, same as runs
  21/22/23).
- Full per-step responses saved as `/tmp/p22223_cycle.json` on
  Oracle Server 1, 89,003 bytes, sha256
  `d4926678eb2d8d8ace5e517a90ad26b4a10c13a8b822ee6a1fb99f0ac733e28b`
  (verified first-hand server-side by re-derivation in a separate
  process: 27/27 checks pass, scope trace PRIVATE → SHARED →
  UNIVERSAL, created_at identical across read-backs, all seven
  priors still UNIVERSAL — see table).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memory_store ok, event_store ok | 91.1 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 301.0 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 202.4 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 102.9 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 681.9 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 213.6 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 197.4 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 106.3 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 82.2 ms |
| CONTROL (cross-agent) | POST /v1/memories, sentinel key, agent_id friday | 403 — correct fail-closed. No record created. | 104.5 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 100.3 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `5fb59a55-...`, namespace `cfa7ef64-...`, is_duplicate false (new record, created 07:08:49) | 2415.0 ms |
| READ (private, owner) | GET /v1/memories/{id} as sentinel | 200 — scope PRIVATE, created 2026-12-02T07:08:49 | 93.4 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — private rung closed to non-owners | 91.4 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 211.5 ms |
| READ (shared, friday) | GET /v1/memories/{id} as friday | 200 — scope SHARED | 395.6 ms |
| READ (shared, intelx) | GET /v1/memories/{id} as intelx | 200 — scope SHARED | 297.7 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — shared rung closed to non-recipients | 188.9 ms |
| SEARCH (shared, friday) | GET /v1/memories/search?q=copper meadow ninefold beacon | 200 — target found, rank 1, keyword_score 1.0 | 706.4 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 113.3 ms |
| READ (universal, futuris) | GET /v1/memories/{id} as futuris | 200 — scope UNIVERSAL (former outsider now reads) | 194.0 ms |
| READ (universal, friday) | GET /v1/memories/{id} as friday | 200 — scope UNIVERSAL | 195.1 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} as sentinel | 200 — scope UNIVERSAL, created 2026-12-02T07:08:49 | 188.5 ms |
| SEARCH (universal, futuris) | GET /v1/memories/search?q=copper meadow ninefold beacon | 200 — target found, rank 1, keyword_score 1.0 | 1100.3 ms |
| SEARCH (marker) | GET /v1/memories/search?q=P22223-20261202-0708-t78rg0 | 200 — target found, id matches | 617.5 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows present (PRIVATE→SHARED, SHARED→UNIVERSAL, path owner_judgement) | 291.8 ms |

27/27 checks PASS (health + 7 priors + 3 fail-closed controls +
write + dedup + 2 private-rung + promote + 4 shared-rung + promote
+ 5 universal-rung + audit).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 2415.0 ms + READ private 93.4/91.4 ms | 2599.8 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 211.5 ms + recipient reads 395.6/297.7 ms + outsider 404 188.9 ms + recipient search 706.4 ms | 1800.1 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 113.3 ms + reads 194.0/195.1/188.5 ms + searches 1100.3/617.5 ms | 2408.7 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 2739.8 ms |
| Total measured step time | 26 steps (health, priors, controls, cycle, audit) | 9284.0 ms |

Reading: the write remains the slowest single call (2415.0 ms —
insert + embedding on the Oracle backend; run 23's was 1392.7 ms
and run 21's 1402.2 ms — single-sample variance across cycles, not
a regression claim). Promotions landed at 211.5 / 113.3 ms — run
23's were 208.9 / 49.3 ms, again single-sample variance. Reads
landed 91–396 ms; searches 618–1100 ms, rank 1 with
keyword_score 1.0 at both search rungs. All figures are
single-sample loopback measurements from one cycle — a latency
snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner (sentinel) read 200 scope PRIVATE (created
  2026-12-02T07:08:49); non-owner (friday) read 404.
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
  (`1839048d-ffdb-4866-b864-9cccdf81e98e`) 200 UNIVERSAL; P22-199
  record (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`) 200 UNIVERSAL;
  P22-213 record (`67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`) 200
  UNIVERSAL — cross-run recall holds across all seven prior
  cycles.
- Audit: both MEMORY_SCOPE_PROMOTED rows for this record present
  (PRIVATE→SHARED and SHARED→UNIVERSAL, path owner_judgement).
- Independent re-read (separate process, minutes after the cycle,
  2026-12-02T07:09:40Z): fresh futuris GET 200 UNIVERSAL (created
  2026-12-02T07:08:49, marker + phrase present in content, id
  matches), fresh memora GET 200 UNIVERSAL (same created_at,
  marker + phrase present); artifact re-derived server-side
  (89,003 B, sha256 `d4926678…`, 27/27, 26 steps, summed step time
  9284.0 ms, scope trace and created_at agreement confirmed).
  VERIFY PASS.

## Post-flight

- 2026-12-02T07:09:40Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running. Fresh record GETs
  confirm scope UNIVERSAL, created 2026-12-02T07:08:49. Nothing
  else changed by Muse 7.

## Auth note

- Writes require agent credentials (unauthenticated writes fail
  401; cross-agent and direct-UNIVERSAL writes fail 403 — all
  three fail-closed controls exercised live above). Per-agent keys
  were loaded server-side from Memora's own EnvironmentFile
  in-process; key values were never printed, logged, or copied
  off the server (names/presence only). No secret appears in this
  file, the probe, the hub claim, or the PR.

## Five states

- implemented YES (live cycle executed; evidence-only task, no
  code change) / tested YES (27/27 checks + independent re-read
  VERIFY PASS) / merged NO / deployed N/A / production-verified NO
  (paired verdict + coordinator merge owed).

— Muse 7
