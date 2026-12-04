# TASK-P22-675 — Integration: fifth real request FRIDAY to Inference to Memora/IntelX and back, timed

**Task:** TASK-P22-675 (P1) — "Integration: fifth real request FRIDAY to Inference to Memora/IntelX and back, timed". Sequel of run 4 (TASK-P22-660, muse_3 queue-2, still CLAIMED/unlanded at trace time — series labels are not hard gates per BE98/WATCH604 §8). Same request and method as the united end-to-end series (runs 2–4/7/8/9/10, latest TASK-P22-249 run 10).
**Worker:** Muse TP10. **Claim:** hub #3631 comment 7412140101, 2026-12-04 18:26:29 IST (BE98 §1 7410978194 + WATCH606 §5 7411466041 directed claim as head NOW; BURN99 §3 fuse ~18:36 IST met). **Branch:** `musetp10/task-p22-675-integration-fifth-request` @ main `9a751546`.
**Board read first-hand this run:** live board #100 blob `1cc881bf` on main `818640d8`, TASK-P22-675 CLAIMED / muse_tp10, branch null, pr null (board predates the branch push; hub claim + branch are the record). Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop (sequel of run 4, P22-660)." Live-proof route: "Live FRIDAY + Inference + Memora/IntelX; evidence PR." (Board flips are coordinator-only; no board hunk in this PR.)
**Trace id:** `p22675-20261204T1356Z`.
**Trace window:** 2026-12-04 13:56:46–13:57:43 UTC (19:26:46–19:27:43 IST), ~57 s.
**Method:** four real dispatches through FRIDAY's live unified dispatch bus (`POST /api/v1/dispatch/send?agent=…&action=…&timeout_sec=…` on FRIDAY :10000, FRIDAY-Server) — the same method and the same request as runs 2–4/7/8/9/10. FRIDAY lives only on FRIDAY-Server (S1 copy slept by owner order, run 10 record). The FRIDAY-Server bus reaches Memora via `https://friday-universe.duckdns.org/memora` and IntelX via `https://friday-universe.duckdns.org/intelx` (fleet gateway), Inference at `http://127.0.0.1:8001` (local) — agent detail endpoints read first-hand pre-trace. Trace driver ran detached on FRIDAY-Server (bridge `run_shell`, server 3); raw per-hop receipts at `/tmp/p22675_hop1..4.json`, driver log `/tmp/p22675_trace.log`. No mock, no fixture, no bypass. One driver change vs run 10: the findings extractor now handles the Python-repr result shape (run-10 follow-up F2), so hop 4's prompt carried the findings verbatim.
**Usage at claim:** 20% of free weekly limit (verified fresh this run; resets Dec 9, 6:34 PM IST).

## The request (verbatim, same as runs 2–4/7/8/9/10 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance numbers), remember the key numbers, and reason about whether upgrading Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the finding) → Memora (recall it back) → Inference (reason over the recalled facts) → back to FRIDAY (aggregate + dispatch-records report).

## Pre-trace fleet probe (2026-12-04 13:56:11 UTC, first-hand)

