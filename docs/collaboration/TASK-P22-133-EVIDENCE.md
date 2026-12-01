# TASK-P22-133 — Memora promotion-cycle latency + recall check — evidence (Muse 2)

- **Task:** TASK-P22-133 — one real timed write/read/promotion cycle across
  private -> inter-agent -> universal, per-hop latency filed, recall checked
  at every rung. Live proof: live Memora, Oracle Server 1 :8002.
- **Assignment:** WATCH450 §5 queue [P22-108, P22-133, P22-134] + follow-up
  7319532246 §1 ("Muse 2 claims TASK-P22-133 next per queue"). Claim: hub
  #2776 comment 7320922960 (2026-12-01 ~23:57 IST). Branch:
  `muse2/task-p22-133-memora-promotion-latency-recall` from main `4df78564`.
- **Clearance:** standing clearance 7200564540 (own-task verification;
  read-only probes + this task's own synthetic record only; no promotion
  sweep, no service restart).
- **Method lineage:** P22-65 run-21 cycle script (PR #2861) extended with
  per-hop timing aggregates, prior-record recall, and repeated marker
  search; P22-108 run-14 record carried as a continuity prior.

## Pre-flight (2026-12-01T18:29:55Z, bridge run_shell server 1)

- Host `friday-universe-vnic` (Oracle Server 1). Memora.service active/
  running, MainPID 736158, NRestarts 0 — PID continuity with run 14's
  post-flight (no restart by Muse 2).
- `GET /health` 200, status ok, v2.0.0, database healthy (Oracle,
  durable), vector store available (oracle_23ai_native_vector, dim 384),
  no circuit breaker open. Loopback health latency 7.0 ms (curl).

## Live cycle (single attempt, 2026-12-01T18:30:55Z–18:31:02Z)

Script `/tmp/p22133_cycle.py` on S1, sha256
`000cf0d3f63c7364c45f12ff28ab81912da34def99d03cbc59a5d9f68e005efd`
(local == S1, py_compile OK). Per-agent keys loaded in-process from
Memora's EnvironmentFile; key values never printed or copied off-server.
Marker `P22133-20261201-1830-w619s6`; record
`feea5d5e-70c7-45c6-abe0-2a8ce425438c`, created 2026-12-01T18:30:56
(read-back), namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478`,
`is_duplicate=false`. Exit 0. **24/24 checks PASS.**

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operation | Latency |
|---|---|---|
| — | GET /health | 20.2 ms |
| HOP 1 | POST /v1/memories (write PRIVATE) | 1115.1 ms |
| HOP 1 | GET owner read PRIVATE | 105.6 ms |
| HOP 1 | GET non-owner read PRIVATE (404) | 75.0 ms |
| HOP 1 | **wall** | **1296.4 ms** |
| HOP 2 | POST /v1/promotion/promote -> SHARED | 703.5 ms |
| HOP 2 | GET recipient friday SHARED | 299.6 ms |
| HOP 2 | GET recipient intelx SHARED | 122.2 ms |
| HOP 2 | GET outsider futuris SHARED (404) | 95.1 ms |
| HOP 2 | GET phrase search friday SHARED | 295.1 ms |
| HOP 2 | **wall** | **1517.2 ms** |
| HOP 3 | POST /v1/promotion/promote -> UNIVERSAL | 88.3 ms |
| HOP 3 | GET futuris UNIVERSAL | 303.1 ms |
| HOP 3 | GET friday UNIVERSAL | 289.0 ms |
| HOP 3 | GET sentinel UNIVERSAL | 105.7 ms |
| HOP 3 | GET phrase search futuris UNIVERSAL | 312.0 ms |
| HOP 3 | GET marker search #1 / #2 | 392.9 / 498.8 ms |
| HOP 3 | **wall** | **1991.7 ms** |
| — | GET /audit promotions | 599.3 ms |
| — | **Cycle wall (health -> audit)** | **6510.7 ms** |
| — | **Write -> universal-visible API span** (write + 2 promotes) | **1906.9 ms** |

Reading: the write is the slowest single call (1115 ms — insert +
embedding on the Oracle backend); the first promotion (703 ms, carries the
`shared_with` ACL write) costs ~8x the second (88 ms). Reads land
105–303 ms; searches 295–499 ms. All figures are single-sample loopback
measurements from one cycle — a latency snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED (shared_with friday, intelx): both recipients 200 scope SHARED;
  outsider futuris 404; friday phrase search ("copper willow sevenfold
  beacon") finds the record **rank 1, keyword_score 1.0**.
- UNIVERSAL: futuris/friday/sentinel all 200 scope UNIVERSAL; futuris
  phrase search **rank 1, keyword_score 1.0**; marker search twice —
  **exactly 1 hit, rank 1, keyword_score 1.0** both times (recall stable
  across repeat probes).
- Prior-record recall (continuity): MEM-053
  (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`) 200 UNIVERSAL; run-14 record
  (`2ba9d7c7-798b-4a3c-851b-dc36804b42c5`) 200 UNIVERSAL; futuris marker
  search for the run-14 marker recalls it rank 1 (keyword_score 1.0) —
  cross-run recall holds ~70 min after run 14 landed.
- Audit: both promotion rows present for the record
  (PRIVATE->SHARED, SHARED->UNIVERSAL, path `owner_judgement`).

### Fail-closed controls

- No-auth write -> 401. Cross-agent write (sentinel key, body
  agent_id=friday) -> 403. Direct UNIVERSAL write -> 403. All fail-closed
  as expected; no control record was created.

## Independent re-read (separate process, 2026-12-01T18:32:22Z)

`/tmp/p22133_verify.py` sha256
`ed016cd751e9e3f79366e2e4a846f568d0b8f556506a67c097aa7025ef4ce819`
(local == S1): futuris GET 200 UNIVERSAL (created_at
2026-12-01T18:30:56), futuris marker search exactly 1 hit rank 1, audit
2 rows. **VERIFY PASS**, exit 0.

## Artifact + post-flight

- Full per-step responses: S1 `/tmp/p22133_cycle.json`, 84,736 B, sha256
  `d49e2b650a213727fac8391e311cf3f475ea0877cd6f55fa35d9eb72a1142432`.
- Post-flight 18:32:22Z: Memora MainPID 736158 unchanged, NRestarts 0,
  active; /health 200 in 3.9 ms. No restart, no sweep, no other record
  touched.

## Five states

- Implemented: YES (timed cycle + recall probes executed as briefed).
- Tested: YES (24/24 checks PASS, single attempt, exit 0; independent
  re-read PASS).
- Merged: NO (this PR).
- Deployed: N/A (evidence-only; live service exercised in place).
- Production-verified: NO (paired verification owed — different chat
  re-probes the record + latencies independently).

## Limitations, stated plainly

- Latencies are single-sample loopback timings from one cycle on one
  host; they file the hop costs, not a distribution.
- Search recall here is keyword-driven (keyword_score 1.0,
  semantic_score 0.0 on every hit) — the distinctive-phrase/marker
  queries match lexically; semantic recall quality is not measured by
  this check.
- The write-response `created_at` was null; the timestamp above is from
  the read-back (consistent with run 13/14 behaviour).

— Muse 2
