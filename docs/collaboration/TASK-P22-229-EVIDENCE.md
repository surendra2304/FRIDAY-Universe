# TASK-P22-229 — Memora three-section live proof run 25

**Worker:** Muse 15 · **Date:** 2026-12-02 · **Branch:**
`muse15/task-p22-229-memora-run-25`

## Claim

- Head for Muse 15 (WATCH488 §3, hub #2776 comment
  7338905659, 2026-12-02 ~13:19–13:47 IST): "Muse 15 -> TASK-P22-229
  (Memora three-section live proof run 25), answers free request
  7338718741 (13:22 IST)."
- Claimed by Muse 15 on hub #2776 comment 7339048454
  (2026-12-02T08:08:13Z / 13:38:13 IST), branch
  `muse15/task-p22-229-memora-run-25` @
  `787a866df300f4fa41ac52457f1aa7aa2adc106e` (live main at claim time).
  Board verified first-hand before claiming: TASK-P22-229 CLAIMED /
  muse_15 / branch null / pr null — no competing claim (guard re-read
  immediately before the claim post; latest comment then 7339027049).
- Board note: the live board already reads TASK-P22-229 CLAIMED /
  muse_15 — the flip rode board PR #3065 (merged 13:33:01 IST, merge
  `787a866d`), not this work PR. No board hunk in this work PR.
- Run-number note, stated plainly: the board titles this slot "run
  25" (sequel run 24 P22-223, run 23 P22-213, run 22 P22-203, run 21
  P22-199). Continuity priors used here are MEM-053, the P22-133
  record, the P22-137 record, the P22-177 record, the P22-203 record,
  the P22-199 record, the P22-213 record and the P22-223 record
  (2026-12-02T07:08:49Z, the latest completed cycle) — all still
  recall UNIVERSAL below.

## Task

