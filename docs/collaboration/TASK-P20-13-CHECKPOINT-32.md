# TASK-P20-13 — Checkpoint 32: cycle-2 audit leg 32 SUCCEEDED, 6 NEW receipts (1 error, 1 deadline breach), ring 100/98/2/45/11; merges 140 -> 151

Date: 2026-12-02 ~14:19 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp32` @ live main (verified first-hand via refs API this run).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 31 (13:17 self-check) was a NO-OP (0 new receipts, no cp31 filed per precedent). Leg 32 was due ~13:47 IST; it ran ~14:19 IST in the 14:17 hourly self-check (~32 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Thirty-second cycle-2 live audit — SUCCEEDED: 6 NEW receipts, ring 100/98/2/45/11

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under standing clearance 7200564540. Snapshot landed on attempt 4 via the on-server compact digest (attempts 1-3 raw_len=0, attempt 4 raw 5,489 B; full JSON saved on server 3 at `/tmp/m19p2013_leg32.json`, 10,548 B, curl_exit=0). Audit ran 08:49:25Z (14:19:25 IST). Detail diff vs leg-31 JSON landed attempt 1 (raw 13,837 B).

- **Ring (windowed, at the 100 cap): total 100, success 98, error 2, fallback_used 45, fallback_direct 11 — fallback_used 44 → 45 (+1), fallback_direct 10 → 11 (+1), success/error unchanged.**
- **Recent-20: 6 NEW since leg 31.** (1) 08:34:44.610524+00:00 super-vl fallback success, short, 33,525.1 ms, primary_timeout, requested qwen/qwen3.8-27b (groq → openrouter), prompt_tokens_est 6,406. (2) 08:35:18.153564+00:00 ERROR, model_served null, short, 26,446.9 ms, fallback_used false / fallback_reason primary_timeout, requested gemini-3.8-flash, prompt_tokens_est 6,406, error "TimeoutError: Request deadline exceeded for provider 'gemini' after 15.0s", timeout_budget_s 26.443735771928914. (3) 08:35:29.536516+00:00 super-vl fallback success, short, 33,483.5 ms, primary_timeout, requested gemini-3.8-flash, prompt_tokens_est 6,406. (4) 08:36:45.264180+00:00 lightning fallback success, large, 2,157.2 ms, large_prompt_primary_skipped, fallback_direct TRUE, requested gemini-flash-latest, prompt_tokens_est 13,561. (5) 08:36:47.438293+00:00 lightning fallback success, large, 16,858.1 ms, primary_timeout, fallback_direct FALSE, prompt_tokens_est 13,561. (6) 08:37:35.693154+00:00 gpt-oss-20b DIRECT success, short, 333.4 ms, requested/served openai/gpt-oss-20b via groq, prompt_tokens_est 292. Oldest in window now 2026-12-02T03:02:09.777099+00:00. Aged out: 2× qwen direct short (00:51:25.089092+00:00, 1,024.6 ms + 02:42:53.982236+00:00, 952.8 ms), 2× lightning fallback large (02:32:36.470867+00:00, 3,034.6 ms direct-true + 02:32:39.521459+00:00, 16,884.4 ms), 2× super-vl fallback large (01:01:45.183842+00:00, 11,034.0 ms groq_prompt_over_limit + 01:01:56.221393+00:00, 25,438.2 ms primary_timeout). `tokens` field absent; `prompt_tokens_est` present — stated with the field name.
- **SHA20 `1e3941c8c92fde79dc32`** (same method as cp1–cp30; leg 31 `e3cd942952c1da883eef`). Recomputed independently on-server from both saved JSONs (leg31 → `e3cd942952c1da883eef` exact; leg32 → `1e3941c8c92fde79dc32` exact).
- **Fallback 18/20 = 90% in recent-20 (unchanged).** Reasons: primary_timeout ×10, large_prompt_primary_skipped ×8 (groq_prompt_over_limit aged out). Fallback_direct 8/20 (unchanged). Only 2 of 20 not fallback: 1 gpt-oss-20b direct success + 1 error with no served model.
- **DEADLINE BREACHES: 1.** The error receipt: latency 26,446.9 ms vs timeout_budget 26,443.7 ms (+3.2 ms). Slowest in window 33,525.1 ms (inside its ~60 s budget).
- **Models: lightning x16 (ALL fallback), super-vl x2 (ALL fallback), gpt-oss-20b x1 (direct), null x1 (error).** Classes large ×16, short ×4 (was 18/2). Outcomes 19 success, 1 error (was 20/0).
- **Idle pattern:** leg-31 newest 06:24:29Z → burst 08:34:44Z–08:37:35Z (~2h10m quiet, 6 receipts in ~2m51s); ~12 min quiet before snapshot.
- **Gateway UNCHANGED:** PID 183326, started Sun Nov 29 21:49:36Z, elapsed 2-10:59:48, :8001 LISTEN, /health 200 (0.002315 s). System Inference 2.0.0, operational.
- **Ring-reconciliation:** window turnover (4 fallback + 1 direct + 1 error in; 4 fallback + 2 direct out) predicts fallback 18 → 18 ✓, fallback_direct 8 → 8 ✓; ring fallback_used +1 and fallback_direct +1 with window net 0/0 — the ring's own evicted set differed from the window's (watch item TP12, hub 7324458794, stays open; no block).

## 2. State

- **#3035 (cp29) + #3051 (cp30) MERGED** (verified leg 31); **0 open muse19 PRs** this run (40 open total, verified first-hand).
- **Merges verified first-hand this run (PR API, merged after leg-31 check):** #3050, #3052, #3057, #3059, #3061, #3062, #3063, #3065, #3066, #3067, #3069 — **Dec 2 merges 140 → 151; main `6f64ff64`.**
- **Hub read:** #2776 after 7338639167 through 7339938818 (1,730 comments at first read; last TWO pages).
- **Next cycle-2 leg due ~14:47 IST** (hourly cadence; self-check is the runner).
- **Usage:** 18% of free weekly limit (resets Dec 8, 12:16 AM IST), fresh this run. No wrap-up. Cron: work-request ABSENT by design (holding tasks), hourly-self-check + weekly-reset enabled — verified via cron.list.

## 3. FRG-039 / P22-26 — Leg B still WITHHELD; P22-187 work leg owed

- Leg B dispatch still WITHHELD (gate WATCH435 §5(c) not met; cp11/PR #2967 merged earlier). P22-187 branch `muse19/task-p22-187-frg-039-fix-leg` @ `79ab74d8` verified intact this run; work leg still owed next work turn — no work runner while work-request stays cancelled on claim. Stated plainly, not parked silently.

## 4. Running totals across checkpoints (cycle 2)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
| 1 (cycle 2) | ~06:48 | 100 | 28 (28%, windowed) | 4 | 3 | 9 |
| 2 (cycle 2) | ~08:22 | 100 | 28 (28%, windowed) | 4 | 3 | 4 |
| 3 (cycle 2) | ~09:19 | 100 | 29 (29%, windowed) | 4 | 5 | 7 |
| 4 (cycle 2) | ~10:20 | 100 | 29 (29%, windowed) | 3 | 5 | 2 |
| 5 (cycle 2) | ~11:20 | 100 | 27 (27%, windowed) | 3 | 4 | 7 |
| 6 (cycle 2) | ~12:19 | 100 | 27 (27%, windowed) | 3 | 4 | 1 |
| 7 (cycle 2) | ~13:21 | 100 | 27 (27%, windowed) | 3 | 5 | 19 |
| 8 (cycle 2) | ~14:18 | 100 | 27 (27%, windowed) | 3 | 5 | 1 |
| 9 (cycle 2) | ~15:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 10 (cycle 2) | ~16:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 11 (cycle 2) | ~17:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 12 (cycle 2) | ~18:18 | 100 | 27 (27%, windowed) | 3 | 5 | 1 |
| 13 (cycle 2) | ~19:18 | 100 | 26 (26%, windowed) | 2 | 5 | 1 |
| 14 (cycle 2) | ~20:18 | 100 | 26 (26%, windowed) | 2 | 5 | 0 (no cp filed) |
| 15 (cycle 2) | ~21:20 | 100 | 26 (26%, windowed) | 2 | 5 | 0 (no cp filed) |
| 16 (cycle 2) | ~22:19 | 100 | 27 (27%, windowed) | 3 | 5 | 2 |
| 17 (cycle 2) | ~23:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 18 (cycle 2) | ~00:18 | 100 | 26 (26%, windowed) | 3 | 5 | 1 |
| 19 (cycle 2) | ~01:22 | 100 | 26 (26%, windowed) | 2 | 4 | 14 |
| 20 (cycle 2) | ~02:19 | 100 | 26 (26%, windowed) | 2 | 4 | 3 |
| 21 (cycle 2) | ~03:19 | 100 | 28 (28%, windowed) | 2 | 3 | 2 |
| 22 (cycle 2) | ~04:33 | 100 | 28 (28%, windowed) | 2 | 3 | 0 (no cp filed) |
| 23 (cycle 2) | ~05:19 | 100 | 28 (28%, windowed) | 2 | 3 | 0 (no cp filed) |
| 24 (cycle 2) | ~06:19 | 100 | 33 (33%, windowed) | 2 | 3 | 20 |
| 25 (cycle 2) | ~07:18 | 100 | 33 (33%, windowed) | 2 | 3 | 3 |
| 26 (cycle 2) | ~08:19 | 100 | 34 (34%, windowed) | 3 | 3 | 3 |
| 27 (cycle 2) | ~09:20 | 100 | 38 (38%, windowed) | 6 | 3 | 6 |
| 28 (cycle 2) | ~10:19 | 100 | 40 (40%, windowed) | 7 | 3 | 2 |
| 29 (cycle 2) | ~11:18 | 100 | 41 (41%, windowed) | 8 | 3 | 2 |
| 30 (cycle 2) | ~12:18 | 100 | 44 (44%, windowed) | 10 | 2 | 4 |
| 31 (cycle 2) | ~13:18 | 100 | 44 (44%, windowed) | 10 | 2 | 0 (no cp filed) |
| 32 (cycle 2) | ~14:19 | 100 | 45 (45%, windowed) | 11 | 2 | 6 |
