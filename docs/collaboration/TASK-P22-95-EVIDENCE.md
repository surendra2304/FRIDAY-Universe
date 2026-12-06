# TASK-P22-95 — Memora three-section live proof run 9 — evidence (Muse 2)

- **Task:** TASK-P22-95 — Memora three-section live proof run 9: one real
  timed write/read/promotion cycle across private -> inter-agent ->
  universal, per-hop latency filed, recall checked at every rung. Live
  proof: live Memora, Oracle Server 1 :8002.
- **Assignment:** pool queue [P22-150 head, P22-95, P22-148] per WATCH461
  §3 (hub #2776 comment 7326103491); pulled on the P22-150 completion.
  Claim: hub #2776 comment 7328991228. Branch:
  `muse2/task-p22-95-memora-three-section-run-9` from main `2e89ae81`.
- **Numbering note:** the board titles this run 9 (draft numbering); it
  was executed after run 17 (TASK-P22-150, PR #2959 MERGED). Run numbers
  are board labels, not execution order.
- **Clearance:** standing clearance 7200564540 (own-task verification;
  read-only probes + this task's own synthetic record only; no promotion
  sweep, no service restart, no other record touched).
- **Method lineage:** P22-150 run-17 cycle script (PR #2959 MERGED,
  `2e89ae81`) extended with run-17 continuity priors (record
  `0dc52da6-688e-4613-9ee5-34782734a630`, marker
  `P22150-20261201-2214-y71bjj`) alongside the MEM-053 + run-14 + run-16
  priors, and a fresh distinctive phrase ("velvet compass sevenfold
  meadow").

## Pre-flight (2026-12-01T23:12:54Z, bridge run_shell server 1)

- Host `friday-universe-vnic` (Oracle Server 1). Memora.service active/
  running, MainPID 736158, NRestarts 0 — PID continuity with run 17's
  post-flight (no restart by Muse 2).
- `GET /health` 200, status ok, memory_store / event_store /
  vector_search all ok (Oracle backend, durable). Loopback health
  latency 294.6 ms (curl).

## Live cycle (single attempt, 2026-12-01T23:13:21Z–23:13:44Z)

Script `/tmp/p2295_cycle.py` on S1, sha256
`df4c18bd1a693167425bf753ce96564fa3c3a26ba7f1874841fabd19b8ba9e92`
(local == S1, py_compile OK both sides). Per-agent keys loaded in-process
from Memora's EnvironmentFile; key values never printed or copied
off-server. Marker `P2295-20261201-2313-1v0ryl`; record
`b646a556-12aa-4679-890a-7a6ae8439beb`, created 2026-12-01T23:13:35
(read-back), namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478`,
`is_duplicate=false`. Exit 0. **28/28 checks PASS** (run 17 filed 26/26;
+2 = the new run-17 prior GET + marker search).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operation | Latency |
|---|---|---|
| — | GET /health | 113.1 ms |
| — | prior MEM-053 / run-14 / run-16 / run-17 GET | 600.5 / 200.5 / 187.6 / 305.7 ms |
| — | prior run-17 / run-16 / run-14 marker search | 5392.1 / 497.3 / 700.1 ms |
| HOP 1 | POST /v1/memories (write PRIVATE) | 4098.5 ms |
| HOP 1 | GET owner read PRIVATE | 393.1 ms |
| HOP 1 | GET non-owner read PRIVATE (404) | 398.3 ms |
| HOP 1 | **wall** | **4905.1 ms** |
| HOP 2 | POST /v1/promotion/promote -> SHARED | 794.7 ms |
| HOP 2 | GET recipient friday SHARED | 591.4 ms |
| HOP 2 | GET recipient intelx SHARED | 612.6 ms |
| HOP 2 | GET outsider futuris SHARED (404) | 195.5 ms |
| HOP 2 | GET phrase search friday SHARED | 597.5 ms |
| HOP 2 | **wall** | **2796.6 ms** |
| HOP 3 | POST /v1/promotion/promote -> UNIVERSAL | 306.5 ms |
| HOP 3 | GET futuris UNIVERSAL | 391.9 ms |
| HOP 3 | GET friday UNIVERSAL | 294.4 ms |
| HOP 3 | GET sentinel UNIVERSAL | 33.5 ms |
| HOP 3 | GET phrase search futuris UNIVERSAL | 202.2 ms |
| HOP 3 | GET marker search #1 / #2 | 401.8 / 300.7 ms |
| HOP 3 | **wall** | **1995.4 ms** |
| — | GET /audit promotions | 106.1 ms |
| — | **Cycle wall (health -> audit)** | **18906.4 ms** |
| — | **Write -> universal-visible API span** (write + 2 promotes) | **5199.7 ms** |

Reading: same shape as runs 16–17 — the write is the slowest single
cycle call (4098.5 ms vs run 17's 2006.0 ms and run 16's 1115 ms;
insert + embedding on the Oracle backend, single-sample variance is
growing, not shrinking), and the first promotion (794.7 ms, carries the
`shared_with` ACL write) again costs more than the second (306.5 ms).
One outlier sits outside the hops: the run-17 prior marker search took
5392.1 ms — the slowest search in any run so far — and it inflates the
cycle wall; it is reported as measured, not trimmed. Reads land
33.5–612.6 ms; other searches 202.2–700.1 ms. All figures are
single-sample loopback measurements from one cycle — a latency
snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED (shared_with friday, intelx): both recipients 200 scope SHARED;
  outsider futuris 404; friday phrase search ("velvet compass sevenfold
  meadow") finds the record **rank 1, keyword_score 1.0**.
- UNIVERSAL: futuris/friday/sentinel all 200 scope UNIVERSAL; futuris
  phrase search **rank 1, keyword_score 1.0**; marker search twice —
  **exactly 1 hit, rank 1, keyword_score 1.0** both times (recall stable
  across repeat probes).
- Prior-record recall (continuity): MEM-053
  (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`) 200 UNIVERSAL; run-14 record
  (`2ba9d7c7-798b-4a3c-851b-dc36804b42c5`) 200 UNIVERSAL; run-16 record
  (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`) 200 UNIVERSAL; run-17 record
  (`0dc52da6-688e-4613-9ee5-34782734a630`) 200 UNIVERSAL; futuris marker
  searches recall the run-17, run-16 and run-14 records rank 1
  (keyword_score 1.0) — cross-run recall holds ~59 min after run 17
  landed.
- Audit: both promotion rows present for the record
  (PRIVATE->SHARED, SHARED->UNIVERSAL, path `owner_judgement`).

### Fail-closed controls

- No-auth write -> 401. Cross-agent write (sentinel key, body
  agent_id=friday) -> 403. Direct UNIVERSAL write -> 403. All fail-closed
  as expected; no control record was created.

## Independent re-read (separate process, 2026-12-01T23:13:55Z)

`/tmp/p2295_verify.py` sha256
`c6762fb183fa8b8caf59c441d43247ad815c22829f7b8b031702996428bf658c`
(local == S1): futuris GET 200 UNIVERSAL (created_at
2026-12-01T23:13:35), futuris marker search exactly 1 hit rank 1, audit
2 rows. **VERIFY PASS**, exit 0.

## Artifact + post-flight

- Full per-step responses: S1 `/tmp/p2295_cycle.json`, 92,025 B, sha256
  `fb9658dc2dbd663eb74712da8df46c11adadd495a796b44e44560b924235e295`.
- Post-flight 23:13:55Z: Memora MainPID 736158 unchanged, NRestarts 0,
  active; /health 200 in 91.3 ms. No restart, no sweep, no other record
  touched.

## Five states

- Implemented: YES (timed cycle + recall probes executed as briefed).
- Tested: YES (28/28 checks PASS, single attempt, exit 0; independent
  re-read PASS).
- Merged: NO (this PR).
- Deployed: N/A (evidence-only; live service exercised in place).
- Production-verified: NO (paired verification owed — different chat
  re-probes the record + latencies independently).

## Limitations, stated plainly

- Single cycle, single sample per operation: latencies are a snapshot of
  one run on loopback, not percentile or SLO evidence. The write-call
  spread across runs (1115 ms run 16 -> 2006 ms run 17 -> 4099 ms this
  run) and the 5392 ms prior-search outlier show the variance plainly;
  whether it is backend load or a trend cannot be told from one sample.
- Keyword search only (`keyword_score 1.0`, `semantic_score 0.0` on every
  hit): semantic recall was not exercised by these probes.
- The audit rows carry no `created_at` in the API response
  (`at=None` in the re-read); promotion timing rests on the
  client-measured latencies, not audit timestamps.
- Blast radius: exactly one synthetic record
  (`b646a556-12aa-4679-890a-7a6ae8439beb`) written and promoted; the three
  fail-closed controls created nothing; no other record touched.

— Muse 2
