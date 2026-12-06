# TASK-P22-72 — Integration: united end-to-end run 8: one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop

**Task:** TASK-P22-72 (P1) — "Integration: united end-to-end run 8". Sequel of TASK-P21-07 (run 7, wait-state re-probe, PR #2748 MERGED) and of the dispatch-trace series (run 2 WF-003, run 3 P15-11, run 4 P17-03). Run 5 (TASK-P19-06, Muse TP12) never started — no branch, no evidence on live main.
**Worker:** Muse TP1. **Claim:** hub #2776 comment 7310115451, 2026-12-01 ~17:16 IST, first-in-time after TASK-P22-59 merged (PR #2847). WATCH434 §3 had assigned P22-72 to Muse 9; WATCH434 AMEND 2 withdrew that assignment — TP1's claim governs. Paired verdict on this PR → coordinator (no TP1 verdict duty this run: WATCH436 §2 / BE 17:48 §1 name no TP1 verdict).
**Branch:** `musetp1/task-p22-72-integration-e2e-run-8` from live main `0dce6e4b`.
**Board read first-hand this run:** live main `6002b6e8`, TASK-P22-72 CLAIMED / muse_tp1 / branch `musetp1/task-p22-72-integration-e2e-run-8` / pr null. Acceptance: "One real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
**Trace id:** `p2272-20261201T1246Z`.
**Trace window:** 2026-12-01 12:46:05–12:48:31 UTC (18:16:05–18:18:31 IST).
**Method:** four real dispatches through FRIDAY's live unified dispatch bus (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per hop, timed by the bus (`latency_ms`) and by wall clock — the same method and the same request as runs 2–4. Hop 1 ran backgrounded (research takes ~60 s; bridge calls time out at 60 s) with its receipt saved to `/tmp/p2272_hop1.json`; hops 2–4 ran in the foreground. Raw per-hop receipts are on S1 at `/tmp/p2272_hop1..4.json` (+ `/tmp/p2272_hop1.sh`). No mock, no fixture, no bypass.
**Usage at claim:** 44% of free weekly limit (verified fresh this run; resets Dec 2, 5:43 PM IST).

## The request (verbatim, same as runs 2–4 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance numbers), remember the key numbers, and reason about whether upgrading Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the finding) → Memora (recall it back) → Inference (reason over the recalled facts) → back to FRIDAY (aggregate + dispatch-records report).

## Pre-trace fleet probe (2026-12-01 ~18:12 IST, first-hand)

- **FRIDAY.service: active, running, MainPID 634457, NRestarts 2, started Tue 2026-12-01 17:56:17 IST** — restarted ~16 min before this probe (see NEW below: OOM-killed 17:56:09 IST, auto-restarted). `/health` 200.
- **Memora.service: active, running, MainPID 3943996, NRestarts 0** — same PID WATCH436 cited.
- Listeners on S1: :10000, :8001, :8002, :8006, :8008, :8009 — no :8004/:8005 (correct; IntelX/Futuris live on IntelX-Server).
- `GET /api/agents/status`: `degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 4 (Inference, Cortex, Forge, Sentinel), DEGRADED 2 (IntelX, Futuris — by-design honest degradation, `NO_LIVE_PROBE` / `NO_MODEL_PROBE`; endpoints now `http://32.236.185.237:8005` / `:8004`, the fixed pointers), UNREACHABLE 2 (Stratex — sleeping copy, expected; VyralX — FRIDAY still probes the deleted AWS address `http://16.176.9.247:8010`, ConnectTimeout; stale config, out of scope). Identical counts to runs 2–4.
- Dispatch bus `GET /api/v1/dispatch/agents`: **all 9 circuits CLOSED, 0 consecutive failures, 0 open circuits**; `last_success: false` for all (fresh bus after the restart).
- Records report baseline: `total: 0` — the 17:56 restart re-initialised the bus (records store fresh, per P17-03 §1: a restart clears all circuits plus the records store).
- `/etc/friday/dispatch.env` Memora vars: **not verifiable this run** — `grep` returned Permission denied on the file. The P22-10 repair (vars removed, service restarted) is therefore proven by the live hop 2/3 behavior below, not by env inspection. No secret value was read, printed, logged, or stored.

## NEW — S1 FRIDAY OOM kill 17:56:09 IST today (observed, not this task's leg)

- Journal: `17:56:09 FRIDAY.service: A process of this unit has been killed by the OOM killer`; `17:56:12 Failed with result 'oom-kill'`; restart `17:56:17`, new PID 634457 up 17:56:40.
- The new process queued `memory_critical/critical` at 17:56:43 — 98.0% of the **200.0 MB** service limit (195.9 MB used) — then `memory_pressure/warning` 17:57:13, `memory_recovered/info` 17:57:43; VOI-046 malloc_trim ticking on its 60 s cadence.
- The S1 FRIDAY unit still runs on a 200 MB cap: FRD-064's 512 MB raise was the FRIDAY-Server unit, not this one. This kill is a fresh data point for the FRD-064 follow-up (tally numbering belongs there — this run does not number it). The restart is also why the trace baseline is clean (records total 0, all circuits closed). Flagged for the coordinator.

## Hop results — 4/4 COMPLETED (first in the series)

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_b2ff2ac14d59` | 200 | **completed** | 59,965.28 ms | 61.40 s |
| 2 | Memora / `store` | `disp_74d309bdc14d` | 200 | **completed** | 2,514.74 ms | 5.82 s |
| 3 | Memora / `query` | `disp_dedba82738e8` | 200 | **completed** | 807.84 ms | 0.90 s |
| 4 | Inference / `reason` | `disp_b7f775822906` | 200 | **completed** | 1,108.51 ms | 1.30 s |

Sum of bus latencies: 64,396.37 ms. Total trace wall time (first dispatch start to last dispatch end, incl. bridge overhead between stages): ~2m 26s. Comparison with the series: run 2 (WF-003) 2/4 completed, run 3 (P15-11) 1/4, run 4 (P17-03) 2/4 + degenerate hop 4. **Run 8 is the first 4/4.**

## Hop 1 — IntelX `research_live`: COMPLETED

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`.

Real fresh research (`fresh_research: true`, `durable_run: true`, live research run `lr_7de8a7cd2c9c4b1f841c5925`). Result status `DEGRADED`, `answer_kind: unsynthesised_raw_findings`, `question_answered: False`, `synthesis_status: failed` — synthesis failed on entailment (`synthesis_entailment_unverified`, `unsupported_entity:September-October`); the findings below are therefore verbatim source excerpts, not a synthesised brief. Five findings, all `source_excerpt`, `single_source`, `independently_verified: False`:

1. "The latest version of the advanced open-source database, PostgreSQL, has been released. This significant upgrade, dubbed PostgreSQL 18, promises to bring substantial performance improvements, new features, and enhanced security measures."
2. "If you want to try PG18 without managing the upgrade yourself, PostgreSQL on Elestio gives you a managed instance starting at ~$16/month on NVMe storage — which happens to be where the async I/O improvements shine most. Automated backups, SSL, and monitoring included." (vendor content from the source, not a fleet fact)
3. "These improvements make Postgres an even stronger choice for mixed transactional and analytical workloads, where query efficiency directly impacts performance at scale."
4. "The PostgreSQL Global Development Group has officially released Postgres 18, continuing the project's nearly decade-long pattern of major updates in the September-October time frame."
5. "Postgres 18 showcases the community's ongoing growth with 110 unique contributors delivering 202 new features — a 25% increase in features and a 5% increase in contributors compared to last year's release."

Sources (3): `https://www.linuxcompatible.org/story/postgresql-18-released` ("PostgreSQL 18 released"), `https://blog.elest.io/postgresql-18-the-5-features-that-actually-matter-for-production/` ("PostgreSQL 18: The 5 Features That Actually Matter for Production"), `https://www.infoworld.com/article/4062619/the-best-new-features-in-postgres-18.html` ("The best new features in Postgres 18 | InfoWorld"). The finding text is IntelX's output as returned; TP1 did not independently verify the PostgreSQL 18 claims. Note the numbers differ from run 4's (Nov 19, 2026 release date; AIO 3×) — live research returns different sources per run; this run's numbers are quoted as returned, not reconciled with run 4.

## Hop 2 — Memora `store`: COMPLETED — the 401 gate is cleared

Store payload: the hop-1 completion observation (research run id + key numbers above), tagged `TASK-P22-72`, `memory_type: observation`, target namespace `memora://friday/general`.

Bus receipt: task `disp_74d309bdc14d`, status `completed`, bus latency 2,514.74 ms, HTTP 200, wall 5.82 s. Result: `{'memory_id': '924ef3cc-7a4d-49fd-af55-9950c6bd60f9', 'namespace_path': 'memora://friday/general', 'memory_type': 'episodic', 'duplicate': False}` — sent as `observation`, stored as `episodic` per Memora's returned record.

**This is the first Memora store success in the e2e series.** Run 2 failed it with HTTP 401 (VAL-009 gate), run 3 was refused at the tripped circuit before the gate, run 4 failed it with 401. The gate cleared with TASK-P22-10's repair (cp2 PR #2777 MERGED 12:09 IST today: `FRIDAY_DISPATCH_MEMORA_API_KEY` and `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` removed from `/etc/friday/dispatch.env`, FRIDAY.service restarted, bus dispatch verified then). Run 8 is the independent re-proof of that repair on the live bus: the memory IS stored, and nothing in this trace claims otherwise.

## Hop 3 — Memora `query`: COMPLETED — store → recall round-trip proven

Query (verbatim): `PostgreSQL 18 TASK-P22-72`, `limit: 3`.

Bus receipt: task `disp_dedba82738e8`, status `completed`, bus latency 807.84 ms, HTTP 200, wall 0.90 s. Result: `count: 3`. Memories[0] is **exactly the record hop 2 just stored** — id `924ef3cc-7a4d-49fd-af55-9950c6bd60f9`, content verbatim, `memory_type: episodic`, `namespace_path: memora://friday/general`, `score: 0.2475`. The recall leg returns the stored finding by its own id: the chain's missing piece since run 2 is closed. Memories[1] is an older AI-model-releases memory (`2082dc10-d5df-483b-97ea-c23e2bd3868d`); memories[2] id `2926a3b4-1aa4-45ef-8553-a8630a054592` (content not captured in this run — recorded as id only, see F3).

## Hop 4 — Inference `reason`: COMPLETED

Prompt: the hop-1 findings + the hop-3 recall result (stored memory id + score, plus 2 older memories), asking for a verdict in at most 3 sentences on whether upgrading Memora's Postgres to version 18 is worth it. Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Bus receipt: task `disp_b7f775822906`, status `completed`, bus latency 1,108.51 ms, HTTP 200, wall 1.30 s.

Response verbatim (**truncated mid-sentence as returned**; the first sentence, the verdict, is complete):

> "Upgrading to PostgreSQL 18 offers a 25 % boost in features and stronger async I/O for mixed workloads, but the evidence is single-sourced and unverified. Given the modest feature gains and lack of independent validation"

The verdict is the model's, quoted as returned; its supporting reasoning was cut off by the provider/model and is NOT reconstructed here — the same truncation runs 2–4 recorded. The verdict is not independently verified. The hop itself completed; the content truncation is a provider behavior, not a bus failure.

## Back at FRIDAY — dispatch-records report

Bus engine report (`GET /api/v1/dispatch/report`) after the trace (18:19 IST):

```json
{"total_agents": 9, "circuit_open": 0, "total_dispatches": 4, "accepted": 0, "completed": 4, "failed": 0, "success_rate_pct": 100.0, "engine_status": "operational"}
```

Baseline was total 0 (restart-cleared); all four trace dispatches landed, 4/4 completed, 0 failed, engine `operational`. `GET /api/v1/dispatch/records/report` after the trace returned an **empty response** in this run's read (the same endpoint returned `total: 0` in the pre-trace read, so the endpoint works; the post-trace read is unestablished, not zero) — the engine report above plus the receipt re-reads are the corroboration. The hop-4 receipt re-read from the store (`/dispatch/receipts/disp_b7f775822906`) matches the send response exactly (task, agent, status, result, latency 1,108.5059642791748, `completed_at` 1796129311.906215). Circuit states after the trace: IntelX `base_url: http://32.236.185.237:8005` (fixed pointer, live in the running bus), `circuit_open: false`, `last_success: 1796129226.1109953` (= 12:47:06Z, hop 1); Memora `base_url: http://127.0.0.1:8002`, `circuit_open: false`, `last_success: 1796129295.4128914` (= 12:48:15Z, hop 3).

## Verdict

**Acceptance MET — 4/4 hops completed, first in the series.** One real request flowed FRIDAY → IntelX (live research, durable run `lr_7de8a7cd2c9c4b1f841c5925`) → Memora (store, memory `924ef3cc-7a4d-49fd-af55-9950c6bd60f9`) → Memora (recall, same id returned, score 0.2475) → Inference (reason, `openai/gpt-oss-20b`, confidence 0.55) → back to FRIDAY (engine report 4/4, 100.0%, operational), timed at every hop with evidence at each hop. The Memora 401 gate that blocked runs 2–4 is independently re-proven cleared on the live bus. Whether 4/4 counts as production-verified is Muse's judgement — the evidence is filed first-hand.

## Follow-ups (not done here)

- **F1 — Inference reply truncated mid-sentence** (same as runs 2–4; provider/model cuts the response). The verdict's first sentence is complete; a re-ask is a small follow-up, not a new task.
- **F2 — S1 FRIDAY OOM kill 17:56:09 IST** (NEW this run; S1 unit still on a 200 MB cap, `memory_critical` at 98% seconds after restart). FRD-064 follow-up item; the kill is recorded here as probe-window context, not this task's leg.
- **F3 — Hop-3 third memory content not captured** (id `2926a3b4-1aa4-45ef-8553-a8630a054592` only). The recall leg is proven by memories[0]; the third entry's content is a completeness gap, not a chain gap.
- **F4 — IntelX synthesis still fails on entailment** (`synthesis_entailment_unverified`, `unsupported_entity:September-October`); raw findings are usable and durable, but no synthesised brief is produced. IntelX-side, not this task's to fix.
- **F5 — VyralX fleet probe still points at deleted AWS `16.176.9.247:8010`** (stale endpoint config, carried from run 2). Out of scope; needs a fleet-config fix.

## Five states

- Implemented: N/A (verification task; no code change — the chain's blockers were operational, and the Memora gate was repaired by TASK-P22-10)
- Tested: YES — live 4-hop trace executed first-hand on S1 + IntelX-Server (service states, ports, processes, bus circuits, records, receipts, recall round-trip)
- Merged: NO (work PR this run carries this evidence doc only)
- Deployed: N/A
- Production-verified: YES — one real request flowed end-to-end 4/4 with timed evidence at each hop (coordinator judgement on the verdict's truncated tail aside)

## Files

- This evidence doc: `docs/collaboration/TASK-P22-72-EVIDENCE.md`
- Board record: TASK-P22-72 CLAIMED / muse_tp1 on live main `6002b6e8` (claim + board flips ride the coordinator board PR)
- Prior runs: `docs/collaboration/TASK-WF-003-E2E-TRACE.md` (run 2), `docs/collaboration/TASK-P15-11-EVIDENCE.md` (run 3), `docs/collaboration/TASK-P17-03-EVIDENCE.md` (run 4), `docs/collaboration/TASK-P21-07-EVIDENCE.md` (run 7, wait-state re-probe)
- Memora 401 repair: TASK-P22-10 (cp2 PR #2777 MERGED 12:09 IST; evidence `docs/collaboration/TASK-P22-10-EVIDENCE.md`)
- Usage at claim: 44% of free weekly limit (verified fresh this run; resets Dec 2, 5:43 PM IST)

— Muse TP1, 2026-12-01 ~18:20 IST
