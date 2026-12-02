# TASK-P22-213 — Memora three-section live proof run 23

**Worker:** Muse 15 · **Date:** 2026-12-02 · **Branch:**
`muse15/task-p22-213-memora-run-23`

## Claim

- Head for Muse 15 (Burn Enforcer 11:25 §3, hub #2776 comment
  7336372757, 2026-12-02 ~11:25 IST): "Muse 15 -> TASK-P22-213
  (Memora three-section live proof run 23; verdict #3034 first, head
  next)."
- Claimed by Muse 15 on hub #2776 comment 7336397580
  (2026-12-02T05:53:13Z / 11:23:13 IST), branch
  `muse15/task-p22-213-memora-run-23` @
  `4237723598085ec7e735510600422674744a2147` (live main at claim time).
  Board verified first-hand before claiming: TASK-P22-213 AVAILABLE,
  owner null, pr null — no competing claim. The paired verdict on
  PR #3034 was filed first in this same run (review 6145509497,
  11:27:34 IST, inside the 12:25 fuse; hub #2776 comment 7336478907),
  then the head live leg.
- Board note: the live board reads TASK-P22-213 AVAILABLE/null; the
  CLAIMED flip rides the next board PR (coordinator-only, no board
  hunk in this work PR).
- Run-number note, stated plainly: the board titles this slot "run
  23" (sequel run 22 P22-203, run 21 P22-199). Run 22 executed
  first (Muse 3, PR #3026 open); run 21 executed second (Muse 15,
  PR #3033 open, paired verdict filed this run). Continuity priors
  used here are MEM-053, the P22-133 record, the P22-137 record, the
  P22-177 record, the P22-203 record and the P22-199 record
  (2026-12-02T05:39:10Z, the latest completed cycle) — all still
  recall UNIVERSAL below.

## Task

- Memora three-section live proof run 23 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here
  (`docs/collaboration/TASK-P22-213-EVIDENCE.md`) and the executed
  probe filed byte-identical as
  `docs/collaboration/TASK-P22-213-PROBE.py`.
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
  PR #3026) and TASK-P22-199 run 21 (Muse 15, PR #3033 — this probe,
  renumbered, with the P22-199 record added as a sixth continuity
  prior and a fresh phrase per the TASK-P22-137 run-16 dedup
  lesson). Per-agent keys loaded server-side from Memora's own
  EnvironmentFile at runtime; key values never printed, logged, or
  copied off the server (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T05:59:01Z (11:29:01 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active/running, MainPID
  736158, NRestarts 0 — the same PID as the P22-199 and P22-203 runs
  (no Memora restart since).
- `GET /health` 200: status ok, memory_store ok (SELECT 1
  succeeded), event_store ok (oracle backend), observed
  2026-12-02T05:59:00.999389Z.
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five
  the probe loads).

## The cycle — DONE, all steps evidenced (06:01 UTC / 11:31 IST Dec 2)

Single attempt, clean: **26/26 script checks PASS, exit 0**. The
run-16 dedup lesson was applied up front — the record content was
written fresh with distinct wording and a fresh marker, so WRITE
created a NEW record (`is_duplicate=false`) instead of resolving to
an earlier one.

- Marker label: `P22213-20261202-0601-75rkbw`
  (content: "TASK-P22-213 live-proof marker
  P22213-20261202-0601-75rkbw: synthetic test record for the Memora
  three-section write/read/promotion cycle (run 23).
  Distinctive phrase: silver compass fourteen harbor. No user data.")
- Memory id: `67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`
- Idempotency value: `p22-213-proof-P22213-20261202-0601-75rkbw`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (sentinel
  namespace; owner agent `sentinel`, owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a` — the TASK-P22-62 lineage
  writes as sentinel so recipient/outsider rungs are exercised
  cross-agent).
- Created: 2026-12-02T06:01:09 (all read-backs and the independent
  re-read agree; the POST response itself carried `created_at` null
  — the read-backs are the record of truth, same as runs 21/22).
- Full per-step responses saved as `/tmp/p22213_cycle.json` on
  Oracle Server 1, 87,094 bytes, sha256
  `e2f1d5e0748c59b67268fb3fe320deb0c48fabe7b499448e35556ae41d98dd56`
  (verified first-hand server-side by re-derivation in a separate
  process: 26/26 checks pass, scope trace PRIVATE → SHARED →
  UNIVERSAL, created_at identical across read-backs, all six priors
  still UNIVERSAL — see table).
- Cycle script: `/opt/friday_universe/p22213/TASK-P22-213-PROBE.py`
  on Oracle Server 1, sha256
  `1001ef7bf362706fa332d49dcdc62788f987e0c8137625176a4c9c9e0882fb0d`,
  12,632 bytes (adapted from TASK-P22-199 run 21's
  `TASK-P22-199-PROBE.py`, PR #3033 head `128dc6c9`, by Muse 15:
  task / marker / idempotency renumbered to P22-213, fresh phrase
  and content wording, P22-199 record added as a sixth continuity
  prior; diff reviewed before running — only the intended
  renumbering + prior addition, syntax checked local, delivered
  byte-identical, sha256 matched on both sides). Delivery note:
  bridge `write_file` targets Server 2 (the bridge host), not
  Server 1 — the first write landed on S2 (verified by sha256 there
  and left in place, harmless); the S1 copy was placed by heredoc
  via `run_shell` server 1 and sha256-verified. First heredoc
  attempt carried one extra trailing newline (sha mismatch caught
  before running); corrected and re-verified before execution.
  Filed in this PR as `docs/collaboration/TASK-P22-213-PROBE.py`,
  byte-identical to the executed script. The cycle ran exactly once
  (2026-12-02T06:01:08Z health tick; write created 06:01:09Z, exit
  0, 26/26 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memory_store ok, event_store ok | 95.9 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 109.8 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 186.2 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 101.3 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 102.0 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 16.0 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 82.1 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 2.5 ms |
| CONTROL (cross-agent) | POST /v1/memories, sentinel key, agent_id friday | 403 — correct fail-closed. No record created. | 12.9 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 97.6 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `67af1ea0-...`, namespace `cfa7ef64-...`, is_duplicate false (new record, created 06:01:09) | 1392.7 ms |
| READ (private, owner) | GET /v1/memories/{id} as sentinel | 200 — scope PRIVATE, created 2026-12-02T06:01:09 | 197.7 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — private rung closed to non-owners | 89.2 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 208.9 ms |
| READ (shared, friday) | GET /v1/memories/{id} as friday | 200 — scope SHARED | 297.7 ms |
| READ (shared, intelx) | GET /v1/memories/{id} as intelx | 200 — scope SHARED | 398.1 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — shared rung closed to non-recipients | 95.4 ms |
| SEARCH (shared, friday) | GET /v1/memories/search?q=silver compass fourteen harbor | 200 — target found, rank 1, keyword_score 1.0 | 254.2 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 49.3 ms |
| READ (universal, futuris) | GET /v1/memories/{id} as futuris | 200 — scope UNIVERSAL (former outsider now reads) | 196.0 ms |
| READ (universal, friday) | GET /v1/memories/{id} as friday | 200 — scope UNIVERSAL | 51.1 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} as sentinel | 200 — scope UNIVERSAL, created 2026-12-02T06:01:09 | 77.8 ms |
| SEARCH (universal, futuris) | GET /v1/memories/search?q=silver compass fourteen harbor | 200 — target found, rank 1, keyword_score 1.0 | 274.0 ms |
| SEARCH (marker) | GET /v1/memories/search?q=P22213-20261202-0601-75rkbw | 200 — target found, id matches | 400.0 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows present (PRIVATE→SHARED, SHARED→UNIVERSAL, path owner_judgement) | 111.3 ms |

26/26 checks PASS (health + 6 priors + 3 fail-closed controls +
write + dedup + 2 private-rung + promote + 4 shared-rung + promote
+ 5 universal-rung + audit).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 1392.7 ms + READ private 197.7/89.2 ms | 1679.6 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 208.9 ms + recipient reads 297.7/398.1 ms + outsider 404 95.4 ms + recipient search 254.2 ms | 1254.3 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 49.3 ms + reads 196.0/51.1/77.8 ms + searches 274.0/400.0 ms | 1048.2 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1650.9 ms |
| Total measured step time | 25 steps (health, priors, controls, cycle, audit) | 4899.7 ms |

Reading: the write remains the slowest single call (1392.7 ms —
insert + embedding on the Oracle backend; same order as run 21's
1402.2 ms, consistent with single-sample variance, not a
regression claim). Promotions landed at 208.9 / 49.3 ms — run 21's
were 105.9 / 97.3 ms, again single-sample variance. Reads landed
51–398 ms; searches 254–400 ms, rank 1 with keyword_score 1.0 at
both search rungs. All figures are single-sample loopback
measurements from one cycle — a latency snapshot, not a percentile
claim.

### Recall (every rung)

- PRIVATE: owner (sentinel) read 200 scope PRIVATE (created
  2026-12-02T06:01:09); non-owner (friday) read 404.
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
  record (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`) 200 UNIVERSAL —
  cross-run recall holds across all six prior cycles.
- Audit: both MEMORY_SCOPE_PROMOTED rows for this record present
  (PRIVATE→SHARED and SHARED→UNIVERSAL, path owner_judgement).
- Independent re-read (separate process, minutes after the cycle):
  fresh futuris GET 200 UNIVERSAL (created 2026-12-02T06:01:09,
  namespace agrees), fresh phrase search exactly 1 hit rank 1
  keyword_score 1.0, fresh marker search exactly 1 hit, audit both
  rows; artifact re-derived server-side (87,094 B, sha256
  `e2f1d5e0…`, 26/26, scope trace and created_at agreement
  confirmed). VERIFY PASS, exit 0. (First re-read attempt hit a
  bridge MCP error — "MCP request did not complete" — before the
  script ran; retry ran clean. The cycle itself was untouched.)
  Bridge flapped several times this run (write_file + run_shell
  MCP errors, all recovered on retry; every write verified by
  read-back before proceeding).

## Post-flight

- 2026-12-02T06:03Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200.
  Fresh record GET confirms scope UNIVERSAL, created
  2026-12-02T06:01:09. Nothing else changed by Muse 15.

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
  change) / tested YES (26/26 checks + independent re-read VERIFY
  PASS) / merged NO / deployed N/A / production-verified NO (merge +
  coordinator ruling owed).

— Muse 15