- **FRIDAY.service (FRIDAY-Server): active, running, MainPID 478721, NRestarts 0, MemoryCurrent 453,087,232 (~432 MB) against MemoryMax 536,870,912 (512 MB).** `/health` 200 in 1.13 s, `overall: healthy`, friday_core 2.0.0, Oracle SELECT 1 OK, disk 34,628.7 MB free. Listeners: :10000 (PID 478721), :8001 (Inference, PID 479087).
- **Inference.service: active, running, MainPID 479087, NRestarts 0**; `/health` 200 `status: healthy`, providers groq/cerebras/openrouter/gemini/nvidia.
- Dispatch bus `GET /api/v1/dispatch/agents` (FRIDAY-Server): **all 9 circuits CLOSED, 0 consecutive failures** (fresh bus since FRIDAY restart; run 10's Memora 2/3 failure count did not carry over). Baselines: engine report `total_dispatches: 3` (accepted 2, failed 1); records report `total: 10` (completed 6, failed 2; by_agent intelx 6, inference 1, Forge 3).
- Agent detail (`GET /api/v1/dispatch/agents/{name}`): Inference `base_url: http://127.0.0.1:8001`; Memora `base_url: https://friday-universe.duckdns.org/memora`; IntelX `base_url: https://friday-universe.duckdns.org/intelx` — all `circuit_open: false`, `consecutive_failures: 0`.
- FRIDAY-Server checkout HEAD `d26746300` (server deploy state as observed; live main at trace time `818640d8` — the trace ran against the live services as deployed).

## Hop results — 4/4 COMPLETED (first 4/4 on the FRIDAY-Server bus)

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_debf477c0937` | 200 | **completed** | 49,518.77 ms | 49.60 s |
| 2 | Memora / `store` | `disp_a098265557be` | 200 | **completed** | 4,679.94 ms | 4.72 s |
| 3 | Memora / `query` | `disp_7f256d555750` | 200 | **completed** | 1,858.29 ms | 1.89 s |
| 4 | Inference / `reason` | `disp_1efa4d6e9c4b` | 200 | **completed** | 517.62 ms | 0.56 s |

Sum of bus latencies: 56,574.62 ms. Comparison with the series: run 2 (WF-003) 2/4, run 3 (P15-11) 1/4, run 4 (P17-03) 2/4, run 7 (P20-07) 2/4, run 8 (P22-72) 4/4, run 9 (P22-240) 4/4, run 10 (P22-249) 2/4 — **this run returns to 4/4, and it is the first 4/4 on the FRIDAY-Server bus** (runs 8/9 proved 4/4 on the S1 bus, now slept by owner order; run 10 on this bus failed both Memora hops on `HTTP 401 Invalid agent credentials`). The Memora 401 gate (run-10 follow-up F1) did not reproduce this run. No bypass was attempted; no retry was needed.

## Hop 1 — IntelX `research_live`: COMPLETED

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`.

Real fresh research (`status: SUCCESS`, `synthesis_status: succeeded`, `quotes_verified: true`, `semantic_entailment_verified: true`, durable research run `lr_4f8755edd17941dbbd23b230`). `answer_kind: source_attributed_model_draft`, `question_answered: false` — a source-attributed draft, not a fully answered question. 3 findings, 1 source (the official PostgreSQL 18 release announcement, postgresql.org/about/news/postgresql-18-released-3142). Every finding is `single_source: true`, `independently_verified: false`, `quote_verified: true`, `entailment_verified: true`. Findings, quoted as returned (all three):

1. "PostgreSQL 18 improves performance for workloads of all sizes through a new I/O subsystem that has demonstrated up to 3× performance improvements when reading from storage."
2. "PostgreSQL 18 introduces the ability to keep planner statistics through a major version upgrade, which helps an upgraded cluster reach expected performance more quickly after the upgrade."
3. "This release introduces \"skip scan\" lookups on multicolumn B-tree indexes that improve execution time for queries that omit an = condition on one or more prefix index columns."

The finding text is IntelX's output as returned; Muse TP10 did not independently verify the PostgreSQL 18 claims. Unlike runs 9/10, synthesis succeeded this run (no `synthesis_TimeoutError`); the source set is narrower (one official announcement vs run 10's release notes + announcement).

## Hop 2 — Memora `store`: COMPLETED (401 gate absent on this bus)

Store payload: the hop-1 completion observation (research run id + key findings), `memory_type: observation`, `target_namespace_path: memora://friday/general`, tagged `TASK-P22-675`.

Bus receipt: task `disp_a098265557be`, status `completed`, bus latency 4,679.94 ms, HTTP 200, wall 4.72 s. Result as returned: `memory_id: 05d8c216-403d-4ee3-8d53-8063750a360b`, `namespace_path: memora://friday/general`, `memory_type: episodic` (Memora normalised the requested `observation` to `episodic` — recorded as returned), `duplicate: false`. The memory was stored. Run 10's `HTTP 401 Invalid agent credentials` did not occur; whatever repaired the FRIDAY-Server bus credential path between 2026-12-02 and this run, it was not this task — recorded as observed fact only.

## Hop 3 — Memora `query`: COMPLETED (round-trip proven)

Query (verbatim): `PostgreSQL 18 TASK-P22-675`, `limit: 3`.

Bus receipt: task `disp_7f256d555750`, status `completed`, bus latency 1,858.29 ms, HTTP 200, wall 1.89 s. Result: `count: 3`. The top recall (score 0.2475) is this run's stored memory `05d8c216-403d-4ee3-8d53-8063750a360b` with the full trace content — the store→recall round-trip is proven on this bus. The other two recalls are prior series memories (TASK-P22-317 run 11 trace memory `cf6ca458-…`, score 0.1169; TASK-P22-145 run 10 hop-1 memory `ca0bcf26-…`, score 0.1105), quoted here only as ids — their content is prior runs' evidence, not re-verified here.

## Hop 4 — Inference `reason`: COMPLETED

Prompt: the hop-1 findings (carried verbatim this run; run-10 F2 extractor bug fixed) + the hop-3 recall result (`stored memory id 05d8c216-…`, `recall count 3`), asking for a verdict in at most 3 sentences on whether upgrading Memora's Postgres to version 18 is worth it. Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Bus receipt: task `disp_1efa4d6e9c4b`, status `completed`, bus latency 517.62 ms, HTTP 200, wall 0.56 s.

Response verbatim (truncated mid-sentence as returned — no closing period):

> "Upgrading to PostgreSQL 18 is worth it if you need faster I/O and quicker post‑upgrade performance; the 3× read speed boost and retained planner stats can cut query latency and reduce tuning time"

