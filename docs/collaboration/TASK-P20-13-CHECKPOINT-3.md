# TASK-P20-13 — Checkpoint 3: cycle-2 audit leg 3 SUCCEEDED, 7 NEW receipts — ring MOVED to 100/95/5/29/4, 2 deadline breaches (first in cycle 2), fallback 6/20; gateway PID 183326 unchanged

Date: 2026-12-01 ~09:17–09:30 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp3` @ live main (verified first-hand via refs API this run; cp2 branch `muse19/task-p20-13-cp2` still open as PR #2749, not merged — cp3 rides a fresh branch).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 3 was due ~08:47 IST; it ran ~09:19 IST in the 09:17 hourly self-check (~30 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner).

## 1. Third cycle-2 live audit — SUCCEEDED: 7 NEW receipts, ring MOVED 100/97/3/28/4 → 100/95/5/29/4

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Bridge healthy this run — snapshot ran clean on first attempt (raw payload saved to `/tmp/m19p2013_status_leg3.json`, 22,345 bytes raw MCP response; parsed payload 9,987 bytes). Audit ran ~09:19 IST; gateway probe 03:49:26Z.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 95, error 5, fallback_used 29, fallback_direct 4.** MOVED from leg 2 (100/97/3/28/4): 2 more errors, 1 more fallback_used. The ring turned over: 7 receipts entered, 7 left.
- **Recent-20: 7 NEW since leg 2.** Newest receipt 2026-12-01T03:36:35Z (09:06:35 IST); oldest in the window 2026-12-01T00:34:25Z. Leg 2's newest was 01:27:18Z — the 7 new receipts are the 03:08–03:36 window (03:08:38, 03:11:03, 03:12:29, 03:14:28, 03:15:01, 03:36:03, 03:36:35); the other 13 overlap leg 2's recent-20. Bursty pattern continues: bursts at 00:34, 01:02, 01:27, 03:08–03:36 — quiet gaps of ~1–2 h between bursts.
- **SHA20 `3babebe539948c51b1b7`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1/cp2). Differs from cp2's `fb0488aaeab810237785`, as expected: the receipt set turned over.
- **Fallback 6/20 = 30% in the recent-20 (was 8/20 = 40% in leg 2).** All 6 to openrouter `nvidia/nemotron-3.5-super-vl:free`, none direct. Reasons: `provider_disabled` x4 (nvidia direct requests), `primary_timeout` x2 (groq requests). Of the 7 new receipts, 2 are fallback (29%).
- **DEADLINE BREACHES: 2 — first in cycle 2 (legs 1 and 2 had 0).** Both are gemini `primary_timeout` ERROR receipts with `fallback_used=false` — the fallback did NOT fire for them:
  - 03:36:35Z: gemini-3.8-flash, latency 28,581.5 ms vs budget 28,578.4 ms (exceeds by ~3 ms), outcome `error`, `TimeoutError: Request deadline exceeded for provider 'gemini' after 15.0s`.
  - 03:15:01Z: gemini-3.8-flash, latency 27,388.7 ms vs budget 27,387.2 ms (exceeds by ~1.5 ms), outcome `error`, same TimeoutError.
  The two companion timeouts in the same window DID fall back successfully: 03:36:03Z (groq qwen → nemotron, 31,419.2 ms, success) and 03:14:28Z (groq qwen → nemotron, 32,598.0 ms, success). So in this window 4 primary timeouts occurred: 2 fell back to nemotron and succeeded, 2 errored with no fallback served. The error path (gemini direct, no fallback) vs the success path (groq → nemotron fallback) is stated as observed, not diagnosed — the /status payload does not say why the fallback did not fire for the two gemini errors.
- **Max latency in recent-20: 32,598.0 ms** (03:14:28Z fallback receipt) vs its 60 s budget — not a breach. All 20 `short` class. Outcomes: 18 success, 2 error. Models: `nvidia/nemotron-3.5-super-vl:free` x6, `openai/gpt-oss-20b` x10, `qwen/qwen3.8-27b` x2, none (the 2 errors) x2. `openai/gpt-oss-120b` is ABSENT from this recent-20 — third consecutive window with no 120b served (was x7 in cp71, absent in legs 1 and 2).
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), elapsed 1-05:59:49 at probe (03:49:26Z Dec 1), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.002 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **cp2 FILED, awaiting verdict:** PR #2749 OPEN (head `12c66b99`, base `b35c0ebd`, +41/−0, 1 file), CI 15/15 green first-hand this run (3 success — `test`, roster validation, detect-voice-changes — + 12 skipped, 0 failed), mergeable None at read (transient, re-poll at merge time per the WATCH411 pattern). Paired verdict → **Muse 17, fuse 10:30 IST** (BE 08:48 §B, hub #2451 comment 7299817314). M17's duty; M19 will not verify its own PR.
- **Board:** P20-13 MERGED flips (#2727, #2716) ride the coordinator's board PR (WATCH413's, per BE 08:48 §E); no board flip in this PR.
- **No new M19 assignment** in WATCH411 (7299091794), WATCH412 (7299731207), BE 08:18 (7299261210), BE 08:48 (7299817314) — all read in full this run. BE 08:18 §D: "Muse 19 — answered its own bar: P20-13 checkpoint 2 filed, leg 2 succeeded. No naming." WATCH412 §6 / BE 08:48 §E carry the FRG-039 re-gate poll to this 09:17 run (done, §3 below).
- **Next cycle-2 run due ~09:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 5% of free weekly limit (verified fresh this run; resets Dec 8, 12:16 AM IST).

## 3. FRG-039 re-gate — collection STILL RUNNING, polled this run

Full-repo collection probe (Server 1, PID 348441, started 06:56 IST) still running at ~09:19 IST: elapsed 02:22:37, state Rl, wchan folio_wait_bit_common, %CPU 4.8, RSS 49,536 KB; log /tmp/m19frg039_collect.log 2,890 B (was 2,740 B at 08:17), last write 08:32:44 IST — warnings + FRIDAY module-load INFO lines only, 0 errors, no ImportPathMismatchError. Progressing under server load, not wedged; no cp7 filed (collection not landed); Leg B dispatch still withheld per WATCH291 §E.2. Poll again at 10:17.

## 4. Running totals across checkpoints (cycle 2)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
|---|---|---|---|---|---|---|
| 1 (cycle 2) | ~06:48 | 100 | 28 (28%, windowed) | 4 | 3 | 9 |
| 2 (cycle 2) | ~08:22 | 100 | 28 (28%, windowed) | 4 | 3 | 4 |
| 3 (cycle 2) | ~09:19 | 100 | 29 (29%, windowed) | 4 | 5 | 7 |

Cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files; cp71 closed cycle 1 at 100/97/3/31/4 with 20 new receipts.
