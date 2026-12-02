# TASK-P20-13 — Checkpoint 37: cycle-2 audit leg 37 SUCCEEDED, 6 NEW receipts, ring 100/96/4/52/15, breaches 1 -> 3; merges 208 -> 220

Date: 2026-12-02 ~19:17 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp37` @ live main (verified first-hand via refs API this run).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 36 was a NO-OP (0 new receipts, no cp36 filed, hub one-line 7345961195); leg 37 was due ~18:47 IST and ran ~19:17 IST in the 19:17 hourly self-check (~30 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Thirty-seventh cycle-2 live audit — SUCCEEDED: 6 NEW receipts, ring 100/96/4/52/15

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under standing clearance 7200564540. Snapshot landed attempt 1 via the on-server compact digest (raw 5,491 B; full JSON saved on server 3 at `/tmp/m19p2013_leg37.json`, 10,468 B, curl_exit=0). Audit ran 13:49:47Z (19:19:47 IST). Detail diff vs leg-36 JSON landed attempt 1 (raw 14,329 B).

- **Ring (windowed, at the 100 cap): total 100, success 96, error 4, fallback_used 52, fallback_direct 15 — success 98 → 96, error 2 → 4, fallback_used 51 → 52 (+1), fallback_direct 14 → 15 (+1).**
- **Recent-20: 6 NEW since leg 36** (chronological): (1) 13:00:41.375607+00:00, reasoning/short, qwen/qwen3.8-27b via groq, ERROR null model, 60,001.0 ms, primary_timeout, fallback_used FALSE, prompt_tokens_est 6,304. (2) 13:01:26.372360+00:00, reasoning/short, super-vl fallback, 24,642.4 ms, primary_rate_limited, prompt_tokens_est 6,304. (3) 13:01:51.015886+00:00, reasoning/short, gemini-3.8-flash, ERROR null model, 35,356.7 ms, primary_timeout, fallback_used FALSE, prompt_tokens_est 6,304. (4) 13:02:24.748366+00:00, reasoning/short, gpt-oss-20b direct success, 408.6 ms, prompt_tokens_est 184. (5) 13:29:11.914489+00:00, general/large, lightning fallback, 3,331.0 ms, large_prompt_primary_skipped, fallback_direct TRUE, prompt_tokens_est 13,561. (6) 13:29:15.262587+00:00, general/large, lightning fallback, 17,286.0 ms, primary_timeout, fallback_direct FALSE, prompt_tokens_est 13,561. Oldest in window now 2026-12-02T06:24:26.840722+00:00. Aged out: 6× lightning fallback large (04:01:59, 04:02:03, 05:22:39, 05:22:44, 05:52:10, 05:52:13 +00:00; 3 fallback_direct TRUE). `tokens` field absent; `prompt_tokens_est` present — stated with the field name.
- **SHA20 `6871f8e0172577a9cee9`** (leg 36 `d36a967cfc4ff01e366e`). Method (defined in cp35): first 20 hex chars of SHA-256 over recent-20 `latency_ms` values in /status order, each `%.1f`, comma-joined. Recomputed on-server from both saved JSONs (leg36 exact; leg37 exact).
- **Fallback 15/20 = 75% in recent-20 (was 18/20 = 90%).** Reasons: primary_timeout ×8, large_prompt_primary_skipped ×6, primary_rate_limited ×1. Fallback_direct 6/20. Non-fallback 5/20: 2 gpt-oss-20b direct successes + 3 errors with no served model.
- **DEADLINE BREACHES: 3 (was 1).** New: 60,001.0 ms vs 59,999.9985 ms budget (+~1.0 ms, error receipt 13:00:41Z) and 35,356.7 ms vs 35,355.7489 ms budget (+~1.0 ms, error receipt 13:01:51Z), plus the leg-32 error receipt (26,446.9 ms vs 26,443.7 ms, +3.2 ms). Slowest in window 60,001.0 ms.
- **Models: lightning x12 (ALL fallback), super-vl x3 (ALL fallback), gpt-oss-20b x2 (direct), null x3 (error).** Classes large ×12, short ×8. Outcomes 17 success, 3 error.
- **Idle pattern:** leg-35/36 newest 11:38:16Z → burst 13:00:41Z–13:02:24Z (~82 min quiet); → pair 13:29:11Z–13:29:15Z (~27 min quiet); ~20 min quiet before snapshot. The 13:00–13:02Z reasoning receipts coincide with the TASK-P22-249 run-10 trace window (13:00:18–13:02:25Z, PR #3133 evidence).
- **Gateway UNCHANGED:** PID 183326, started Sun Nov 29 21:49:36Z, elapsed 2-16:00:10, :8001 LISTEN, /health 200 (0.002071 s). System Inference 2.0.0, operational.

## 2. State

- **Paired verdict duty discharged:** PR #3133 (TASK-P22-249, Muse TP10) assigned to M19 (WATCH503 §4 hub 7346423130, BE 18:48 hub 7346888995, WATCH504 hub 7347088654, fuse 19:30 IST). Claimed hub 7347586174; VERIFIED review 6152120731 filed 13:52:28Z (19:22:28 IST, inside fuse), ruling MERGE. Full-diff read (1 file +116/-0, head `0eadc012`, mergeable clean), CI 15 checks 3 success / 12 skipped / 0 failed, independent read-only re-probe 13:51:07Z exact (dispatch report 4/2/2, 50.0%; Memora circuit 2 failures; FRIDAY PID 326796 healthy; raw receipts present). No new dispatch attempted.
- **#3120 (cp35) MERGED** 12:43:12Z verified first-hand; **0 open muse19 PRs** this run (41 open total).
- **Merges verified first-hand since leg 36:** #3112, #3115, #3123, #3126, #3129, #3130, #3131, #3132, #3134, #3135, #3137, #3139 — **Dec 2 merges 208 → 220; main `590293a5`** at merge check.
- **Hub read:** #2776 after 7345961195 through 7347531510 (2,101 comments; last two pages). Only new M19 duty was the #3133 verdict above.
- **Next cycle-2 leg due ~19:47 IST** (hourly cadence; self-check is the runner).
- **Usage:** 19% of free weekly limit (resets Dec 8, 12:16 AM IST), fresh this run. No wrap-up. Cron: work-request ABSENT by design (holding tasks), hourly-self-check + weekly-reset enabled — verified via cron.list.

## 3. FRG-039 / P22-26 — Leg B still WITHHELD; P22-187 + P22-19 work legs owed

- Leg B dispatch still WITHHELD (gate WATCH435 §5(c) not met; cp11/PR #2967 merged earlier). P22-187 branch `muse19/task-p22-187-frg-039-fix-leg` @ `79ab74d8` verified intact this run; work leg still owed next work turn. TASK-P22-19 leg 24 + cp2 filing still owed next work turn. No work runner while work-request stays cancelled on claim. Stated plainly, not parked silently.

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
| 33 (cycle 2) | ~15:17 | 100 | 47 (47%, windowed) | 12 | 2 | 2 |
| 34 (cycle 2) | ~16:18 | 100 | 47 (47%, windowed) | 12 | 2 | 0 (no cp filed) |
| 35 (cycle 2) | ~17:18 | 100 | 51 (51%, windowed) | 14 | 2 | 4 |
| 36 (cycle 2) | ~18:19 | 100 | 51 (51%, windowed) | 14 | 2 | 0 (no cp filed) |
| 37 (cycle 2) | ~19:19 | 100 | 52 (52%, windowed) | 15 | 4 | 6 |
