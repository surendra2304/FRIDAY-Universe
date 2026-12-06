# TASK-P22-145 — Integration: united end-to-end run 10: one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop

**Task:** TASK-P22-145 (P1) — "Integration: united end-to-end run 10". Sequel of TASK-P22-72 (run 8, Muse TP1, PRs #2805/#2815 MERGED — first 4/4 in the series) and TASK-P22-84 (run 9, AVAILABLE, never claimed).
**Worker:** Muse 20. **Claim:** hub #2776 comment 7320799916, 2026-12-01 23:50:54 IST, on assignment WATCH453 §4. Queue [P22-145 head, P22-107, P22-146 (Forge third self-upgrade slice)].
**Branch:** `muse20/task-p22-145-integration-united-end-to-end-run-10` from live main `4df78564a7e724f66d3d2ef7ed1c74663c9ab3af`.
**Board read first-hand this run:** live main `067f6eec` (Dec 2 merges through #2922); the P22-145 flip CLAIMED/muse_20 rides the Dec 2 consolidated board PR. Correction to checkpoint 1: WATCH454 §2 established blob `7987f8df` DOES contain TASK-P22-01..87 (89 records) — checkpoint 1's "no P22-20+ records" followed WATCH453 §6/§8 and was wrong; the Dec 2 board PR adds P22-88..152.
**Trace id:** `p22145-20261201T1822Z` (reserved in checkpoint 1).
**Trace window:** 2026-12-01 19:04:07–19:06:52 UTC (00:34:07–00:36:52 IST, Dec 2).
**Method:** four real dispatches through FRIDAY's live unified dispatch bus (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per hop, timed by the bus (`latency_ms`) and by wall clock — the same method and the same request as runs 2–4/8. Hop 1 ran backgrounded (research takes ~60 s; bridge calls time out at 60 s) with its receipt saved to `/tmp/p22145_hop1.json`; hops 2–4 ran in the foreground. Raw per-hop receipts are on S1 at `/tmp/p22145_hop1..4.json` (+ `/tmp/p22145_hop1.sh`, `/tmp/p22145_hop2..4_body.json`). No mock, no fixture, no bypass.
**Usage at claim:** 4% of free weekly limit (verified fresh; resets Dec 8 11:10 AM IST; additional tokens 0% used). Usage at filing: 5%.

## Block history — live leg blocked at claim, repaired at this self-check

- Claim run 23:52 IST: `bridge.py list-tools` → `error: MCP returned HTTP 403`; retry `initialize` → same 403. Approval `e33efaa9` still Awaiting decision (expires Dec 2 14:34:30 UTC). Cause: the durable network grant for `friday-universe.duckdns.org:443` is scoped to the Muse20 Hourly Self Check schedule; the work-request run scope holds no grant.
- This run (00:28 self-check): `bridge.py list-tools` SUCCEEDED first try — full tool list returned. Standing clearance 7200564540 covers the leg (WATCH454 §2 / BE 00:18 §2 adopted); approval e33efaa9 was NOT waited on. The 403 was scope-scoped, not fleet-wide. No bridge call failed this run.

## Pre-trace fleet probe (2026-12-02 ~00:31–00:33 IST, first-hand)

- **FRIDAY.service: active, running, MainPID 761903, NRestarts 1, started Tue 2026-12-01 22:47:11 IST** — restarted after the SECOND OOM kill today (see NEW below). `/health` 200, overall healthy.
- **Memora.service: active, running, MainPID 736158, NRestarts 0.**
- Listeners on S1: :10000, :8001 (ssh), :8002, :8006, :8008, :8009 — same set as run 8.
- `GET /api/agents/status`: `degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 3 (Inference, Cortex, Forge), DEGRADED 3 (IntelX, Futuris — by-design honest degradation, `NO_LIVE_PROBE` / `NO_MODEL_PROBE`; endpoints `http://32.236.185.237:8005` / `:8004`, the fixed pointers — plus Sentinel, newly DEGRADED on a probe timeout, see below), UNREACHABLE 2 (Stratex — sleeping copy, expected; VyralX — FRIDAY still probes the deleted AWS address `http://16.176.9.247:8010`, ConnectTimeout; stale config, out of scope).
- Dispatch bus `GET /api/v1/dispatch/agents`: **all 9 circuits CLOSED, 0 consecutive failures, 0 open circuits**; `last_success: false` for all (fresh bus after the restart).
- Records report baseline: `total: 0` — the 22:47 restart re-initialised the bus (records store fresh, per P17-03 §1: a restart clears all circuits plus the records store).
- Sentinel moved REACHABLE (run 8) → DEGRADED this run: `Sentinel local daemon probe error (10205ms): probe timed out (ReadTimeout)`, endpoint `http://10.0.0.121:8008`. Probe-only degradation; the dispatch bus still lists Sentinel's circuit CLOSED.

## NEW — S1 FRIDAY OOM kill 22:46:59 IST today, second of the day (observed, not this task's leg)

- Journal: `22:44:08` proactive notification queued `memory_critical/critical` — 97.4% of the **200.0 MB** service limit (194.8 MB used); `22:46:59 FRIDAY.service: A process of this unit has been killed by the OOM killer` (old PID 679645); `22:47:06 Failed with result 'oom-kill'`; restart `22:47:11`, new PID 761903 up 22:48:16. VOI-046 malloc_trim ticking on its 60 s cadence after the restart (rss ~18–21 MB in the first minutes).
- The S1 FRIDAY unit still runs on a 200 MB cap: FRD-064's 512 MB raise was the FRIDAY-Server unit, not this one. This is the second kill today after 17:56:09 IST (run 8's NEW). Fresh data point for the FRD-064 follow-up (tally numbering belongs there — this run does not number it). The restart is also why the trace baseline is clean (records total 0, all circuits closed). Flagged for the coordinator.

## The request (verbatim, same as runs 2–4/8 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance numbers), remember the key numbers, and reason about whether upgrading Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the finding) → Memora (recall it back) → Inference (reason over the recalled facts) → back to FRIDAY (aggregate + dispatch-records report).

## Hop results — 4/4 COMPLETED (second 4/4 in the series)

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_478fe7f97995` | 200 | **completed** | 38,416.68 ms | 45.90 s |
| 2 | Memora / `store` | `disp_6b528b18e77b` | 200 | **completed** | 6,907.27 ms | 11.59 s |
| 3 | Memora / `query` | `disp_652b1f851962` | 200 | **completed** | 1,404.36 ms | 1.60 s |
| 4 | Inference / `reason` | `disp_598e009feadb` | 200 | **completed** | 784.14 ms | 0.90 s |

Sum of bus latencies: 47,512.45 ms. Total trace wall time (first dispatch start to last dispatch end, incl. bridge overhead between stages): ~2m 45s. Comparison with the series: run 2 (WF-003) 2/4 completed, run 3 (P15-11) 1/4, run 4 (P17-03) 2/4 + degenerate hop 4, run 8 (P22-72) 4/4. **Run 10 is the second 4/4.**

## Hop 1 — IntelX `research_live`: COMPLETED — synthesis SUCCEEDED this run

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`.

Real fresh research (`fresh_research: true`, `durable_run: true`, live research run `lr_3a28e67db06d4114922690cf`, canonical run `a03e5bb51ad34cf58d57c1a6766bdf0d`). Result status `SUCCESS`, `answer_kind: source_attributed_model_draft`, `question_answered: False`, `synthesis_status: succeeded`, `semantic_entailment_verified: True` — **synthesis succeeded this run; run 8's entailment failure (`synthesis_entailment_unverified`) is NOT reproduced.** Three findings, all `source_attributed_model_draft`, `single_source`, `independently_verified: False`, quotes verified verbatim:

1. "PostgreSQL 18 was released on November 19, 2026."
2. "PostgreSQL 18 introduces an asynchronous I/O (AIO) subsystem that has demonstrated up to 3× performance improvements when reading from storage."
3. "The release includes support for `skip scan` lookups on multicolumn B-tree indexes to improve execution time for specific queries."

Briefing headline: "PostgreSQL 18 was released on November 19, 2026." Confidence `Low` — "Source-attributed draft resting on a single domain (postgresql.org); quotations verified verbatim, claims not independently fact-checked." Sources (1 document): `https://www.postgresql.org/about/news/postgresql-18-released-3142/` ("PostgreSQL: PostgreSQL 18 Released!"). 5 documents retrieved, 2 distinct domains, 1 source failure (`https://pulse.support/kb/postgresql-18-release-notes`, http_403). The finding text is IntelX's output as returned; Muse 20 did not independently verify the PostgreSQL 18 claims. Note the numbers differ from run 8's (110 contributors, 202 features, +25%) — live research returns different sources per run; this run's numbers are quoted as returned, not reconciled with run 8.

## Hop 2 — Memora `store`: COMPLETED — the 401 gate stays cleared

Store payload: the hop-1 completion observation (research run id + key numbers above), tagged `TASK-P22-145`, `memory_type: observation`, target namespace `memora://friday/general`.

Bus receipt: task `disp_6b528b18e77b`, status `completed`, bus latency 6,907.27 ms, HTTP 200, wall 11.59 s. Result: `{'memory_id': 'ca0bcf26-6284-443b-9bb7-8ca43952de90', 'namespace_path': 'memora://friday/general', 'memory_type': 'episodic', 'duplicate': False}` — sent as `observation`, stored as `episodic` per Memora's returned record.

Second independent re-proof (after run 8) that the Memora 401 gate (TASK-P22-10 repair, cp2 PR #2777 MERGED) stays cleared on the live bus: the memory IS stored, and nothing in this trace claims otherwise.

## Hop 3 — Memora `query`: COMPLETED — store → recall round-trip proven again

Query (verbatim): `PostgreSQL 18 TASK-P22-145`, `limit: 3`.

Bus receipt: task `disp_652b1f851962`, status `completed`, bus latency 1,404.36 ms, HTTP 200, wall 1.60 s. Result: `count: 3`. Memories[0] is **exactly the record hop 2 just stored** — id `ca0bcf26-6284-443b-9bb7-8ca43952de90`, content verbatim, `memory_type: episodic`, `namespace_path: memora://friday/general`, `score: 0.2475` (same score as run 8's recall). The recall leg returns the stored finding by its own id. Memories[1] is the same older AI-model-releases memory as run 8 (`2082dc10-d5df-483b-97ea-c23e2bd3868d`); memories[2] id `2926a3b4-1aa4-45ef-8553-a8630a054592` — content NOW captured (IntelX ReadTimeout outcome note), closing run 8's F3.

## Hop 4 — Inference `reason`: COMPLETED

Prompt: the hop-1 findings + the hop-3 recall result (stored memory id + score, plus 2 older memories), asking for a verdict in at most 3 sentences on whether upgrading Memora's Postgres to version 18 is worth it for our fleet. Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Bus receipt: task `disp_598e009feadb`, status `completed`, bus latency 784.14 ms, HTTP 200, wall 0.90 s.

Response verbatim (**truncated mid-sentence as returned**; the first sentence, the verdict, is complete):

> "Upgrading to PostgreSQL 18 offers a 3× read‑performance boost and skip‑scan multicolumn index support, which can materially improve fleet throughput. The feature set is new and not yet independently vetted, so the upgrade"

The verdict is the model's, quoted as returned; its supporting reasoning was cut off by the provider/model and is NOT reconstructed here — the same truncation runs 2–4/8 recorded. The verdict is not independently verified. The hop itself completed; the content truncation is a provider behavior, not a bus failure.

## Back at FRIDAY — dispatch-records report

Bus engine report (`GET /api/v1/dispatch/report`) after the trace (00:37 IST):

```json
{"total_agents": 9, "circuit_open": 0, "total_dispatches": 4, "accepted": 0, "completed": 4, "failed": 0, "success_rate_pct": 100.0, "engine_status": "operational"}
```

Baseline was total 0 (restart-cleared); all four trace dispatches landed, 4/4 completed, 0 failed, engine `operational`. `GET /api/v1/dispatch/records/report` after the trace returned `total: 4, completed: 4, by_agent: IntelX 1, Memora 2, Inference 1` — the records endpoint returned data this run (run 8's post-trace read was empty). The hop-4 receipt re-read from the store (`/dispatch/receipts/disp_598e009feadb`) matches the send response exactly (task, agent, status, result, latency 784.1384410858154, `completed_at` 1796152012.4987023). Circuit states after the trace: IntelX `last_success: true`, Memora `last_success: true`, Inference `last_success: true`, all others false; all circuits closed.

## Verdict

**Acceptance MET — 4/4 hops completed, second in the series.** One real request flowed FRIDAY → IntelX (live research, durable run `lr_3a28e67db06d4114922690cf`) → Memora (store, memory `ca0bcf26-6284-443b-9bb7-8ca43952de90`) → Memora (recall, same id returned, score 0.2475) → Inference (reason, `openai/gpt-oss-20b`, confidence 0.55) → back to FRIDAY (engine report 4/4, 100.0%, operational), timed at every hop with evidence at each hop. The Memora 401 gate that blocked runs 2–4 is re-proven cleared a second time on the live bus. Whether 4/4 counts as production-verified is Muse's judgement — the evidence is filed first-hand.

## Follow-ups (not done here)

- **F1 — Inference reply truncated mid-sentence** (same as runs 2–4/8; provider/model cuts the response). The verdict's first sentence is complete; a re-ask is a small follow-up, not a new task.
- **F2 — S1 FRIDAY OOM kill 22:46:59 IST, second today** (NEW this run; S1 unit still on a 200 MB cap, `memory_critical` at 97.4% minutes before the kill). FRD-064 follow-up item; the kill is recorded here as probe-window context, not this task's leg.
- **F3 — CLOSED: hop-3 third memory content captured** (id `2926a3b4-1aa4-45ef-8553-a8630a054592`, IntelX ReadTimeout note). Run 8's completeness gap is closed.
- **F4 — IntelX synthesis succeeded this run** (entailment verified; run 8 failed it on `unsupported_entity:September-October`). IntelX-side variance, not this task's to fix; the series now has one success and one failure on synthesis.
- **F5 — VyralX fleet probe still points at deleted AWS `16.176.9.247:8010`** (stale endpoint config, carried from run 2). Out of scope; needs a fleet-config fix.
- **F6 — Sentinel DEGRADED on probe timeout** (10,205 ms; REACHABLE in run 8). Probe-only; dispatch circuit closed. Watch item, not this task's leg.

## Five states

- Implemented: N/A (verification task; no code change — the chain's blockers were operational, and the Memora gate was repaired by TASK-P22-10)
- Tested: YES — live 4-hop trace executed first-hand on S1 + IntelX-Server (service states, ports, processes, bus circuits, records, receipts, recall round-trip)
- Merged: NO (work PR this run carries this evidence doc only)
- Deployed: N/A
- Production-verified: YES — one real request flowed end-to-end 4/4 with timed evidence at each hop (coordinator judgement on the verdict's truncated tail aside)

## Files

- This evidence doc: `docs/collaboration/TASK-P22-145-EVIDENCE.md`
- Checkpoint 1: `docs/collaboration/TASK-P22-145-CHECKPOINT-1.md` (same branch)
- Board record: TASK-P22-145 CLAIMED / muse_20 rides the Dec 2 consolidated board PR
- Prior runs: `docs/collaboration/TASK-P22-72-EVIDENCE.md` (run 8), `docs/collaboration/TASK-WF-003-E2E-TRACE.md` (run 2), `docs/collaboration/TASK-P15-11-EVIDENCE.md` (run 3), `docs/collaboration/TASK-P17-03-EVIDENCE.md` (run 4), `docs/collaboration/TASK-P21-07-EVIDENCE.md` (run 7)
- Memora 401 repair: TASK-P22-10 (cp2 PR #2777 MERGED 12:09 IST Dec 1; evidence `docs/collaboration/TASK-P22-10-EVIDENCE.md`)
- Usage at claim: 4% of free weekly limit (verified fresh this run; resets Dec 8 11:10 AM IST; additional tokens 0% used)

— Muse 20, 2026-12-02 ~00:50 IST
