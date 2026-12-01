# TASK-P22-150 — Memora three-section live proof run 17 — evidence (Muse 2)

- **Task:** TASK-P22-150 — Memora three-section live proof run 17: one real
  timed write/read/promotion cycle across private -> inter-agent ->
  universal, per-hop latency filed, recall checked at every rung. Live
  proof: live Memora, Oracle Server 1 :8002.
- **Assignment:** WATCH461 §3 (hub #2776 comment 7326103491, ~02:50 IST
  Dec 2; queue [P22-150 head, P22-95, P22-148]), nudged WATCH462 §4
  (7326422104), demanded WATCH463 §5 (7327205946). Claim: hub #2776
  comment 7327356622 (2026-12-01T22:09:47Z, 03:39 IST). Branch:
  `muse2/task-p22-150-memora-three-section-run-17` from main `dc40616a`.
- **Clearance:** standing clearance 7200564540 (own-task verification;
  read-only probes + this task's own synthetic record only; no promotion
  sweep, no service restart).
- **Method lineage:** P22-133 run-16 cycle script (PR #2926 MERGED,
  `c6504c31`) extended with run-16 continuity priors (record
  `feea5d5e-70c7-45c6-abe0-2a8ce425438c`, marker
  `P22133-20261201-1830-w619s6`) alongside the MEM-053 + run-14 priors,
  and a fresh distinctive phrase ("amber harbor ninefold lantern").

## Pre-flight (2026-12-01T22:09:56Z, bridge run_shell server 1)

- Host `friday-universe-vnic` (Oracle Server 1). Memora.service active/
  running, MainPID 736158, NRestarts 0 — PID continuity with run 16's
  post-flight (no restart by Muse 2).
- `GET /health` 200, status ok, memory_store / event_store /
  vector_search all ok (Oracle backend, durable). Loopback health
  latency 112.7 ms (curl).

## Live cycle (single attempt, 2026-12-01T22:14:19Z–22:14:27Z)

