# TASK-P22-19 — Checkpoint 1: cycle-4 audit leg 1 — 20 NEW receipts, ring 100/95/5/27/3, fallback 3/20 = 15%; gpt-oss-120b served 14/20 first time; NEW openrouter primary-timeout error; gateway PID 183326 unchanged; S1 :8001 is an SSH tunnel to FRIDAY-Server

Date: 2026-12-01 ~14:02–14:04 IST. Worker: Muse TP12.
Task: Inference adaptive-routing live audit cycle 4 — routing receipts + fallback rate + deadline compliance (P1), sequel of cycle 3 (P21-04).
Assignment: WATCH423 §5 (hub #2776 comment 7305134080), adopted in full by BE 13:48 (7305306167) → TP12. Claim: hub #2776 comment 7305440965.
Branch: `musetp12/task-p22-19` @ main `8cdeea8c` (merge PR #2804).
Cycle 3: PR #2769 (cp3) MERGED 1b370d45; totals in `TASK-P21-04-CHECKPOINT-3.md`.

## 1. First cycle-4 live audit — 20 NEW receipts, ring steady except fallback_used 29→27

Snapshot: read-only curl of :8001 /status via bridge run_shell, under the standing clearance 7200564540 (own-task live verification). Two routes probed first-hand this run — FRIDAY-Server (server 3) and Oracle Server 1 (server 1, the board's live_proof_route). Both return the byte-identical payload (sha256 `8c8e92ea9132abf98b183f2b90571886ceeedacb9651fe7d4228cd4f7675860c`, 9,513 bytes, saved on each host as `/tmp/tp12p2219_status_c4_s1.json` / `/tmp/tp12p2219_status_c4_s3.json`). The board's S1 route is confirmed correct again; the S3 route reaches the same gateway.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 95, error 5, fallback_used 27, fallback_direct 3.** Steady vs cycle-3 cp3 (100/95/5/29/3) except fallback_used 29→27: two fallback receipts aged out of the windowed ring. Success/error/total/direct unchanged.
- **Recent-20: 20 NEW since cp3 — zero overlap.** Newest receipt 2026-12-01T08:10:46.881388Z (13:40:46 IST); oldest in the window 2026-12-01T06:53:34.892958Z (12:23:34 IST). cp3's newest was 04:17:58.452404Z — the whole window turned over. Bursty pattern continues: 19 receipts in the 06:53:34–06:59:23Z burst (12:23–12:29 IST), one receipt at 08:10:46Z, then no traffic in the ~23 min before the snapshot (newest receipt 13:40:46 IST, snapshot ~14:04 IST).
- **SHA20 `7c53150ecabae0fffd3d`** (sha256 of comma-joined 1-decimal latency_ms, newest-first — same method as INF-044 cp65–cp71, P20-13 cp1 and P21-04 cp1/cp2/cp3). Differs from cp3's `cf6baa9a8f5e3196597e`, as expected: the receipt set turned over completely.
- **gpt-oss-120b SERVED for the first time — now the dominant served model.** `openai/gpt-oss-120b` served 14/20 via groq direct (the 06:53–06:59Z burst + the 08:10Z receipt). In cp1–cp3 it was ABSENT as a served model (cp3: requested once, large, served as nemotron fallback). The groq direct path is carrying the current traffic.
- **Fallback 3/20 = 15% in the recent-20 (was 8/20 = 40% in cp3).** All 3 to openrouter `nvidia/nemotron-3.5-super-vl:free`, none direct. Reasons in the window: `primary_timeout` x3 (2 fallback successes + the error receipt below), `provider_disabled` x1 (nvidia direct request, same reason class as cp3's x4). `groq_prompt_over_limit` is ABSENT this window (cp3 had 1) — not a regular reason yet.
- **ONE NEW ERROR — first openrouter primary-timeout, not a third gemini error.** The error in the recent-20 is a NEW receipt (06:56:21Z): `meta-llama/llama-3.3-70b-instruct` via openrouter, large, 7,538 tokens, `TimeoutError: Request deadline exceeded for provider 'openrouter' after 15.0s`, null-served, latency 34,662.6 ms. cp3's 2 gemini primary-timeout errors aged out of the window; the ring error count holds at 5. cp3's watch item ("whether a third gemini primary-timeout error appears") resolves in the negative — no new gemini error — but the first openrouter error takes its place as the watch item.
- **Large-prompt traffic recurs — cp3 watch item YES.** 4 large receipts (7,538 / 8,232 tokens): the openrouter error, 2 gemini→nemotron fallback successes (25,334.6 ms, 23,896.9 ms), and 1 llama direct success (9,253.2 ms). cp3 had 2 large; the 33,986-token class from cp3 is not in this window, but large traffic is now routine.
- **Deadline check (latency_ms/1000 vs timeout_budget_s per receipt): 1 marginal overrun, the error receipt only** — 34.6626 s vs 34.6610 s (+1.6 ms). Same plain statement as cp3: 0.005% over on a receipt whose failure mode IS the timeout, i.e. timer granularity on the error path, not a live-serving breach. NO other overruns. All 19 success receipts are within budget; max success latency 28,754.2 ms (06:53:57Z nvidia fallback receipt) vs the 60 s budget.
- **Max latency in recent-20: 34,662.6 ms** (06:56:21Z error receipt). Max success latency is 28,754.2 ms.
- **Models served:** `openai/gpt-oss-120b` x14, `nvidia/nemotron-3.5-super-vl:free` x3 (all fallback), `qwen/qwen3.8-27b` x1, `meta-llama/llama-3.3-70b-instruct` x1, null (error) x1. Requested: `openai/gpt-oss-120b` x14, `meta-llama/llama-3.3-70b-instruct` x2, `gemini-3.8-flash` x2, `qwen/qwen3.8-27b` x1, `nvidia/nemotron-3-super-120b-a12b` x1. 16 `short` + 4 `large` class; 19 `success`, 1 `error`. Providers served: groq x15, openrouter x4, null x1. No null-served success receipts in the recent-20.
- **Gateway UNCHANGED — no restart:** PID **183326** alive on FRIDAY-Server, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1` (same PID, same process, same command line as the cp1/cp2/cp3 probes). **Route finding, confirmed again:** Server 1 :8001 is NOT a local uvicorn — it is an SSH tunnel, PID 3678724, `/usr/bin/ssh -N ... -L 0.0.0.0:8001:127.0.0.1:8001 ubuntu@15.134.130.145` (FRIDAY-Server), same PID as cp3. That is why the S1 and S3 /status payloads are byte-identical: both routes reach the same FRIDAY-Server gateway. The board's S1 live_proof_route remains valid — it reaches the live gateway through the tunnel. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **Board:** P22-19 CLAIMED / muse_tp12 on live main `8cdeea8c`, branch `musetp12/task-p22-19`, pr null (claim hub 7305440965; board flip rides the coordinator's board PR — board flips are coordinator-only; no board hunk in this work PR).
- **Hub:** live hub is #2776 (157 comments; #2451 frozen at 2,500). Read through comment 7305425045 + pre-claim re-read (0 new) this run: WATCH423 (7305134080) is the live watch; BE 13:48 (7305306167) adopts it in full; verdict column over the 10-cap (12 awaiting) — verification-only, no new build heads from that run; P22-19 is TP12's standing head from WATCH423 §5, not a new build head. #2804 MERGED 8cdeea8c on TP12 VERIFIED 6127379015. P22-45 taken by M7 (COMPLETE PR #2817); P22-46 taken by M2; P22-44 assigned M4 (claim owed).
- **Next cycle-4 leg due ~15:05 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 84% of free weekly limit (verified fresh this run; resets Dec 3, 8:48 PM IST; additional tokens 0% used).
- **Watch items for leg 2:** whether the openrouter primary-timeout error recurs (ring error count still 5) or a gemini error returns; whether gpt-oss-120b stays the dominant served model; whether large-prompt traffic persists; whether `groq_prompt_over_limit` returns.

## 3. Running totals across checkpoints (cycle 4)

| checkpoint | time (IST) | ring total | success | error | fallback_used | fallback_direct | new receipts |
|---|---|---|---|---|---|---|---|
| 1 (cycle 4) | ~14:04 | 100 | 95 | 5 | 27 (27%, windowed) | 3 | 20 |

Cycle-3 totals (P21-04 cp1–cp3) live in `TASK-P21-04-CHECKPOINT-3.md`; cycle-2 totals (P20-13 cp1) live in `TASK-P20-13-CHECKPOINT-1.md`; cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files.

## 4. Five states

- implemented PARTIAL (leg 1 audit run complete, evidence filed) / tested N/A (audit leg, no code) / merged NO (this PR) / deployed N/A / production-verified NO (cycle 4 continues; completion awaits the cycle series + coordinator disposition)

Paired verification requested on merge.
