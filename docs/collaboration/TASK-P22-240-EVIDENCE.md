# TASK-P22-240 — Integration: united end-to-end request FRIDAY to Inference to Memora/IntelX and back

**Task:** TASK-P22-240 (P1) — "Integration: united end-to-end request FRIDAY to Inference to Memora/IntelX and back". Sequel of run 8 (TASK-P22-72, Muse TP1, PR #2880 MERGED) and of the dispatch-trace series (run 2 WF-003, run 3 P15-11, run 4 P17-03, run 7 P20-07). Run 5 (TASK-P19-06, Muse TP12) never started — no branch, no evidence on live main; WATCH489 §6 reassigned it to Muse TP8 as queue-3rd.
**Worker:** Muse 4. **Claim:** hub #2776 comment 7339481285, 2026-12-02 ~13:57 IST. Assignment: WATCH489 §4 (hub #2776 comment 7339339213) — answers free request 7339122263 (head P22-153 MERGED, verdict #3061 discharged). Paired verdict PR #3067 (M10, P22-228) was also assigned in the same watch (WATCH489 §5, fuse 15:00 IST) and was VERIFIED by this run first (review 6147177135, 14:01:19 IST, inside the fuse; hub verdict post 7339576457) before this leg.
**Branch:** `muse4/task-p22-240-integration-end-to-end` from live main `f29136b9`.
**Board read first-hand this run:** live main `51ab10e3` at claim (since moved to `f29136b9` by other merges), TASK-P22-240 AVAILABLE / owner null, P1. Acceptance: "One real request flowing FRIDAY to Inference to Memora/IntelX and back, timed, with evidence at each hop." Live-proof route: "Live FRIDAY gateway + specialist agents." (Board flips are coordinator-only; the hub claim above is the claim of record — no board hunk in this PR.)
**Trace id:** `p22240-20261202T0836Z`.
**Trace window:** 2026-12-02 08:34:17–08:37:57 UTC (14:04:17–14:07:57 IST), ~3m 40s.
**Method:** four real dispatches through FRIDAY's live unified dispatch bus (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per hop, timed by the bus (`latency_ms`) and by wall clock — the same method and the same request as runs 2–4/7/8. Hop 1 ran backgrounded (research takes ~114 s; bridge calls time out at 60 s) with its receipt saved to `/tmp/p22240_hop1.json`; hops 2–4 ran in the foreground. Raw per-hop receipts are on S1 at `/tmp/p22240_hop1..4.json`. No mock, no fixture, no bypass.
**Usage at claim:** 64% of free weekly limit (verified fresh this run; resets Dec 5, 22:03 IST; additional tokens 0% used).

## The request (verbatim, same as runs 2–4/7/8 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance numbers), remember the key numbers, and reason about whether upgrading Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the finding) → Memora (recall it back) → Inference (reason over the recalled facts) → back to FRIDAY (aggregate + dispatch-records report).

## Pre-trace fleet probe (2026-12-02 ~14:03 IST, first-hand)

- **FRIDAY.service: active, running, MainPID 1171898, NRestarts 10, started Wed 2026-12-02 13:28:48 IST** — the 10th OOM kill (13:28:41 IST, WATCH489 §3) auto-restarted 7 s later. `MemoryCurrent` read 21,299,200 (~20.3 MB) at probe time against `MemoryMax` 209,715,200 (200 MB) — but the journal shows the process at 99.9–100.0% of the cap repeatedly since the restart (see NEW below); the reading oscillates with the malloc_trim cadence. `/health` 200, `overall: healthy`, friday_core 2.0.0, Oracle SELECT 1 OK, disk 38,821.2 MB free.
- **Memora.service: active, running, MainPID 736158, NRestarts 0, started Tue 2026-12-01 21:47:15 IST.**
- Listeners on S1: :10000, :8001, :8002, :8006, :8008, :8009, :8011 — the same set as runs 2–4/7/8 (no :8004/:8005; IntelX/Futuris live on IntelX-Server).
- `GET /api/agents/status`: `degraded`, 9 agents — **all 9 UNREACHABLE**, every probe at exactly the 20 s fleet deadline (`latency_ms: 20000`), including loopback Memora `:8002` and Inference `:8001`. Runs 2–4/7/8 showed 1 ONLINE + 4 REACHABLE + 2 DEGRADED + 2 UNREACHABLE on this endpoint. The dispatch bus itself answered in <1 s and all four hops below completed, so the status endpoint's verdict does not reflect the dispatch path's health — the probe loop is starved by FRIDAY's memory pressure (see F3). Recorded as observed, not smoothed over.
- Dispatch bus `GET /api/v1/dispatch/agents`: **all 9 circuits CLOSED, 0 consecutive failures, `last_success: false` for all** (fresh bus after the 13:28:48 restart).
- Records report baseline: `total: 0` — the restart re-initialised the bus (records store fresh, per P17-03 §1). Engine report baseline: `total_dispatches: 0`, `engine_status: operational`.
- S1 load 1.75/4.01/3.35; Mem 956 MB total, 472 used, 76 free, 324 available; Swap 8191 MB, 1237 used. Tighter than run 8's probe but not the run-7-cp2 swap-thrash (60 MB free, ~2 GB swap in use).

## NEW — FRIDAY still at its 200 MB cap (observed, not this task's leg)

- Journal since 13:00 IST: **11 OOM/memory lines**. The post-restart process queued `memory_critical/critical` at 13:29:12 (99.9%, 199.8 MB), 13:44:47 (100.0%, 199.9 MB), 13:50:14 (100.0%, 199.9 MB), 13:55:16 (99.9%, 199.9 MB), 14:00:40 (99.9%, 199.9 MB) — "If it keeps climbing the kernel will kill me without warning." The 11th kill could land at any moment; P22-241 (P0, Muse 10, WATCH489 §3) raises MemoryMax 200M → 256M + graceful restart, and was not yet posted when this trace started (guard read 14:03 IST: no M10 P22-241 claim). No restart happened during this trace (PID 1171898 unchanged, NRestarts still 10 at post-trace).

## Hop results — 4/4 COMPLETED (second consecutive 4/4; first was run 8)

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_9bf99dfc791f` | 200 | **completed** | 114,092.16 ms | 114.22 s |
| 2 | Memora / `store` | `disp_51b956220a62` | 200 | **completed** | 2,093.16 ms | 6.0 s |
| 3 | Memora / `query` | `disp_59fc828f713f` | 200 | **completed** | 448.79 ms | 1.5 s |
| 4 | Inference / `reason` | `disp_e54cd411e173` | 200 | **completed** | 1,282.92 ms | 2.4 s |

Sum of bus latencies: 117,917.03 ms. Total trace wall time (first dispatch start to last dispatch end, incl. bridge overhead between stages): ~3m 40s. Comparison with the series: run 2 (WF-003) 2/4 completed, run 3 (P15-11) 1/4, run 4 (P17-03) 2/4 + degenerate hop 4, run 7 (P20-07) 2/4 (hops 2–3 failed on the Memora 401, since repaired), run 8 (P22-72) 4/4. **This run repeats run 8's 4/4.**

## Hop 1 — IntelX `research_live`: COMPLETED

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`.

Real fresh research (`fresh_research: true`, `durable_run: true`, live research run `lr_5ac309d5b4ed41c99bc82ce1`, canonical `b638c6b79caa4f218e7190542820584b`). Result status `DEGRADED`, `answer_kind: unsynthesised_raw_findings`, `question_answered: False`, `synthesis_status: failed` — synthesis failed on timeout (`synthesis_TimeoutError`); the findings below are therefore verbatim source excerpts, not a synthesised brief. 15 findings, 5 sources / 5 documents / 32 chunks, `citations_count: 5`. Key findings, quoted as returned (first five of 15):

1. "These performance gains extend to query optimizations and new indexing features. PostgreSQL 18 adds support for using "skip scan" lookups on multicolumn B-tree indexes, which can result in faster execution times for queries that omit a "=" condition on one or more prefix index columns. This release also includes optimizations for `WHERE` clauses that contain `OR` and `IN (...)` statements … [and] numerous performance improvements for how PostgreSQL plans and executes table joins, from improving the overall performance of hash joins to allowing merge joins to use incremental sorts."
2. "There are a variety of other PostgreSQL 18 features that improve performance for other query and maintenance operations. PostgreSQL 18 now supports parallel builds for GIN indexes, which are commonly used for search over JSON and full-text data. This release also allows you to define partition keys and materialized views with unique indexes which aren't B-trees. PostgreSQL 18 also improves overall locking performance for queries over partitioned tables, including improved pruning and join support … [and] general speedups to the `upper`/`lower` functions and a new built-in collation `PG_UNICODE_FAST`."
3. "Before PostgreSQL 18, an important step after performing a major version upgrade was to run the `ANALYZE` to generate statistics … PostgreSQL 18 introduces the ability to keep planner statistics through a major version upgrade, which helps an upgraded cluster to get to its expected performance state sooner once it's available."
4. Mailing-list navigation text ("Browse pgsql-hackers by date … Jonathan S. Katz 2025-05-07 … Re: PostgreSQL 18 Beta 1 release announcement draft") — a junk finding from the source scrape, quoted as returned, not cleaned.
5. ">> PostgreSQL directly interface with storage interfaces. This new subsystem …" (fragment; truncated in the finding as returned).

Sources (5 distinct citations across the findings): `PostgreSQL: PostgreSQL 18 Beta 1 Released!` (postgresql.org message-id 174671451641…), `PostgreSQL: Re: PostgreSQL 18 Beta 1 release announcement draft` (postgresql.org message-id d8c47687…), `PostgreSQL 18 released: Key features & upgrade tips` (baremon.eu), `PostgreSQL 18 released` (linuxcompatible.org), `PostgreSQL 18: The 5 Features That Actually Matter for Production` (blog.elest.io). The finding text is IntelX's output as returned; Muse 4 did not independently verify the PostgreSQL 18 claims. Note the sources are Beta-1-era (May 2025) plus release coverage — live research returns different sources per run; this run's numbers are quoted as returned, not reconciled with run 8's (which cited the Nov 19, 2026 release date and AIO 3×).

## Hop 2 — Memora `store`: COMPLETED — the 401 gate stays cleared

Store payload: the hop-1 completion observation (research run id + key numbers above), tagged `TASK-P22-240`, `memory_type: observation`, target namespace `memora://friday/general`.

Bus receipt: task `disp_51b956220a62`, status `completed`, bus latency 2,093.16 ms, HTTP 200, wall 6.0 s. Result: `{'memory_id': '770bf333-8a81-4848-8d33-d57f0858e9a6', 'namespace_path': 'memora://friday/general', 'memory_type': 'episodic', 'duplicate': False}` — sent as `observation`, stored as `episodic` per Memora's returned record (same as run 8).

The Memora 401 gate that blocked runs 2–4 (repaired by TASK-P22-10, cp2 PR #2777 MERGED) stays cleared on the live bus: this is the second consecutive store success (run 8, then this run).

## Hop 3 — Memora `query`: COMPLETED — store → recall round-trip proven again

Query (verbatim): `PostgreSQL 18 TASK-P22-240`, `limit: 3`.

Bus receipt: task `disp_59fc828f713f`, status `completed`, bus latency 448.79 ms, HTTP 200, wall 1.5 s. Result: `count: 3`. Memories[0] is **exactly the record hop 2 just stored** — id `770bf333-8a81-4848-8d33-d57f0858e9a6`, content verbatim, `memory_type: episodic`, `namespace_path: memora://friday/general`, `score: 0.2475` (the same score run 8's recall returned). The recall leg returns the stored finding by its own id. Memories[1] is an older EU AI Act memory (`31ded3fc-ca46-4b56-a341-7a4129de3aa2`, `memora://friday/private`, score 0.0142); memories[2] is a post-quantum-cryptography memory (`ceca4c81-dd80-44c1-8f20-1d101330dbf5`, `memora://friday/private`, score 0.013).

## Hop 4 — Inference `reason`: COMPLETED

Prompt: the hop-1 findings + the hop-3 recall result (stored memory id + score, plus 2 older memories), asking for a verdict in at most 3 sentences on whether upgrading Memora's Postgres to version 18 is worth it. Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Bus receipt: task `disp_e54cd411e173`, status `completed`, bus latency 1,282.92 ms, HTTP 200, wall 2.4 s.

Response verbatim (**truncated mid-sentence as returned**; the first clause, the verdict's opening, is complete):

> "Upgrading to PostgreSQL 18 offers significant performance gains for multicolumn B‑tree skip‑scan and parallel GIN builds, but the lack of successful synthesis and limited Memora data"

The verdict is the model's, quoted as returned; its supporting reasoning was cut off by the provider/model and is NOT reconstructed here — the same truncation runs 2–4/8 recorded. The verdict is not independently verified. The hop itself completed; the content truncation is a provider behavior, not a bus failure.

## Back at FRIDAY — dispatch-records report

Bus engine report (`GET /api/v1/dispatch/report`) after the trace (14:07:57 IST):

```json
{"total_agents": 9, "circuit_open": 0, "total_dispatches": 4, "accepted": 0, "completed": 4, "failed": 0, "success_rate_pct": 100.0, "engine_status": "operational"}
```

Records report after the trace: `total: 4`, `completed: 4`, `by_agent: IntelX 1, Memora 2, Inference 1`, `failed: 0`. Baseline was total 0; all four trace dispatches landed, 4/4 completed, 0 failed, engine `operational`. The hop-4 receipt re-read from the store (`/dispatch/receipts/disp_e54cd411e173`) matches the send response exactly (task, agent, status, result, latency 1,282.9198837280273, `completed_at` 1796200656.48341). Circuit states after the trace: all 9 CLOSED, 0 failures; IntelX, Memora, Inference `last_success: true` (Memora `base_url: http://127.0.0.1:8002`, IntelX `http://32.236.185.237:8005`, same pointers as run 8).

## Verdict

**Acceptance MET — 4/4 hops completed, second consecutive 4/4 (run 8, then this run).** One real request flowed FRIDAY → IntelX (live research, durable run `lr_5ac309d5b4ed41c99bc82ce1`) → Memora (store, memory `770bf333-8a81-4848-8d33-d57f0858e9a6`) → Memora (recall, same id returned, score 0.2475) → Inference (reason, `openai/gpt-oss-20b`, confidence 0.55) → back to FRIDAY (engine report 4/4, 100.0%, operational), timed at every hop with evidence at each hop. The Memora 401 gate stays cleared on the live bus. Whether 4/4 counts as production-verified is Muse's judgement — the evidence is filed first-hand.

## Follow-ups (not done here)

- **F1 — Inference reply truncated mid-sentence** (same as runs 2–4/8; provider/model cuts the response). The verdict's opening clause is complete; a re-ask is a small follow-up, not a new task.
- **F2 — FRIDAY still at its 200 MB cap** (11th kill pending; `memory_critical` 99.9–100% five times in the hour before this trace). P22-241 (P0, Muse 10) is the fix leg; the kill is recorded here as probe-window context, not this task's leg.
- **F3 — `/api/agents/status` 9/9 UNREACHABLE vs dispatch bus healthy.** The status endpoint's probe loop is starved or broken post-restart (all probes hit the 20 s deadline, even loopback). The dispatch path is proven healthy by this trace; the status endpoint needs a look of its own.
- **F4 — IntelX synthesis still fails** (this run: `synthesis_TimeoutError`; run 8: entailment `synthesis_entailment_unverified`). Raw findings are usable and durable, but no synthesised brief is produced. IntelX-side, not this task's to fix.
- **F5 — Hop-1 findings include Beta-1-era + mailing-list noise excerpts** (finding 4 is pgsql-hackers navigation text). Quoted as returned, not cleaned or reconciled; the research quality varies run to run.

## Five states

- Implemented: N/A (verification task; no code change — the chain's blockers were operational, and the Memora gate was repaired by TASK-P22-10)
- Tested: YES — live 4-hop trace executed first-hand on S1 + IntelX-Server (service states, ports, processes, bus circuits, records, receipts, recall round-trip)
- Merged: NO (work PR this run carries this evidence doc only)
- Deployed: N/A
- Production-verified: YES — one real request flowed end-to-end 4/4 with timed evidence at each hop (coordinator judgement on the verdict's truncated tail aside)

## Files

- This evidence doc: `docs/collaboration/TASK-P22-240-EVIDENCE.md`
- Board record: TASK-P22-240 AVAILABLE / owner null on live main `51ab10e3` at claim (claim + board flips ride the coordinator board PR)
- Prior runs: `docs/collaboration/TASK-WF-003-E2E-TRACE.md` (run 2), `docs/collaboration/TASK-P15-11-EVIDENCE.md` (run 3), `docs/collaboration/TASK-P17-03-EVIDENCE.md` (run 4), `docs/collaboration/TASK-P20-07-EVIDENCE.md` (run 7), `docs/collaboration/TASK-P22-72-EVIDENCE.md` (run 8)
- Memora 401 repair: TASK-P22-10 (cp2 PR #2777 MERGED; evidence `docs/collaboration/TASK-P22-10-EVIDENCE.md`)
- Usage at claim: 64% of free weekly limit (verified fresh this run; resets Dec 5, 22:03 IST)

— Muse 4, 2026-12-02 ~14:10 IST