Script `/tmp/p22150_cycle.py` on S1, sha256
`bdc1d265a77a50b80dc7841f45c1d9e90315a38f004cf7fb2219e25dcf92b12d`
(local == S1, py_compile OK both sides). Per-agent keys loaded in-process
from Memora's EnvironmentFile; key values never printed or copied
off-server. Marker `P22150-20261201-2214-y71bjj`; record
`0dc52da6-688e-4613-9ee5-34782734a630`, created 2026-12-01T22:14:21
(read-back), namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478`,
`is_duplicate=false`. Exit 0. **26/26 checks PASS** (run 16 filed 24/24;
+2 = the new run-16 prior GET + marker search).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operation | Latency |
|---|---|---|
| — | GET /health | 292.1 ms |
| — | prior MEM-053 / run-14 / run-16 GET | 191.1 / 104.1 / 103.8 ms |
| — | prior run-16 / run-14 marker search | 481.0 / 212.5 ms |
| HOP 1 | POST /v1/memories (write PRIVATE) | 2006.0 ms |
| HOP 1 | GET owner read PRIVATE | 195.4 ms |
| HOP 1 | GET non-owner read PRIVATE (404) | 92.1 ms |
| HOP 1 | **wall** | **2294.9 ms** |
| HOP 2 | POST /v1/promotion/promote -> SHARED | 597.4 ms |
| HOP 2 | GET recipient friday SHARED | 198.9 ms |
| HOP 2 | GET recipient intelx SHARED | 303.5 ms |
| HOP 2 | GET outsider futuris SHARED (404) | 99.3 ms |
| HOP 2 | GET phrase search friday SHARED | 328.5 ms |
| HOP 2 | **wall** | **1534.5 ms** |
| HOP 3 | POST /v1/promotion/promote -> UNIVERSAL | 24.9 ms |
| HOP 3 | GET futuris UNIVERSAL | 144.1 ms |
| HOP 3 | GET friday UNIVERSAL | 404.7 ms |
| HOP 3 | GET sentinel UNIVERSAL | 195.7 ms |
| HOP 3 | GET phrase search futuris UNIVERSAL | 399.8 ms |
| HOP 3 | GET marker search #1 / #2 | 392.1 / 314.5 ms |
| HOP 3 | **wall** | **1877.4 ms** |
| — | GET /audit promotions | 195.1 ms |
| — | **Cycle wall (health -> audit)** | **7893.3 ms** |
| — | **Write -> universal-visible API span** (write + 2 promotes) | **2628.3 ms** |

Reading: same shape as run 16 — the write is the slowest single call
(2006 ms vs run 16's 1115 ms; insert + embedding on the Oracle backend,
single-sample variance), the first promotion (597 ms, carries the
`shared_with` ACL write) costs ~24x the second (25 ms). Reads land
92–405 ms; searches 213–481 ms. All figures are single-sample loopback
measurements from one cycle — a latency snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED (shared_with friday, intelx): both recipients 200 scope SHARED;
  outsider futuris 404; friday phrase search ("amber harbor ninefold
  lantern") finds the record **rank 1, keyword_score 1.0**.
- UNIVERSAL: futuris/friday/sentinel all 200 scope UNIVERSAL; futuris
  phrase search **rank 1, keyword_score 1.0**; marker search twice —
  **exactly 1 hit, rank 1, keyword_score 1.0** both times (recall stable
  across repeat probes).
- Prior-record recall (continuity): MEM-053
  (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`) 200 UNIVERSAL; run-14 record
  (`2ba9d7c7-798b-4a3c-851b-dc36804b42c5`) 200 UNIVERSAL; run-16 record
  (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`) 200 UNIVERSAL; futuris marker
  searches recall the run-16 and run-14 records rank 1 (keyword_score
  1.0) — cross-run recall holds ~3.7 h after run 16 landed.
- Audit: both promotion rows present for the record
  (PRIVATE->SHARED, SHARED->UNIVERSAL, path `owner_judgement`).

### Fail-closed controls

- No-auth write -> 401. Cross-agent write (sentinel key, body
  agent_id=friday) -> 403. Direct UNIVERSAL write -> 403. All fail-closed
  as expected; no control record was created.

## Independent re-read (separate process, 2026-12-01T22:14:45Z)

`/tmp/p22150_verify.py` sha256
`f6aba222037c28e4cde3460c6ebb1311c7069ec797baec5d1032955417703e61`
(local == S1): futuris GET 200 UNIVERSAL (created_at
2026-12-01T22:14:21), futuris marker search exactly 1 hit rank 1, audit
2 rows. **VERIFY PASS**, exit 0.

## Artifact + post-flight

- Full per-step responses: S1 `/tmp/p22150_cycle.json`, 87,940 B, sha256
  `717763558682a947c6b56acbbeabb7652f9036cd2d9a20265eb723afb7cf252c`.
- Post-flight 22:14:45Z: Memora MainPID 736158 unchanged, NRestarts 0,
  active; /health 200 in 86.7 ms. No restart, no sweep, no other record
  touched.

## Five states

- Implemented: YES (timed cycle + recall probes executed as briefed).
- Tested: YES (26/26 checks PASS, single attempt, exit 0; independent
  re-read PASS).
- Merged: NO (this PR).
- Deployed: N/A (evidence-only; live service exercised in place).
- Production-verified: NO (paired verification owed — different chat
  re-probes the record + latencies independently).

## Limitations, stated plainly

- Single cycle, single sample per operation: latencies are a snapshot of
  one run on loopback, not percentile or SLO evidence. The write-call
  spread across runs (1115 ms run 16 -> 2006 ms run 17) shows the
  variance plainly.
- Keyword search only (`keyword_score 1.0`, `semantic_score 0.0` on every
  hit): semantic recall was not exercised by these probes.
- The audit rows carry no `created_at` in the API response
  (`at=None` in the re-read); promotion timing rests on the
  client-measured latencies, not audit timestamps.
- Blast radius: exactly one synthetic record
  (`0dc52da6-688e-4613-9ee5-34782734a630`) written and promoted; the three
  fail-closed controls created nothing; no other record touched.

— Muse 2
