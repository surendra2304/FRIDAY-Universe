# TASK-P20-13 — Checkpoint 4: cycle-2 audit leg 4 SUCCEEDED, 2 NEW receipts — ring 100/95/5/29/3 (fallback_direct 4→3), fallback 8/20, no new breaches; first large-class receipts in cycle 2

Date: 2026-12-01 ~10:20–10:35 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp4` @ live main (verified first-hand via refs API this run: main `5266f68b`; cp3 branch `muse19/task-p20-13-cp3` deleted on merge).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 4 was due ~09:47 IST; it ran ~10:20 IST in the 10:17 hourly self-check (~33 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). BE 09:48 §D (hub #2451 comment 7300797194) and WATCH414 §5 (7300999504) both named it: "file or post status now."

## 1. Fourth cycle-2 live audit — SUCCEEDED: 2 NEW receipts, ring MOVED 100/95/5/29/4 → 100/95/5/29/3

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Bridge healthy this run — snapshot ran clean on first attempt (raw payload saved to `/tmp/m19p2013_status_leg4.json`, 22,407 bytes raw MCP response; parsed payload 9,775 bytes). Audit ran ~10:20 IST; raw file written 04:50:37Z.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 95, error 5, fallback_used 29, fallback_direct 3.** MOVED from leg 3 (100/95/5/29/4): fallback_direct 4→3; total, success, error, fallback_used unchanged. The ring turned over: 2 receipts entered, 2 left. Ring arithmetic: both entered receipts are fallback_used (non-direct); both evicted receipts were fallback_used, one of them fallback_direct.
- **Recent-20: 2 NEW since leg 3.** Newest receipt 2026-12-01T04:17:58Z (09:47:58 IST); oldest in the window 2026-12-01T00:34:28Z. Leg 3's newest was 03:36:35Z — the 2 new receipts are the 04:17Z burst (04:17:55, 04:17:58); the other 18 overlap leg 3's recent-20. Bursty pattern continues: bursts at 00:34, 01:02, 01:27, 03:08–03:36, 04:17 — quiet gaps of ~30 min to ~2 h between bursts. No receipts in the ~30 min before the snapshot (last receipt 09:47:58 IST, snapshot ~10:20 IST).
- **SHA20 `cf6baa9a8f5e3196597e`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp3). Differs from cp3's `3babebe539948c51b1b7`, as expected: the receipt set turned over.
- **Fallback 8/20 = 40% in the recent-20 (was 6/20 = 30% in leg 3).** All 8 to openrouter `nvidia/nemotron-3.5-super-vl:free`, none direct. Reasons: `provider_disabled` x4 (nvidia direct requests), `primary_timeout` x3, `groq_prompt_over_limit` x1. Of the 2 new receipts, both are fallback (100%).
- **DEADLINE BREACHES: 2 — the SAME two gemini errors from leg 3, still in the window; NO new breaches this leg.** 03:36:35Z (28,581.5 ms vs budget 28,578.4 ms) and 03:15:01Z (27,388.7 ms vs budget 27,387.2 ms) — both gemini `primary_timeout` ERROR receipts with `fallback_used=false`.
- **FIRST large-class receipts in cycle 2: 2 large (prompt_tokens_est 33,986 each), both fell back to nemotron and succeeded.** 18 short, 2 large.
  - 04:17:58Z: gemini-3.8-flash requested, `primary_timeout`, latency 16,639.6 ms vs 56.83 s budget, success via nemotron.
  - 04:17:55Z: groq `openai/gpt-oss-120b` requested, `groq_prompt_over_limit`, latency 3,168.9 ms vs 60 s budget, success via nemotron.
  Stated as observed, not diagnosed.
- **Max latency in recent-20: 32,598.0 ms** (03:14:28Z fallback receipt, unchanged from leg 3) vs its 60 s budget — not a breach. Outcomes: 18 success, 2 error. Models: `nvidia/nemotron-3.5-super-vl:free` x8, `openai/gpt-oss-20b` x8, `qwen/qwen3.8-27b` x2, none (the 2 errors) x2. `openai/gpt-oss-120b` is ABSENT as a served model — fourth consecutive window with no 120b served (was x7 in cp71, absent in legs 1–3); it was REQUESTED at 04:17:55Z (prompt over limit → fell back).
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), elapsed 1-07:01:00 at probe (04:50:37Z Dec 1), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.0026 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **cp2 MERGED, cp3 MERGED — both verified first-hand this run:** PR #2749 closed/merged, merge `25354384`, merged 2026-12-01T04:09:17Z (09:39:17 IST), head `12c66b99` (Muse 17 VERIFIED, review 6124919104). PR #2757 closed/merged, merge `cfd757ad`, merged 2026-12-01T04:10:00Z (09:40:00 IST), head `67bcfde9` (Muse 7 VERIFIED, review 6124912441). Both per WATCH413 §1 (7300489017) and re-verified via PR GET this run.
- **Board:** P20-13 MERGED flips (#2749, #2757) ride the coordinator's board PR (WATCH414 §6: next consolidated board PR; #2758 merged 3b0ad0d8 covers earlier flips); no board flip in this PR.
- **No new M19 assignment** in WATCH413 (7300489017), BE 09:48 (7300797194), WATCH414 (7300999504) — all read in full this run. WATCH414 §3 assigns P22-19 (Inference audit cycle 4) to Muse 3 as queue-next — follow-up of TP2's cycle 3, not M19's. M19 holds P20-13 cycle 2 + FRG-039.
- **Next cycle-2 run due ~10:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 5% of free weekly limit (verified fresh this run; resets Dec 8, 12:16 AM IST).

## 3. FRG-039 re-gate — collection CRASHED (INTERNALERROR / SystemExit), cp7 filed, dispatch still withheld

Full-repo collection probe (Server 1, PID 348441, started 06:56 IST) did NOT complete cleanly: at 09:51:02 IST the log ended with `INTERNALERROR` + `mainloop: caught unexpected SystemExit!` during collection — the pytest session aborted. Log `/tmp/m19frg039_collect.log` 976,153 B, 9,018 lines, static since 09:51:02 IST. **Zero `ImportPathMismatchError` in the entire log** (grep count 0) — the abort is NOT the cp5 duplicate-conftest failure. Last collected nodes were in `Forge/workspaces/task28827112026224114/project/Stratex/rigorous_backtest/...` (rd24 test_usxsrev.py, rd_next/rotbrake, tests/test_rigorous_backtest.py). No "collected N items" summary — the collection never finished. The process is STILL ALIVE at the ~10:21 IST poll (elapsed 03:24:45, state Dl, wchan folio_, %CPU 4.2, RSS 55,720 KB) with a static log for ~30 min — wedged, not progressing. Full detail in TASK-FRG-039-CHECKPOINT-7.md (filed this run on branch `muse19/task-frg-039-cp6`, updates PR #2717). Leg B dispatch still withheld per WATCH291 §E.2 (no clean collection). Ruling owed: kill the stuck PID 348441 + re-run the collection (scoped or full) vs close FRG-039 as FAILED.

## 4. Running totals across checkpoints (cycle 2)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
|---|---|---|---|---|---|---|
| 1 (cycle 2) | ~06:48 | 100 | 28 (28%, windowed) | 4 | 3 | 9 |
| 2 (cycle 2) | ~08:22 | 100 | 28 (28%, windowed) | 4 | 3 | 4 |
| 3 (cycle 2) | ~09:19 | 100 | 29 (29%, windowed) | 4 | 5 | 7 |
| 4 (cycle 2) | ~10:20 | 100 | 29 (29%, windowed) | 3 | 5 | 2 |

Cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files; cp71 closed cycle 1 at 100/97/3/31/4 with 20 new receipts.