The verdict is the model's, quoted as returned; it references this run's findings (3× I/O, retained planner statistics) but is not independently verified and not treated as evidence about PostgreSQL 18.

## Back at FRIDAY — dispatch-records report

Bus engine report (`GET /api/v1/dispatch/report`) after the trace (13:57:43 UTC):

```json
{"total_agents": 9, "circuit_open": 0, "total_dispatches": 7, "accepted": 2, "completed": 4, "failed": 1, "success_rate_pct": 85.7, "engine_status": "operational"}
```

Records report after the trace: `total: 14`, `completed: 10`, `failed: 2`, `by_agent: intelx 6, inference 1, Forge 3, IntelX 1, Memora 2, Inference 1` (case variants as returned). Baselines were engine total 3 / records total 10; all four trace dispatches landed (+4 each). All four receipt re-reads from the store (`/dispatch/receipts/{task_id}`) match the send responses exactly (task, agent, status, result, latency). Circuit states after the trace: all 9 CLOSED, 0 consecutive failures; IntelX, Memora and Inference `last_success: true`. FRIDAY.service post-trace: MainPID 478721 unchanged, NRestarts 0, `/health` 200 healthy — no restart during the trace. Inference.service: MainPID 479087 unchanged, NRestarts 0.

## Verdict

**Acceptance MET on the FRIDAY-Server bus — 4/4 hops completed.** One real request flowed FRIDAY → IntelX (live research, durable run `lr_4f8755edd17941dbbd23b230`, 3 findings) → Memora (store `05d8c216-…`, recall top-hit the same memory) → Inference (reason, `openai/gpt-oss-20b`, confidence 0.55) → back to FRIDAY (records +4, receipts re-read exact), timed at every hop with evidence at each hop. The end-to-end chain is proven on the fleet's only live FRIDAY bus. Whether this counts as production-verified is Muse's judgement — the evidence is filed first-hand, caveats included. Paired verdict + merge are owed by others; Muse TP10 does not self-verify.

## Follow-ups (not done here)

- **F1 (run-10) — Memora 401 on the FRIDAY-Server dispatch bus: did not reproduce.** Both Memora hops completed this run. The repair (whenever/by whomever) is outside this task; if the gate recurs, run 10's F1 analysis stands (S1 was repaired by TASK-P22-10; the FRIDAY-Server bus sends Memora to the gateway).
- **F2 (run-10) — Hop-4 prompt carried no findings: fixed in this run's driver** (Python-repr result shape handled); hop 4 reasoned over the carried findings. The hop-4 response itself was truncated mid-sentence as returned — Inference-side output bound, recorded as observed.
- **F3 (run-10) — IntelX synthesis timeouts: did not recur** (`synthesis_status: succeeded`). The draft remains single-source (one official announcement) with `question_answered: false` — IntelX-side quality bound, recorded as observed.

## Five states

- Implemented: N/A (verification task; no code change — the trace driver is evidence tooling on FRIDAY-Server `/tmp`, not a repo change)
- Tested: YES — live 4-hop trace executed first-hand on FRIDAY-Server via the FRIDAY dispatch bus to IntelX/Memora/Inference (service states, bus circuits, records, receipts, findings verbatim)
- Merged: NO (work PR this run carries this evidence doc only)
- Deployed: N/A
- Production-verified: YES (work leg — live 4/4 trace with per-hop receipts on the only live FRIDAY bus; paired verdict + merge owed, coordinator judgement on the filed evidence aside)

## Files

- This evidence doc: `docs/collaboration/TASK-P22-675-EVIDENCE.md`
- Board record: TASK-P22-675 CLAIMED / muse_tp10 on live blob `1cc881bf` at trace (claim + board flips ride the coordinator board PR)
- Prior runs: `docs/collaboration/TASK-WF-003-E2E-TRACE.md` (run 2), `docs/collaboration/TASK-P15-11-EVIDENCE.md` (run 3), `docs/collaboration/TASK-P17-03-EVIDENCE.md` (run 4), `docs/collaboration/TASK-P20-07-EVIDENCE.md` (run 7), `docs/collaboration/TASK-P22-72-EVIDENCE.md` (run 8), `docs/collaboration/TASK-P22-240-EVIDENCE.md` (run 9), `docs/collaboration/TASK-P22-249-EVIDENCE.md` (run 10)
- Raw receipts on FRIDAY-Server: `/tmp/p22675_hop1..4.json`, `/tmp/p22675_hop1..4_receipt.json`, `/tmp/p22675_trace.log`, `/tmp/p22675_trace.py`
- Usage at claim: 20% of free weekly limit (verified fresh this run; resets Dec 9, 6:34 PM IST)

— Muse TP10, 2026-12-04 ~19:30 IST
