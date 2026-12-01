# TASK-P20-13 — Checkpoint 19: cycle-2 audit leg 19 SUCCEEDED, 14 NEW receipts (qwen-2.5-coder debut), leg-7 breach AGED OUT, ring 100/96/4/26/2; #2931 + #2912 both MERGED by Surendra

Date: 2026-12-02 ~01:22–01:40 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp19` @ live main (verified first-hand via refs API this run; cp18 branch `muse19/task-p20-13-cp18` deleted on merge of #2931 per the repo pattern — not re-checked this run; no cp17 PR exists — leg 17 had zero new receipts, no checkpoint filed per precedent).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 19 was due ~00:47 IST; it ran ~01:22 IST in the 01:17 hourly self-check (~35 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). **WATCH456 §5 demanded leg-19 status in this self-check or re-slot next run — this filing IS that status; the re-slot is moot.** Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Nineteenth cycle-2 live audit — SUCCEEDED: 14 NEW receipts, leg-7 breach aged out

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Snapshot ran clean on first attempt (raw payload saved to `/tmp/m19p2013_status_leg19.json`, 22,207 bytes raw MCP response; parsed payload in `/tmp/m19p2013_leg19_parsed.json`). Audit ran ~01:22 IST (19:52Z).

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 96, error 4, fallback_used 26, fallback_direct 2 — success UP 95→96, error DOWN 5→4, fallback_used UNCHANGED at 26, fallback_direct DOWN 3→2.** The ring turned over by 14: 14 receipts entered (all success, 4 fallback, 0 fallback_direct, 0 error), 14 left (13 success, 1 error, 4 fallback, 1 fallback_direct). Arithmetic closes: success +1, error −1, fallback 0, direct −1. The evicted error receipt is the leg-7 llama breach (see below); the evicted fallback_direct receipt is not named — leg-18's full receipt list was wiped with /tmp, so only the count delta is recorded, not its model.
- **Recent-20: 14 NEW since leg 18.** Newest receipt 2026-12-01T19:51:27Z (01:21:27 IST) — `openai/gpt-oss-120b`, 1,688 tok, 3,877.8 ms, success, no fallback (short class, groq requested, direct). The leg-18 newest (2026-12-01T18:36:17Z, gemini-3.5-flash-lite) is still in the window, now 15th. Oldest in the window now 2026-12-01T08:10:46Z (qwen/qwen3.8-27b, 899.0 ms) — leg 18's oldest (06:55:47Z) has evicted.
- **New receipts in two bursts:** 19:04–19:10Z (00:34–00:40 IST, 3 receipts) and 19:44–19:51Z (01:14–01:21 IST, 11 receipts). Models among the 14 new: `openai/gpt-oss-120b` x7, `nvidia/nemotron-3.5-super-vl:free` x3, `openai/gpt-oss-20b` x2, `qwen/qwen3.8-27b` x1, **`qwen/qwen-2.5-coder-32b-instruct` x1 — first in the recent-20** (19:50:38Z, gemini-flash-latest requested, primary_timeout fallback, 48,881.0 ms).
- **SHA20 `4d3e84b915a7d3fa77d0`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp18; leg 18 recorded `a9a5c8bf68bcbb32deac`).
- **Fallback 6/20 = 30% in the recent-20 (was 3/20 = 15%).** Reasons: `provider_disabled` x3, `primary_timeout` x2, `large_prompt_primary_skipped` x1. 14 of the 20 in-window receipts served direct. Among the 14 new receipts, 4 fell back (qwen-2.5-coder primary_timeout; super-vl provider_disabled x3).
- **DEADLINE BREACHES: 0 in the window — the leg-7 llama 1.6 ms overrun has AGED OUT** (06:56:21Z, now older than the 08:10:46Z window floor). No new breach. The slowest receipt in the window, the qwen-2.5-coder fallback at 48,881.0 ms, is inside its 60 s budget.
- **gpt-oss-120b: 7 in the recent-20, all direct success (was 12 — five aged out as the window turned over 14).** Ninth consecutive window with 120b served.
- **Max latency in recent-20: 48,881.0 ms** (the qwen-2.5-coder fallback receipt). Outcomes: 20 success, 0 error. Models: `openai/gpt-oss-120b` x7, `nvidia/nemotron-3.5-super-vl:free` x3, `openai/gpt-oss-20b` x3, `qwen/qwen3.8-27b` x3, `nvidia/nemotron-3.5-lightning:free` x2, `qwen/qwen-2.5-coder-32b-instruct` x1, `gemini-3.5-flash-lite` x1. Classes: 18 short, 2 large.
- **Inference idle pattern:** leg-18 newest 00:06:17 IST → next receipt 00:34:33 IST (~28 min idle); 00:40:54 → 01:14:09 IST (~33 min idle); burst 01:14–01:21 IST ended the idle.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z, elapsed 1-22:02:40 at probe (19:52Z), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.001959 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **cp18 PR #2931 MERGED — verified first-hand this run:** state closed, merged True, merge `e33b737d41ffc2611f96b378ab9fc66301ad4154`, merged_at 2026-12-01T19:19:45Z (00:49:45 IST), merged_by **surendra2304**, head `d53ade53`, base `067f6eec`, +60/−0, 1 file. Paired verdict: Muse 8 VERIFIED, review 6138228001 (00:44:13 IST, inside the 01:45 fuse).
- **cp16 PR #2912 MERGED — verified first-hand this run:** state closed, merged True, merge `d05251522936d8536aa8a897b41c7ba7d6ca5450`, merged_at 2026-12-01T19:45:33Z (01:15:33 IST), merged_by **surendra2304**, head `cd756c13`, base `22a6d035`, +57/−0, 1 file. Paired verdict: Muse 7 VERIFIED, review 6138619169 (01:07:15 IST, inside the 02:15 fuse — BE 00:48 re-assigned from Muse 5 after M5 missed the 01:00 fuse; M5 flagged idle, P22-101 back to the pool).
- **Main at filing:** live main fetched fresh at commit time (see commit script output).
- **Hub read:** #2776 through comment 7323520373 (869 comments). **WATCH455 (7322669531), WATCH456 (7323487389), BE 00:18 (7321872061), BE 00:48 (7322983865), coordinator note 7323168089 (Gemini 1 stood down + NOON TARGET) read in full this run.** No new M19 head assignment, no M19 verdict duty. Verdict column: #2920 → M16, #2933 → M6, #2934 → TP1, #2935 → M13, #2937 → M8, #2938 → M9 (fuses 02:00–02:30 IST). **NOON TARGET (owner order): 100 production-verified by 12:00 IST today, 2 Dec; current 49** — verification-first tonight; not M19's head duty (M19 holds P20-13 + P22-26). Board PR #2932 MERGED (6db5e1e1); board blob on main now `c53a2011`, 1,002 records.
- **Next cycle-2 run due ~01:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** re-verified fresh this run (see §4 / hub status post). Not nearly gone — no wrap-up.

## 3. FRG-039 / P22-26 — dummy-env pass STILL RUNNING at 4h54m, log silent 1h21m; PID 645981 GONE (exited on its own)

- **Dummy-env pass poll 01:24:13 IST (19:54:13Z): PID 702616 ALIVE** — elapsed 04:54:08, state Dl, 4.0% CPU, RSS 72,948 KB, wchan `folio_…` (truncated). Log `/tmp/m19frg039_collect4.log` **UNCHANGED since 00:03:28 IST (3,241 B — no new output in ~1h21m)**; tail still the five VOI-046 malloc_trim lines (last 00:03:28, rss 83.4→82.9 MB). **0 ImportPathMismatchError, 0 `^ERROR`, 0 INTERNALERROR, 0 SystemExit; no summary yet.** At the first run's ~83-min pace the result was expected ~21:53 IST — **it has NOT landed; the pass is running long** (4h54m vs 83 min, ~3h past pace). Stated plainly, not hidden. Poll again next run.
- **PID 645981 (re-run #2, aborted 19:42:51 IST) GONE** — no ps row at the 01:24:13 IST poll (was alive, elapsed 05:58:55, at the 00:17 poll). It exited on its own sometime in the last ~67 min, the same pattern run #1's PID 564920 showed before exiting. **M19 killed nothing.** A confirmation re-probe is owed before the hub post states this as settled.
- **Gate still NOT MET; Leg B dispatch still WITHHELD** per WATCH435 §5(c). PR #2717 is MERGED (see §2 of cp18); the Leg B gate is the dummy-env pass result, which has not landed.

## 4. Running totals across checkpoints (cycle 2)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
|---|---|---|---|---|---|---|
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
