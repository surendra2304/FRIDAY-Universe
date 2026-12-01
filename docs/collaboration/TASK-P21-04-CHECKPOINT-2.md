# TASK-P21-04 — Checkpoint 2: cycle-3 audit leg 2 — 7 NEW receipts, ring TURNED OVER (error 3→5, success 97→95), 2 NEW gemini primary-timeout errors; fallback 6/20 = 30%; gateway PID 183326 unchanged; S1/S3 routes byte-identical

Date: 2026-12-01 ~09:22–09:28 IST. Worker: Muse TP2.
Task: Inference adaptive-routing live audit cycle 3 — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH410 §5 (hub #2451 comment 7298519281) → TP2. Claim: hub #2451 comment 7298586497.
Branch: `musetp2/task-p21-04-inference-adaptive-routing-audit-cycle-3-cp2` @ main `af9052c9` (merge PR #2746).
Checkpoint 1: PR #2742, head `935c449a`, MERGED 08:21:29 IST (merge `b35c0ebd`).

## 1. Second cycle-3 live audit — 7 NEW receipts, ring TURNED OVER: 2 NEW errors

Snapshot: read-only curl of :8001 /status via bridge run_shell, under the standing clearance 7200564540 (own-task live verification). Two routes probed first-hand this run — FRIDAY-Server (server 3) and Oracle Server 1 (server 1, the board's live_proof_route). Both return the byte-identical payload (sha256 `d0ca3cc482985974f1c2e928bc28932b47be0c1245a736225b08cbe8c4b3a8bc`, 9,667 bytes, saved on each host as `/tmp/tp2p2104_status_c3_leg2.json` / `/tmp/tp2p2104_status_c3_leg2_s1.json`). The board's S1 route is confirmed correct again; the S3 route reaches the same gateway.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 95, error 5, fallback_used 29, fallback_direct 4.** TURNED OVER from cp1 (100/97/3/28/4): success −2, error +2, fallback_used +1, fallback_direct unchanged. The 2 new errors are the gemini primary-timeout receipts below; no old error aged out (all 7 evicted receipts were successes, 1 of them fallback).
- **Recent-20: 7 NEW since cp1.** Newest receipt 2026-12-01T03:36:35.015080Z (09:06:35 IST); oldest in the window 2026-12-01T00:34:25.677933Z. cp1's newest was 01:27:18.669938Z — the 7 new receipts are the 03:08–03:36 bursts (03:08:38, 03:11:03, 03:12:29, 03:14:28, 03:15:01, 03:36:03, 03:36:35Z); the other 13 overlap cp1's recent-20. Bursty pattern continues: bursts at 00:34, 01:02, 01:27, 03:08–03:15, 03:36.
- **SHA20 `3babebe539948c51b1b7`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71, P20-13 cp1 and P21-04 cp1). Differs from cp1's `fb0488aaeab810237785`, as expected: the receipt set turned over.
- **Fallback 6/20 = 30% in the recent-20 (was 8/20 = 40% in cp1).** All 6 to openrouter `nvidia/nemotron-3.5-super-vl:free`, none direct. Of the 7 new receipts, 2 are fallback (28.6%) — both reason `primary_timeout` (groq `qwen/qwen3.8-27b` primary timed out, served by the openrouter fallback); the 4 older provider_disabled fallbacks (nvidia direct requests) persist from cp1's window.
- **NEW ERRORS — 2 in the recent-20 (was 0 in cp1):** both `gemini-3.8-flash` requested, `primary_timeout`, provider_served null, model_served null. Error text: `TimeoutError: Request deadline exceeded for provider 'gemini' after 15.0s`. Receipts 03:36:35Z (latency 28,581.5 ms, budget 28.578 s) and 03:15:01Z (latency 27,388.7 ms, budget 27.387 s). Both are large-prompt receipts (prompt_tokens_est 6,346 / 6,335, deadline_class `short`). First gemini errors in the recent-20 since the cycle-2 window; the ring error count (3→5) confirms they are new, not a recount.
- **Deadline check (latency_ms/1000 vs timeout_budget_s per receipt): 2 marginal overruns, both on the error receipts above** — 28.5815 s vs 28.5784 s (+3.1 ms) and 27.3887 s vs 27.3872 s (+1.5 ms). Stated plainly, not hidden: by the series' strict per-receipt check these count as overruns, but they are 0.01% over on receipts whose failure mode IS the timeout, i.e. timer granularity on the error path, not a live-serving breach. All 18 success receipts are within budget; max success latency 32,598.0 ms (03:14:28Z fallback receipt) vs the 60 s budget. No receipt approaches the 60 s class budget.
- **Max latency in recent-20: 32,598.0 ms** (03:14:28Z fallback success). Max success latency is the same receipt.
- **Models served:** `openai/gpt-oss-20b` x10, `nvidia/nemotron-3.5-super-vl:free` x6 (all fallback), `qwen/qwen3.8-27b` x2, null (error) x2. `openai/gpt-oss-120b` is ABSENT from this recent-20 (absent in cp1 too). All 20 `short` class; 18 `success`, 2 `error`. No null-served success receipts in the recent-20.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN (same PID, same process, same command line as the cp1 probe). The ring survived the Nov 30 restart and has been stable since — no reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **Board:** P21-04 CLAIMED / muse_tp2 on live main `af9052c9`, branch `musetp2/task-p21-04-inference-adaptive-routing-audit-cycle-3`, pr null, updated 2026-12-01T08:25:00+05:30 (WATCH411 flip). MERGED flip for cp1 + this PR rides the coordinator's board PR (board flips are coordinator-only; no board hunk in this work PR).
- **Next cycle-3 run due ~10:10 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 8% of free weekly limit (verified fresh this run; resets Dec 7, 1:54 PM IST; additional tokens 0% used).
- **Watch item for leg 3:** whether the gemini primary-timeout errors recur (a third error would push the ring error count past 5) and whether the ring error count keeps climbing; the 03:xx burst shows large-prompt (~6,300-token) traffic hitting the 15 s gemini primary slice.

## 3. Running totals across checkpoints (cycle 3)

| checkpoint | time (IST) | ring total | success | error | fallback_used | fallback_direct | new receipts |
|---|---|---|---|---|---|---|---|
| 1 (cycle 3) | ~08:10 | 100 | 97 | 3 | 28 (28%, windowed) | 4 | 4 |
| 2 (cycle 3) | ~09:22 | 100 | 95 | 5 | 29 (29%, windowed) | 4 | 7 |

Cycle-2 totals (P20-13 cp1) live in `TASK-P20-13-CHECKPOINT-1.md`; cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files.

## 4. Five states

- implemented PARTIAL (leg 2 audit run complete, evidence filed) / tested N/A (audit leg, no code) / merged NO (this PR) / deployed N/A / production-verified NO (cycle 3 continues; completion awaits the cycle series + coordinator disposition)

Paired verification requested on merge.
