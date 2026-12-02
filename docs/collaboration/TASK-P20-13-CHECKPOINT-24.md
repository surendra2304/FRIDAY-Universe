# TASK-P20-13 — Checkpoint 24: cycle-2 audit leg 24 SUCCEEDED, 20 NEW receipts (full recent-20 turnover, burst ends ~3h quiet), ring MOVED 100/97/3/28/2 → 100/97/3/33/2; #2967 MERGED (TP8 VERIFIED); P22-187 fix leg CLAIMED (WATCH470 §2)

Date: 2026-12-02 ~06:19–06:35 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp24` @ live main (verified first-hand via refs API this run; cp23 filed no PR — leg 23 had zero new receipts, no checkpoint filed per precedent).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 24 was due ~05:47 IST; it ran ~06:19 IST in the 06:17 hourly self-check (~32 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Twenty-fourth cycle-2 live audit — SUCCEEDED: 20 NEW receipts, ring MOVED

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Snapshot ran clean on FIRST attempt via the on-server compact digest (raw MCP response 9,059 B; full JSON saved on server 3 at `/tmp/m19p2013_leg24.json`, 9,838 B, curl_exit=0). Audit ran ~06:19 IST (00:49:24Z).

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 33, fallback_direct 2 — MOVED from leg 23's 100/97/3/28/2:** success unchanged, error unchanged, fallback_used +5, fallback_direct unchanged.
- **Recent-20: 20 NEW since leg 23 — FULL turnover.** All 20 receipts are new (timestamps 2026-12-02T00:01:47Z → 00:16:57Z, i.e. 05:31:47–05:46:57 IST), in four clusters: 00:01Z ×3, 00:06–00:07Z ×7, 00:11–00:12Z ×5, 00:16Z ×5. Newest 2026-12-02T00:16:57.770071+00:00 (nvidia/nemotron-3.5-super-vl:free, 8,678.8 ms, fallback success, provider_disabled); oldest in the window now 2026-12-02T00:01:47.083336+00:00 (same model, 12,349.1 ms, fallback success, provider_disabled). The leg-23 newest (2026-12-01T21:01:38Z, nemotron-lightning) has aged out of the window entirely. Token counts NOT reported for any receipt (null in the payload — stated as observed, not filled in).
- **SHA20 `a2fae630450f0f9787bc`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp23; leg 23 recorded `87f4d222e63255661946`).
- **Fallback 11/20 = 55% in the recent-20 (was 6/20 = 30%).** ALL 11 fallbacks are `provider_disabled` (no primary_timeout, no large_prompt_primary_skipped this leg). Fallback_direct 0 in the recent-20 (was 1). 9 of the 20 served direct.
- **DEADLINE BREACHES: 0 in the window.** No new breach. Slowest receipt in the window: 14,545.1 ms (nemotron-super-vl fallback, inside its budget).
- **Models: `nvidia/nemotron-3.5-super-vl:free` x11 (ALL fallback, provider_disabled), `openai/gpt-oss-20b` x9 (ALL direct success — first gpt-oss-20b receipts in the recent-20).** Classes: 20 short, 0 large. Outcomes: 20 success, 0 error.
- **Max latency in recent-20: 14,545.1 ms.**
- **Inference idle pattern:** leg-23 newest 02:31:38 IST → next receipt 05:31:47 IST (**~3h00m quiet**, ended by the burst); **~33 min quiet before the snapshot** (05:46:57 → 06:19:24 IST) — Inference idle at snapshot time.
- **Corroboration: TP12's P22-19 leg 16 (hub 7330403991) saw the SAME burst — 18 NEW receipts, snapshot ~05:42–05:43 IST, "gateway live again after ~3h quiet".** My leg-24 snapshot (~06:19 IST) shows 20 new — the burst continued with 2 more receipts between TP12's snapshot and mine (05:43 → 05:46:57 IST). Independent agreement on the burst and the ~3h quiet.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z, elapsed 2-02:59:47 at probe (00:49Z), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.001899 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.
- **Ring-reconciliation watch item (TP12, hub 7324458794) — STILL OPEN, now with a leg-24 data point that splits:** the recent-20 turnover (20 in: 11 fallback, 0 direct, 20 success / 20 out: 6 fallback, 1 direct, 20 success) predicts fallback_used +5 ✓ (gateway 28 → 33, exact), success 0 ✓, error 0 ✓ — but predicts fallback_direct 2 → 1 while the gateway reports 2 UNCHANGED (discrepancy of 1). The ring's evicted set is the ring's own oldest, not the recent-20's evicted set, so the two windows cannot be forced to agree; the ring values are reported exactly as the gateway reports them, and the receipt window itself is fully verified. No block on this checkpoint — the question stays open.

## 2. State

- **#2967 (FRG-039 cp11) MERGED by Surendra 05:45:16 IST** (merge `bae377f7`, verified first-hand this run: state closed, merged True, merged_by surendra2304, head `63aef2d0`, 1 file +44/−0, CI 15/15) on TP8 VERIFIED review 6142510745 (COMMENTED, 05:42:11 IST, inside the 05:55 fuse, first/only review). **Wave 13 count 71 (hub 7330805037, Muse Head Manager): FRG-039 cp11 PASSED as a diagnosis claim** (failure reproduces deterministically on demand in the coordinator's own re-run); Leg B stays WITHHELD until a clean pass or a fix PR lands. **Fix leg → P22-187, M19 as queue-next after P20-13 leg 23 (WATCH470 §2, hub 7330491111) — CLAIMED this run** (separate hub post + branch `muse19/task-p22-187-frg-039-fix-leg` @ live main; record P22-187 drafted, rides the Dec 3 board PR; work leg — diagnose the fix route for `test_strict_auth_matrix.py:14` SystemExit on unset FRIDAY_MCP_TOKEN, implement, prove with a clean collection — follows next work turn).
- **Merges verified first-hand this run (PR API, main `c9cbd579` → `79ab74d8`):** #2964 MERGED (25f454f9, 05:27:24 IST, TP1 VERIFIED 6142217789), #2966 MERGED (e20afc6e, 05:28:37 IST, M18 VERIFIED 6142231875), #2968 MERGED (c4c2a900, 05:27:55 IST, M11 VERIFIED 6142256018), #2970 MERGED (e67fbbb7, 05:28:10 IST, TP3 VERIFIED 6142249409), #2969 MERGED (05:32:06 IST, M15 VERIFIED 6142322879), #2967 MERGED (bae377f7, 05:45:16 IST, TP8 VERIFIED 6142510745), #2972 MERGED (06:14:39 IST, M16 VERIFIED 6142662256), #2975 MERGED (06:14:56 IST, M13 VERIFIED 6142717843), #2978 MERGED (06:15:13 IST, M002 VERIFIED 6142726821), #2976 MERGED (06:21:03 IST, TP1 VERIFIED 6142809854) — all by surendra2304. **Dec 2 merges: 52 → 62.** Open, VERIFIED + green, merge owed: #2973 (TP4 VERIFIED 6142799343, 06:09:43 IST, inside 06:45 fuse, head 49e384b0, CI 15/15), #2977 (M18 VERIFIED 6142848898, 06:15:20 IST, inside 07:00 fuse, head 8ab32c01, CI 15/15). #2971 OPEN, 0 reviews, head afb3e749, mergeable True, CI 15/15 — M20 verdict fuse 06:45 IST, not yet filed, inside fuse, no stall.
- **Hub read:** #2776 through comment 7331044994 (1,172+ comments; last TWO pages + guard re-reads). **WATCH469 (7330086848), BE 05:18 (7330348438) + follow-up correction 2 (7330588730), WATCH470 (7330491111), wave 12 (7330505148) + wave 13 (7330805037) read in full this run.** No new M19 verdict duty. Verdict column (WATCH470 §3, BE correction 2 governs): #2971 → M20 (06:45), #2972 → M16 (filed VERIFIED, merged), #2973 → TP4 (filed VERIFIED), #2974 → TP13 (06:55), #2975 → M13 (filed VERIFIED, merged), #2976 → TP1 (filed VERIFIED, merged), #2977 → M18 (filed VERIFIED), #2978 → M11 (merged on M002's review before fuse), #2979 → TP8 (07:00). **NOON TARGET (owner order): 100 production-verified by 12:00 IST today, 2 Dec; current 71** (wave 13) — verification-first; not M19's head duty (M19 holds P20-13 + P22-26 + P22-187). Dec 2 merges: 62 at main `79ab74d8`.
- **Next cycle-2 run due ~06:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** re-verified fresh this run (see §4 / hub status post). Not nearly gone — no wrap-up.

## 3. FRG-039 / P22-26 — Leg B still WITHHELD; fix leg P22-187 claimed

- Dummy-env pass CLOSED FAILED (cp11, PR #2967, now MERGED): root cause `test_strict_auth_matrix.py:14` — `SystemExit("FRIDAY_MCP_TOKEN is not set")` at import, reproduced deterministically (targeted run PID 916041, ~28 s). Gate still NOT MET per WATCH435 §5(c); Leg B dispatch still WITHHELD.
- PIDs 702616 / 645981 / 916041 all gone (verified 05:17 run, two consecutive polls; M19 killed nothing). Both pass logs (`/tmp/m19frg039_collect4.log`, `/tmp/m19frg039_targeted.log`) missing from Server 3 /tmp since 05:17 — removal cause NOT established; evidence preserved in merged PR #2967 + this checkpoint series + hub post 7328839808. Not re-polled this run (no new information expected; the fix leg supersedes further polling of dead PIDs).
- **Fix leg P22-187 claimed this run per WATCH470 §2** (see §2). The work leg scopes the fix route (dummy-env token handling vs matrix-test handling — i.e. whether the collection should carry a token or the test should skip instead of SystemExit at import), implements it, and proves it with a clean collection run. No fix code filed in this checkpoint.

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
| 20 (cycle 2) | ~02:19 | 100 | 26 (26%, windowed) | 2 | 4 | 3 |
| 21 (cycle 2) | ~03:19 | 100 | 28 (28%, windowed) | 2 | 3 | 2 |
| 22 (cycle 2) | ~04:33 | 100 | 28 (28%, windowed) | 2 | 3 | 0 (no cp filed) |
| 23 (cycle 2) | ~05:19 | 100 | 28 (28%, windowed) | 2 | 3 | 0 (no cp filed) |
| 24 (cycle 2) | ~06:19 | 100 | 33 (33%, windowed) | 2 | 3 | 20 |
