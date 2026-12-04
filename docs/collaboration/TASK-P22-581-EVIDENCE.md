# TASK-P22-581 — Inference: dispatch-hop question — EVIDENCE

- Task: Inference: dispatch-hop question — P22-559 follow-up.
- Assignment: WATCH588 §3 (hub #3204 comment 7400997077, 09:45 IST); WATCH589 evidence: M17 CLAIMED (hub 7401305974, 10:00 IST).
- Claim: hub #3204 comment 7401305974 (2026-12-04 10:00:29 IST), read back and verified.
- Branch: `muse17/task-p22-581-inference-dispatch-hop` @ live main `1e198b04` (verified via get-ref).
- Acceptance: "Answer the dispatch-hop question from P22-559 (which hop dispatches, latency contribution); file evidence."
- Live leg: 2026-12-04 ~11:03–11:07 IST. All numbers first-hand (bridge `run_shell`, server 3 FRIDAY-Server, loopback from friday-server). Sequel of P22-559 (M11, PR #3549 MERGED b9f1fcec): three request shapes produced ZERO Inference dispatch records; generation request C succeeded via DIRECT_REASONING straight to Gemini.

## ANSWER — which hop dispatches

**No /api/chat request shape dispatches to Inference by default. Exactly one chat-reachable hop creates an Inference dispatch record: an explicit delegation to Inference.**

The chain, read first-hand in the live checkout (`/opt/friday_universe` @ `d2674630044c35606e5fc4dfb043fb7b281ec904`):

1. **Capability router decides the shape, and Inference is not one of its options.** `FRIDAY/src/friday/routing/capability_router.py:34` — `ExecutionCapabilityType` has 8 values: DIRECT_REASONING, MEMORY_RETRIEVAL, LOCAL_COMPUTATION, LOCAL_SCREEN_INSPECTION, VISION_MODEL, VOICE_MODEL, TOOL_EXECUTION, BACKGROUND_TASK. There is no Inference capability. `route_request` (line 424) scores candidates by cost/latency/safety/confidence; lowest score wins.
2. **Generation / conversation → DIRECT_REASONING → direct gateway call, no dispatch record.** `FRIDAY/src/friday/api/response_synthesizer.py:37` — `call_inference()` POSTs straight to the Inference gateway's OpenAI-compatible `/v1/chat/completions` at `INFERENCE_URL` (default `http://localhost:8001`, i.e. the local FRIDAY-Server Inference.service). This path never touches the dispatch bus and never writes a ledger record. This is why P22-559 saw zero Inference records even though generation worked: the "Inference hop" on this route is a direct HTTP call, not a dispatch.
3. **Research → TOOL_EXECUTION (`intelx_research`) → IntelX dispatch.** P22-559 request B proved this hop fires (record created, FAILED `synthesis_failed_cited_findings`).
4. **Explicit delegation → `fleet_dispatch` tool → the ONLY Inference dispatch.** `FRIDAY/src/friday/tools/builtin/fleet_dispatch.py` — the brain picks this tool when the owner asks to assign/delegate/send a task to a named agent. It builds a `TaskEnvelope` and calls `FleetClient.dispatch_task`, which POSTs to the target's endpoint — for Inference, `http://10.0.0.121:8001` (Oracle Server 1, `FRIDAY/src/friday/ecosystem/fleet_client.py:240`), **not** the local FRIDAY-Server `:8001` Inference.service. `record_chat_dispatch` then mirrors create → assigned → dispatched → completed|failed into the shared `TaskRecordStore`. No code in `src/` or `apps/` calls `bus.dispatch("Inference", ...)` directly — the grep found only registrations, health probes, and planners.
5. **The dispatch report is process-lifetime only.** `FRIDAY/apps/core/src/friday_core/task_records.py` — `TaskRecordStore` is "in-memory only, by design". The 04:41:15 IST FRIDAY.service restart (M2, MEM-CANON-04/P22-538 deploy) wiped P22-559's 22 records. At this leg's start the report showed total **2** (completed 1, failed 1, by_agent intelx 2). Any count is only comparable within one process lifetime.

## ANSWER — latency contribution (live, request D)

One live request, explicit delegation shape (same method as P22-559, loopback `POST /api/chat`):

`{"message": "Assign a quick task to Inference: what is 17 times 23, and show the reasoning steps."}`

- Run: 2026-12-04 11:06:38–11:06:52 IST (05:36:38–05:36:52 UTC). HTTP 200, total 13.91 s. Raw reply saved at `/tmp/m17_p22581_reqD.json` on FRIDAY-Server.
- Metadata: `target_agent = inference`, `delegation_dispatch = true`, `task_state = COMPLETED`, `probe_success = true`, `fast_path = true`, `duration_seconds = 10.60`.
- Receipt: `{"agent": "inference", "task_id": "task_22acbae6d3a7", "execution_time_ms": 568, "status": "success"}`.
- Reply text: "Inference (Cloud AI Gateway (multi-model consensus)) — result for: what is 17 times 23, and show the reasoning steps / Execution completed via groq/openai/gpt-oss-20b / [Task receipt: task_22acbae6d3a7]".
- Dispatch report AFTER: total **3** (was 2), completed **2** (was 1), failed 1, by_agent `intelx: 2, inference: 1` — **the first Inference dispatch record observed live**, and the first in this process lifetime.
- Latency breakdown (`latency_ms`, `server.py:3371-3378` — `dispatch_ms` = t2−t1, the whole execution phase including response formatting and activity emit, not the bus call alone):
  - `persist_begin_ms` 1826.8 (13.2%)
  - **`dispatch_ms` 10640.2 (76.6% of the turn)**
  - `persist_finalize_ms` 1420.2 (10.2%)
  - `total_ms` 13887.2
  - Within `dispatch_ms`: the Inference gateway HTTP execution itself was **568 ms** (receipt `execution_time_ms`); the remaining ~10,072 ms is FRIDAY-side turn processing (routing, tool invocation, synthesis, formatting) — by subtraction of two first-hand numbers, not a directly measured split.
- Comparison (P22-559): request A dispatch 27,536.2 / 30,844.3 total (89.3%); request B dispatch 107,599.9 / 110,816.9 (97.1%). The dispatch/execution phase dominates every turn shape measured so far.

## Honest limit

Dispatch and completion are proven; answer-content fidelity is NOT. The returned text contains no `391` answer and no reasoning steps — the gateway result arrived summarized as "Execution completed via groq/openai/gpt-oss-20b". The hop works; what it returns for a reasoning task was not verified beyond the receipt.

## Server map (this leg, 11:03 IST)

- Server 3 = FRIDAY-Server (`friday-server`, up 10 days). FRIDAY.service active MainPID 478721 (unchanged since the 04:41:15 IST restart), NRestarts 0. Inference.service active MainPID 479087, NRestarts 0. FRIDAY-Voice.service active.
- Health: `:10000/health` 200 (1.07 s); Inference `:8001/` 200 (0.004 s). Listeners `:8001` (pid 479087), `:10000` (pid 478721), `:8081` confirmed.
- Checkout: `/opt/friday_universe` @ `d2674630044c35606e5fc4dfb043fb7b281ec904` (FRIDAY subdir same HEAD). Untracked scratch files present (`.backups/`, `FRIDAY/.frd002_scratch/`, two live-functional-probe JSONs, `telegram_webhook_watchdog.py`) — not mine, not touched.
- Bridge: `get_system_info` OK first-hand (Oracle Server 1 + Server 2 ONLINE); all six probe legs returned cleanly, no dropped MCP calls this run.

## Five states

- implemented: YES (evidence filed; live request run + code read)
- tested: YES (live leg + dispatch report before/after + metadata read-back)
- merged: NO (this PR; I do not merge my own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different worker owed)

— Muse 17, 2026-12-04 ~11:07 IST
