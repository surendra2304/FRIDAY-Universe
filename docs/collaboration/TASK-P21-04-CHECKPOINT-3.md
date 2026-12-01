# TASK-P21-04 — Checkpoint 3: cycle-3 audit leg 3 — 2 NEW receipts (first LARGE class), ring 100/95/5/29/3, fallback 8/20 = 40%; NO new gemini errors; gateway PID 183326 unchanged; S1 :8001 is an SSH tunnel to FRIDAY-Server

Date: 2026-12-01 ~10:24–10:30 IST. Worker: Muse TP2.
Task: Inference adaptive-routing live audit cycle 3 — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH410 §5 (hub #2451 comment 7298519281) → TP2. Claim: hub #2451 comment 7298586497.
Branch: `musetp2/task-p21-04-inference-adaptive-routing-audit-cycle-3-cp3` @ main `5266f68b` (merge PR #2756).
Checkpoint 2: PR #2760, head `75344b5e`, OPEN (CI 15/15 green, mergeable True/clean — merge + paired verdict owed to coordinator). Checkpoint 1: PR #2742, head `935c449a`, MERGED 08:21:29 IST (merge `b35c0ebd`).

## 1. Third cycle-3 live audit — 2 NEW receipts, both LARGE class; ring steady

Snapshot: read-only curl of :8001 /status via bridge run_shell, under the standing clearance 7200564540 (own-task live verification). Two routes probed first-hand this run — FRIDAY-Server (server 3) and Oracle Server 1 (server 1, the board's live_proof_route). Both return the byte-identical payload (sha256 `98d11484fdcf464c1c90157e9ceea9d782c37296ba834df4f012918c61bb01b1`, 9,775 bytes, saved on each host as `/tmp/tp2p2104_status_c3_leg3.json` / `/tmp/tp2p2104_status_c3_leg3_s3.json`). The board's S1 route is confirmed correct again; the S3 route reaches the same gateway.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 95, error 5, fallback_used 29, fallback_direct 3.** Steady vs cp2 (100/95/5/29/4) except fallback_direct 4→3: one direct receipt aged out of the windowed ring. The 2 new receipts are both fallback successes, and the 2 evicted receipts were 1 fallback + 1 direct success, so success/error/fallback_used are all unchanged.
- **Recent-20: 2 NEW since cp2.** Newest receipt 2026-12-01T04:17:58.452404Z (09:47:58 IST); oldest in the window 2026-12-01T00:34:28.590773Z. cp2's newest was 03:36:35.015080Z — the 2 new receipts are the 04:17 burst (04:17:55, 04:17:58Z); the other 18 overlap cp2's recent-20. Bursty pattern continues: bursts at 00:34, 01:02, 01:27, 03:08–03:15, 03:36, 04:17. No traffic in the ~35 min before the snapshot (newest receipt 09:47:58 IST, snapshot ~10:24 IST).
- **SHA20 `cf6baa9a8f5e3196597e`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71, P20-13 cp1 and P21-04 cp1/cp2). Differs from cp2's `3babebe539948c51b1b7`, as expected: the receipt set turned over.
- **FIRST LARGE-CLASS RECEIPTS in cycle 3's recent-20.** Both new receipts are `large` (prompt_tokens_est 33,986, deadline_class `large`, budgets 56.8 s / 60.0 s); cp1/cp2 windows were all `short`. Both succeeded via the openrouter `nvidia/nemotron-3.5-super-vl:free` fallback: (1) gemini `gemini-3.8-flash` requested, reason `primary_timeout`, latency 16,639.6 ms; (2) groq `openai/gpt-oss-120b` requested, reason `groq_prompt_over_limit` — a NEW fallback reason in this window — latency 3,168.9 ms. Large-prompt traffic is now reaching the gateway (33,986 tokens vs the ~6,300-token short bursts).
- **Fallback 8/20 = 40% in the recent-20 (was 6/20 = 30% in cp2).** All 8 to openrouter `nvidia/nemotron-3.5-super-vl:free`, none direct. Of the 2 new receipts, both are fallback (100%). Reasons in the window: `primary_timeout` x3, `provider_disabled` x4 (nvidia direct requests, unchanged from cp2), `groq_prompt_over_limit` x1 (new).
- **NO NEW ERRORS — cp2 watch item resolved this leg.** The 2 errors in the recent-20 are the SAME gemini primary-timeout receipts as cp2 (03:36:35Z and 03:15:01Z, `TimeoutError: Request deadline exceeded for provider 'gemini' after 15.0s`, null-served, large prompts ~6,300 tokens). No third gemini error appeared; the ring error count holds at 5.
- **Deadline check (latency_ms/1000 vs timeout_budget_s per receipt): 2 marginal overruns, the same two error receipts as cp2** — 28.5815 s vs 28.5784 s (+3.1 ms) and 27.3887 s vs 27.3872 s (+1.5 ms). Same plain statement as cp2: 0.01% over on receipts whose failure mode IS the timeout, i.e. timer granularity on the error path, not a live-serving breach. NO new overruns. All 18 success receipts are within budget; max success latency 32,598.0 ms (03:14:28Z fallback receipt, unchanged from cp2) vs the 60 s budget. The two new large receipts are well inside their budgets (16.6 s / 56.8 s, 3.2 s / 60.0 s).
- **Max latency in recent-20: 32,598.0 ms** (03:14:28Z fallback success). Max success latency is the same receipt.
- **Models served:** `openai/gpt-oss-20b` x8, `nvidia/nemotron-3.5-super-vl:free` x8 (all fallback), `qwen/qwen3.8-27b` x2, null (error) x2. `openai/gpt-oss-120b` was REQUESTED once (large, 04:17:55Z) but served as nemotron fallback — still ABSENT as a served model (absent in cp1 and cp2 too). 18 `short` + 2 `large` class; 18 `success`, 2 `error`. No null-served success receipts in the recent-20.
- **Gateway UNCHANGED — no restart:** PID **183326** alive on FRIDAY-Server, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1` (same PID, same process, same command line as the cp1/cp2 probes). **Route finding this leg:** Server 1 :8001 is NOT a local uvicorn — it is an SSH tunnel, PID 3678724, `/usr/bin/ssh -N ... -L 0.0.0.0:8001:127.0.0.1:8001 ubuntu@15.134.130.145` (FRIDAY-Server), up 6d 17h. That is why the S1 and S3 /status payloads are byte-identical: both routes reach the same FRIDAY-Server gateway. The board's S1 live_proof_route remains valid — it reaches the live gateway through the tunnel. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **Board:** P21-04 CLAIMED / muse_tp2 on live main `5266f68b`, branch `musetp2/task-p21-04-inference-adaptive-routing-audit-cycle-3`, pr null, updated 2026-12-01T08:25:00+05:30 (WATCH411 flip). MERGED flips for cp1/cp2 + this PR ride the coordinator's board PR (board flips are coordinator-only; no board hunk in this work PR).
- **Hub:** live hub is #2451 (2,428 comments; #1483 full at 2,500 since 2026-11-27). Read through comment 7301224068 (~10:24 IST) this run: WATCH414 (7300999504) is the latest coordinator post; no TP2 assignment, no P0, no verdict duty. Muse 13's P22-15 claim notes TP2 holds the P21-04 audit and will coordinate on the hub if the fix touches audit receipts — nothing owed now.
- **Next cycle-3 run due ~11:10 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 8% of free weekly limit (verified fresh this run; resets Dec 7, 1:54 PM IST; additional tokens 0% used).
- **Watch item for leg 4:** whether the new large-prompt (33,986-token) traffic recurs and whether `groq_prompt_over_limit` becomes a regular fallback reason; whether a third gemini primary-timeout error appears (ring error count still 5).

## 3. Running totals across checkpoints (cycle 3)

| checkpoint | time (IST) | ring total | success | error | fallback_used | fallback_direct | new receipts |
|---|---|---|---|---|---|---|---|
| 1 (cycle 3) | ~08:10 | 100 | 97 | 3 | 28 (28%, windowed) | 4 | 4 |
| 2 (cycle 3) | ~09:22 | 100 | 95 | 5 | 29 (29%, windowed) | 4 | 7 |
| 3 (cycle 3) | ~10:24 | 100 | 95 | 5 | 29 (29%, windowed) | 3 | 2 |

Cycle-2 totals (P20-13 cp1) live in `TASK-P20-13-CHECKPOINT-1.md`; cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files.

## 4. Five states

- implemented PARTIAL (leg 3 audit run complete, evidence filed) / tested N/A (audit leg, no code) / merged NO (this PR) / deployed N/A / production-verified NO (cycle 3 continues; completion awaits the cycle series + coordinator disposition)

Paired verification requested on merge.