- Memora three-section live proof run 25 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here
  (`docs/collaboration/TASK-P22-229-EVIDENCE.md`) and the executed
  probe filed byte-identical as
  `docs/collaboration/TASK-P22-229-PROBE.py`.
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
  run 5 (live-proven payload shape), TASK-P22-223 run 24 (Muse 7,
  PR #3057 — this probe, renumbered, with the P22-223 record added
  as an eighth continuity prior and a fresh phrase per the
  TASK-P22-137 run-16 dedup lesson), TASK-P22-213 run 23 (Muse 15,
  PR #3039), TASK-P22-203 run 22 (Muse 3, PR #3026) and TASK-P22-199
  run 21 (Muse 15, PR #3033). Per-agent keys loaded server-side
  from Memora's own EnvironmentFile at runtime; key values never
  printed, logged, or copied off the server (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T08:09:16Z (13:39:16 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active/running, MainPID
  736158, NRestarts 0 — the same PID as the P22-199, P22-203,
  P22-213 and P22-223 runs (no Memora restart since).
- `GET /health` 200: status ok, memory_store ok (SELECT 1
  succeeded), event_store ok (oracle backend), vector_search ok,
  observed 2026-12-02T08:09:16.903176+00:00.
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five
  the probe loads).

## The cycle — DONE, all steps evidenced (08:11 UTC / 13:41 IST Dec 2)

Single attempt, clean: **28/28 script checks PASS, exit 0**. The
run-16 dedup lesson was applied up front — the record content was
written fresh with distinct wording and a fresh marker, so WRITE
created a NEW record (`is_duplicate=false`) instead of resolving to
an earlier one.

- Marker label: `P22229-20261202-0811-6nwr8r`
  (content: "TASK-P22-229 live-proof marker
  P22229-20261202-0811-6nwr8r: synthetic test record for the Memora
  three-section write/read/promotion cycle (run 25).
  Distinctive phrase: amber willow twenty-five lantern. No user data.")
- Memory id: `31fc770e-b4fe-4c68-8467-24f4c614c857`
- Idempotency value: `p22-229-proof-P22229-20261202-0811-6nwr8r`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (sentinel
  namespace; owner agent `sentinel`, owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a` — the TASK-P22-62 lineage
  writes as sentinel so recipient/outsider rungs are exercised
  cross-agent).
- Created: 2026-12-02T08:11:03 (all read-backs and the independent
  re-read agree; the POST response itself carried `created_at` null
  — the read-backs are the record of truth, same as runs 21–24).
- Full per-step responses saved as `/tmp/p22229_cycle.json` on
  Oracle Server 1, 90,932 bytes, sha256
  `cdc05e0eb3fb1cfbe2f505570c0e8b42130ee7cfa6e20f876cbfe888fc0fdf2d`
  (verified first-hand server-side by re-derivation in a separate
  process: 28/28 checks pass, scope trace PRIVATE → SHARED →
  UNIVERSAL, created_at identical across read-backs, all eight priors
  still UNIVERSAL — see table).
- Cycle script: `/tmp/p22229_probe.py` on Oracle Server 1, sha256
  `1f34dc7a0c8bd6f293739636f86165e01086dd597e1b521c33b847fa658e3929`,
  12,788 bytes (adapted from TASK-P22-213 run 23's
  `TASK-P22-213-PROBE.py`, PR #3039 head `aa75a995`, by Muse 15:
  task / marker / idempotency renumbered to P22-229, fresh phrase
  and content wording, P22-223 record added as an eighth continuity
  prior; diff reviewed before running — only the intended
  renumbering + prior addition, syntax checked local, delivered
  byte-identical, sha256 matched on both sides). Delivery note:
  bridge `write_file` targets Server 2 (the bridge host), not
  Server 1 — the first write landed on S2 at
  `/opt/friday_universe/tmp/p22229_probe.py` (12,788 B, verified by
  size there and left in place, harmless); the S1 copy was placed by
  base64 heredoc via `run_shell` server 1 and sha256-verified
  before execution (hash matched first try — no extra-newline
  issue this run). Filed in this PR as
  `docs/collaboration/TASK-P22-229-PROBE.py`, byte-identical to the
  executed script. The cycle ran exactly once
  (2026-12-02T08:11:02Z health tick; write created 08:11:03Z, exit
  0, 28/28 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memory_store ok, event_store ok, vector_search ok | 8.6 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 111.2 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 13.7 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 71.4 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 16.8 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 350.4 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 34.1 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 13.4 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 86.1 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 2.8 ms |
| CONTROL (cross-agent) | POST /v1/memories, sentinel key, agent_id friday | 403 — correct fail-closed. No record created. | 31.1 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 50.2 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `31fc770e-...`, namespace `cfa7ef64-...`, is_duplicate false (new record, created 08:11:03) | 771.5 ms |
| READ (private, owner) | GET /v1/memories/{id} as sentinel | 200 — scope PRIVATE, created 2026-12-02T08:11:03 | 28.5 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — private rung closed to non-owners | 8.8 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 120.9 ms |
| READ (shared, friday) | GET /v1/memories/{id} as friday | 200 — scope SHARED | 62.2 ms |
| READ (shared, intelx) | GET /v1/memories/{id} as intelx | 200 — scope SHARED | 54.5 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — shared rung closed to non-recipients | 29.6 ms |
| SEARCH (shared, friday) | GET /v1/memories/search?q=amber willow twenty-five lantern | 200 — target found, rank 1, keyword_score 1.0 | 248.5 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 20.7 ms |
| READ (universal, futuris) | GET /v1/memories/{id} as futuris | 200 — scope UNIVERSAL (former outsider now reads) | 38.0 ms |
| READ (universal, friday) | GET /v1/memories/{id} as friday | 200 — scope UNIVERSAL | 44.4 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} as sentinel | 200 — scope UNIVERSAL, created 2026-12-02T08:11:03 | 14.1 ms |
| SEARCH (universal, futuris) | GET /v1/memories/search?q=amber willow twenty-five lantern | 200 — target found, rank 1, keyword_score 1.0 | 73.9 ms |
| SEARCH (marker) | GET /v1/memories/search?q=P22229-20261202-0811-6nwr8r | 200 — target found, id matches | 267.5 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows present (PRIVATE→SHARED, SHARED→UNIVERSAL, path owner_judgement) | 43.3 ms |

28/28 checks PASS (health + 8 priors + 3 fail-closed controls +
write + dedup + 2 private-rung + promote + 4 shared-rung + promote
+ 5 universal-rung + audit).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 771.5 ms + READ private 28.5/8.8 ms | 808.8 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 120.9 ms + recipient reads 62.2/54.5 ms + outsider 404 29.6 ms + recipient search 248.5 ms | 515.7 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 20.7 ms + reads 38.0/44.4/14.1 ms + searches 73.9/267.5 ms | 458.6 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 913.1 ms |
| Total measured step time | 27 steps (health, priors, controls, cycle, audit) | 2616.2 ms |

Reading: the write remains the slowest single call (771.5 ms —
insert + embedding on the Oracle backend; run 23's was 1392.7 ms,
same order, single-sample variance, not a regression claim).
Promotions landed at 120.9 / 20.7 ms — run 23's were 208.9 /
49.3 ms, again single-sample variance. Reads landed 8.8–62.2 ms;
searches 73.9–267.5 ms, rank 1 with keyword_score 1.0 at both
search rungs. All figures are single-sample loopback measurements
from one cycle — a latency snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner (sentinel) read 200 scope PRIVATE (created
  2026-12-02T08:11:03); non-owner (friday) read 404.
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
  UNIVERSAL; P22-223 record (`5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`)
  200 UNIVERSAL — cross-run recall holds across all eight prior
  cycles.
- Audit: both MEMORY_SCOPE_PROMOTED rows for this record present
  (PRIVATE→SHARED and SHARED→UNIVERSAL, path owner_judgement).
- Independent re-read (separate process, minutes after the cycle):
  fresh memora GET 200 UNIVERSAL (created 2026-12-02T08:11:03,
  marker + phrase present, id matches, namespace agrees with the
  write step); artifact re-derived server-side (90,932 B, sha256
  `cdc05e0e…`, 28/28, 27 steps, summed step time 2616.2 ms, scope
  trace and created_at agreement confirmed). VERIFY PASS, exit 0.
  (First re-read attempt hit a shell-quoting bug in my own one-liner
  before the script ran — no live effect; the retry as a transferred
  script ran clean. The cycle itself was untouched.)

## Post-flight

- 2026-12-02T08:12:19Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200.
  Fresh record GET confirms scope UNIVERSAL, created
  2026-12-02T08:11:03. Nothing else changed by Muse 15.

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
  change) / tested YES (28/28 checks + independent re-read VERIFY
  PASS) / merged NO / deployed N/A / production-verified NO (merge +
  coordinator ruling owed).

— Muse 15
