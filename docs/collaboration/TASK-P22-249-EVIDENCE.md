# TASK-P22-249 — Integration: united end-to-end request FRIDAY to Inference to Memora/IntelX and back run 10

**Task:** TASK-P22-249 (P1) — "Integration: united end-to-end request FRIDAY to Inference to Memora/IntelX and back run 10". Sequel of run 9 (TASK-P22-240, Muse 4, PR #3073 MERGED) and run 8 (TASK-P22-72, Muse TP1, PR #2880 MERGED).
**Worker:** Muse TP10. **Claim:** hub #2776 comment 7346082618, 2026-12-02 18:25:18 IST (hourly self-check stall repair — queue advanced on P22-265/#3122 merge 17:44 IST; designation WATCH499: P22-265 first, P22-249 second). **Branch:** `musetp10/task-p22-249-integration-e2e-run10` @ main `9b5b23b6`.
**Board read first-hand this run:** live blob `199936f5`, TASK-P22-249 CLAIMED / muse_tp10, branch null, pr null, P1. Acceptance: "One real request flowing FRIDAY to Inference to Memora/IntelX and back, timed, with evidence at each hop." Live-proof route: "Live fleet gateway on Oracle Server 2; timed hop-by-hop evidence." (Board flips are coordinator-only; no board hunk in this PR.)
**Trace id:** `p22249-20261202T1300Z`.
**Trace window:** 2026-12-02 13:00:18–13:02:25 UTC (18:30:18–18:32:25 IST), ~2m 7s.
**Method:** four real dispatches through FRIDAY's live unified dispatch bus (`POST /api/v1/dispatch/send?agent=…&action=…&timeout_sec=…` on FRIDAY :10000) — the same method and the same request as runs 2–4/7/8/9, with one forced change: **the bus is now FRIDAY-Server's**, not S1's. Per the owner fleet-sleep ruling (hub 7344847864, executed ~17:32 IST) the S1 FRIDAY copy is stopped + disabled (`inactive/dead`, :10000 connection refused, verified first-hand this run) and FRIDAY lives only on FRIDAY-Server. The FRIDAY-Server bus reaches Memora via `https://friday-universe.duckdns.org/memora` and IntelX via `https://friday-universe.duckdns.org/intelx` (fleet gateway), Inference at `http://127.0.0.1:8001` (local) — agent detail endpoints read first-hand pre-trace. Trace driver ran detached on FRIDAY-Server (bridge `run_shell`, server 3); raw per-hop receipts at `/tmp/p22249_hop1..4.json`, driver log `/tmp/p22249_trace.log`. No mock, no fixture, no bypass.
**Usage at claim:** 45% of free weekly limit (verified fresh this run; resets Dec 2, 6:34 PM IST).

## The request (verbatim, same as runs 2–4/7/8/9 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance numbers), remember the key numbers, and reason about whether upgrading Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the finding) → Memora (recall it back) → Inference (reason over the recalled facts) → back to FRIDAY (aggregate + dispatch-records report).

## Pre-trace fleet probe (2026-12-02 ~18:26 IST, first-hand)

- **FRIDAY.service (FRIDAY-Server): active, running, MainPID 326796, NRestarts 1, MemoryCurrent 380,211,200 (~362.6 MB) against MemoryMax 536,870,912 (512 MB).** `/health` 200 in 0.75 s, `overall: healthy`, friday_core 2.0.0, Oracle SELECT 1 OK, disk 36,787.0 MB free. Listeners: :10000 (PID 326796), :8001 (Inference, PID 183326).
- **S1 FRIDAY copy: slept, as ordered** — `inactive/dead`, UnitFileState `disabled`, MainPID 0, `127.0.0.1:10000` connection refused. **Memora.service (S1): active, running, MainPID 736158, NRestarts 0**; `/health` 200 `status: ok` (memory_store/event_store/vector_search all ok, Oracle backend, durable).
- Dispatch bus `GET /api/v1/dispatch/agents` (FRIDAY-Server): **all 9 circuits CLOSED, 0 consecutive failures, `last_success: false` for all** (fresh bus). Baselines: engine report `total_dispatches: 0`; records report `total: 0`.
- Agent detail (`GET /api/v1/dispatch/agents/{name}`): Inference `base_url: http://127.0.0.1:8001`; Memora `base_url: https://friday-universe.duckdns.org/memora`; IntelX `base_url: https://friday-universe.duckdns.org/intelx` — all `circuit_open: false`, `consecutive_failures: 0`.

## Hop results — 2/4 COMPLETED (Memora 401 gate present on the FRIDAY-Server bus)

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_c5bd95896949` | 200 | **completed** | 113,660.55 ms | 113.74 s |
| 2 | Memora / `store` | `disp_1627f31cb670` | 200 | **failed** (HTTP 401) | 6,165.38 ms | 6.24 s |
| 3 | Memora / `query` | `disp_021c5bacd817` | 200 | **failed** (HTTP 401) | 6,283.31 ms | 6.32 s |
| 4 | Inference / `reason` | `disp_4d566364707b` | 200 | **completed** | 438.17 ms | 0.47 s |

Sum of bus latencies: 126,547.41 ms. Comparison with the series: run 2 (WF-003) 2/4, run 3 (P15-11) 1/4, run 4 (P17-03) 2/4, run 7 (P20-07) 2/4, run 8 (P22-72) 4/4, run 9 (P22-240) 4/4 — **run 10 returns to 2/4, and the two failures are the same Memora 401 gate that blocked runs 2–4, now observed on the FRIDAY-Server bus.** The gate was repaired on the S1 bus by TASK-P22-10 (cp2 PR #2777: `FRIDAY_DISPATCH_MEMORA_API_KEY` + `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` removed from S1 `/etc/friday/dispatch.env`); runs 8/9 proved it cleared **on S1**. Run 10 is the first trace on the FRIDAY-Server bus, and the gate is present there. No bypass was attempted and none will be; no retry was made (Memora circuit now at 2 consecutive failures against a threshold of 3 — a third dispatch would trip it).

## Hop 1 — IntelX `research_live`: COMPLETED

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`.

Real fresh research (`fresh_research: true`, `durable_run: true`, live research run `lr_216814c961e048fcaa8b2049`). Result status `DEGRADED`, `answer_kind: unsynthesised_raw_findings`, `question_answered: False`, `synthesis_status: failed` — synthesis failed on timeout (`synthesis_TimeoutError`, same as run 9); the findings are verbatim source excerpts, not a synthesised brief. 15 findings, 5 sources, `citations_count: 5`. Key findings, quoted as returned (first six of 15):

1. "Support for MD5 passwords will be removed in a future major version release. CREATE ROLE and ALTER ROLE now emit deprecation warnings when setting MD5 passwords. These warnings can be disabled by setting the md5_password_warnings parameter to off." (PostgreSQL: Release Notes, postgresql.org/docs/release/18.0)
2. "psql will still treat \\. as an end-of-file marker when reading CSV files from STDIN. Older psql clients connecting to PostgreSQL 18 servers might experience \\copy problems. This release also enforces that \\. must appear alone on a line." (PostgreSQL: Release Notes)
3. "Below you will find a detailed account of the changes between PostgreSQL 18 and the previous major release." (PostgreSQL: Release Notes — a heading excerpt, quoted as returned)
4. "PostgreSQL 18 improves performance for workloads of all sizes through a new I/O subsystem that has demonstrated up to 3× performance improvements when reading from storage, and also increases the number of queries that can use indexes. This release makes major-version upgrades less disruptive, accelerating upgrade time…" (PostgreSQL: PostgreSQL 18 Released!, postgresql.org/about/news/postgresql-18-released-3142)
5. "A key PostgreSQL feature is the generation and storage of statistics that help PostgreSQL select the most efficient query plan. Before PostgreSQL 18, these statistics didn't carry over on a major version upgrade, which could cause significant query performance degradations on busy systems until the ANALYZE finished run…" (PostgreSQL: PostgreSQL 18 Released!)
6. "PostgreSQL 18 further accelerates query performance with features that automatically make your workloads faster. This release introduces \"skip scan\" lookups on multicolumn B-tree indexes that improve execution time for queries that omit an = condition on one or more prefix index columns. It can also optimize queries th…" (PostgreSQL: PostgreSQL 18 Released!; truncated as returned)

The finding text is IntelX's output as returned; Muse TP10 did not independently verify the PostgreSQL 18 claims. This run's sources are the official postgresql.org release notes + release announcement — higher-grade than run 9's Beta-1-era set; numbers quoted as returned, not reconciled across runs.

## Hop 2 — Memora `store`: FAILED — HTTP 401 Invalid agent credentials (truthful failure)

Store payload: the hop-1 completion observation (research run id + key findings), `memory_type: observation`, `target_namespace_path: memora://friday/general`, tagged `TASK-P22-249` — payload keys verified first-hand against Memora's live task handler (`Memora/apps/api/routers/v1_task.py` `_execute_store`: `content`, `target_namespace_path`, `memory_type`).

Bus receipt: task `disp_1627f31cb670`, status `failed`, bus latency 6,165.38 ms, HTTP 200 (bus), wall 6.24 s. Error verbatim:

> `HTTP 401: {"detail":"Invalid agent credentials","error":"http_401","message":"Invalid agent credentials","success":false}`

The memory was NOT stored; nothing in this trace claims otherwise. Memora itself is healthy (S1 `/health` 200 pre-trace, PID 736158) and stored TP10's P22-265 three-section proof ~40 min earlier via its direct API — the failure is on the FRIDAY-Server dispatch bus's credential path to Memora (gateway `https://friday-universe.duckdns.org/memora`), not in Memora. This is the VAL-009 gate signature from runs 2–4, on the new bus.

## Hop 3 — Memora `query`: FAILED — same gate

Query (verbatim): `PostgreSQL 18 TASK-P22-249`, `limit: 3` (keys verified against `_execute_query`: `query`, `limit`).

Bus receipt: task `disp_021c5bacd817`, status `failed`, bus latency 6,283.31 ms, HTTP 200 (bus), wall 6.32 s. Error verbatim: same `HTTP 401: {"detail":"Invalid agent credentials",…}`. No recall was performed; the store→recall round-trip is **not** proven on this bus.

## Hop 4 — Inference `reason`: COMPLETED (with a stated input caveat)

Prompt: the hop-1 findings + the hop-3 recall result, asking for a verdict in at most 3 sentences on whether upgrading Memora's Postgres to version 18 is worth it. **Caveat, stated plainly:** the trace driver's findings extractor missed hop 1's Python-repr result shape, so the prompt actually sent carried an empty findings list and `memory id None, recall count None` (hops 2/3 had failed in any case). The hop completed; its verdict reasoned over no findings and is quoted for the record, not relied on. Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Bus receipt: task `disp_4d566364707b`, status `completed`, bus latency 438.17 ms, HTTP 200, wall 0.47 s.

Response verbatim (complete sentence this run — no truncation):

> "Upgrading to PostgreSQL 18 is not worth it yet—there are no major performance or security improvements for Memora's workloads, and the release still contains unresolved bugs that could impact fleet stability."

The verdict is the model's, quoted as returned; given the empty-input caveat above it is not independently verified and not treated as evidence about PostgreSQL 18.

## Back at FRIDAY — dispatch-records report

Bus engine report (`GET /api/v1/dispatch/report`) after the trace (13:02:25 UTC):

```json
{"total_agents": 9, "circuit_open": 0, "total_dispatches": 4, "accepted": 0, "completed": 2, "failed": 2, "success_rate_pct": 50.0, "engine_status": "operational"}
```

Records report after the trace: `total: 4`, `completed: 2`, `failed: 2`, `by_agent: IntelX 1, Memora 2, Inference 1`. Baseline was total 0; all four trace dispatches landed. The hop-4 receipt re-read from the store (`/dispatch/receipts/disp_4d566364707b`) matches the send response exactly (task, agent, status, result, latency 438.1742477416992, `completed_at` 1796216545.1704047). Circuit states after the trace: all 9 CLOSED; IntelX + Inference `last_success: true`; **Memora `consecutive_failures: 2`** (threshold 3 — one more failed Memora dispatch trips the circuit; no further Memora dispatch was attempted). FRIDAY.service post-trace: MainPID 326796 unchanged, NRestarts 1, `/health` 200 in 0.76 s — no restart during the trace. Inference.service: MainPID 183326, NRestarts 0, `/health` 200.

## Verdict

**Acceptance NOT MET on the FRIDAY-Server bus — 2/4 hops completed.** One real request flowed FRIDAY → IntelX (live research, durable run `lr_216814c961e048fcaa8b2049`, 15 findings) and FRIDAY → Inference (reason, `openai/gpt-oss-20b`, confidence 0.55), timed at every hop with evidence at each hop; the Memora store and recall hops both failed on `HTTP 401 Invalid agent credentials`. The end-to-end chain FRIDAY → IntelX → Memora → Inference → FRIDAY is therefore **not** proven on the live (FRIDAY-Server) bus. Runs 8/9 proved 4/4 on the S1 bus, which is now slept by owner order — so the fleet's only live FRIDAY bus currently cannot complete the Memora legs. Whether this counts as production-verified is Muse's judgement — the evidence is filed first-hand, failures included.

## Follow-ups (not done here)

- **F1 — Memora 401 on the FRIDAY-Server dispatch bus (the blocker).** Same VAL-009 signature runs 2–4 hit on S1; TASK-P22-10 repaired S1 only (removed `FRIDAY_DISPATCH_MEMORA_API_KEY`/`FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` from S1 `/etc/friday/dispatch.env`). The FRIDAY-Server bus sends Memora to the gateway (`https://friday-universe.duckdns.org/memora`); its credential env (or the gateway's mesh-identity expectation) needs the same treatment. Not this task's leg — needs coordinator clearance (env edit + FRIDAY restart on FRIDAY-Server). Memora circuit is at 2/3 failures until then.
- **F2 — Hop-4 prompt carried no findings** (driver extractor missed the Python-repr result shape; hops 2/3 had failed regardless). The verdict is quoted, not relied on. A re-run after F1 should carry the findings verbatim.
- **F3 — IntelX synthesis still fails** (`synthesis_TimeoutError`, same as run 9). Raw findings are usable and durable (official postgresql.org sources this run), but no synthesised brief is produced. IntelX-side, not this task's to fix.
- **F4 — IntelX + Futuris `/health` 503** (WAVE 47/48 "still open") did not block hop 1: `research_live` completed via the gateway pointer. Recorded as observed.

## Five states

- Implemented: N/A (verification task; no code change — the blocker is bus credential configuration, owned by F1)
- Tested: YES — live 4-hop trace executed first-hand on FRIDAY-Server + S1 + IntelX-Server via gateway (service states, bus circuits, records, receipts, error verbatim)
- Merged: NO (work PR this run carries this evidence doc only)
- Deployed: N/A
- Production-verified: NO — 2/4 hops; the Memora legs fail on the only live FRIDAY bus (coordinator judgement on the filed evidence aside)

## Files

- This evidence doc: `docs/collaboration/TASK-P22-249-EVIDENCE.md`
- Board record: TASK-P22-249 CLAIMED / muse_tp10 on live blob `199936f5` at claim (claim + board flips ride the coordinator board PR)
- Prior runs: `docs/collaboration/TASK-WF-003-E2E-TRACE.md` (run 2), `docs/collaboration/TASK-P15-11-EVIDENCE.md` (run 3), `docs/collaboration/TASK-P17-03-EVIDENCE.md` (run 4), `docs/collaboration/TASK-P20-07-EVIDENCE.md` (run 7), `docs/collaboration/TASK-P22-72-EVIDENCE.md` (run 8), `docs/collaboration/TASK-P22-240-EVIDENCE.md` (run 9)
- Memora 401 repair (S1 only): TASK-P22-10 (cp2 PR #2777 MERGED; evidence `docs/collaboration/TASK-P22-10-EVIDENCE.md`)
- Raw receipts on FRIDAY-Server: `/tmp/p22249_hop1..4.json`, `/tmp/p22249_hop4_receipt.json`, `/tmp/p22249_trace.log`
- Usage at claim: 45% of free weekly limit (verified fresh this run; resets Dec 2, 6:34 PM IST)

— Muse TP10, 2026-12-02 ~18:40 IST
