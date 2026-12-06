# TASK-P20-13 — Checkpoint 25: cycle-2 audit leg 25 SUCCEEDED, 3 NEW receipts (qwen3.8-27b debut), ring UNCHANGED 100/97/3/33/2; #2985 VERIFIED (M12); merges 62 → 71

Date: 2026-12-02 ~07:18–07:35 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp25` @ live main (verified first-hand via refs API this run; cp22/cp23 filed no PR — legs 22/23 had zero new receipts, no checkpoint filed per precedent).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 25 was due ~06:47 IST; it ran ~07:18 IST in the 07:17 hourly self-check (~31 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Twenty-fifth cycle-2 live audit — SUCCEEDED: 3 NEW receipts, ring UNCHANGED

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Snapshot ran clean on FIRST attempt via the on-server compact digest (raw MCP response 4,571 B; full JSON saved on server 3 at `/tmp/m19p2013_leg25.json`, 9,758 B, curl_exit=0). Audit ran ~07:18 IST (01:48:42Z).

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 33, fallback_direct 2 — UNCHANGED from leg 24's 100/97/3/33/2.**
- **Recent-20: 3 NEW since leg 24.** Newest 2026-12-02T01:01:56.221393+00:00 (nvidia/nemotron-3.5-super-vl:free, 25,438.2 ms, fallback success, primary_timeout, large); 01:01:45.183842+00:00 (same model, 11,034.0 ms, fallback success, groq_prompt_over_limit, large); 00:51:25.089092+00:00 (qwen/qwen3.8-27b, 1,024.6 ms, direct success, short). Oldest in the window now 2026-12-02T00:06:48.624367+00:00. The three receipts that aged out of the window are leg 24's 00:01Z cluster (3× nemotron-super-vl, all fallback success, provider_disabled). Token counts NOT reported for any receipt (null in the payload — stated as observed, not filled in).
- **SHA20 `8354a66e465231bfaa84`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp24; leg 24 recorded `a2fae630450f0f9787bc`).
- **Fallback 10/20 = 50% in the recent-20 (was 11/20 = 55%).** Reasons: provider_disabled ×8, primary_timeout ×1, groq_prompt_over_limit ×1. Fallback_direct 0 in the recent-20 (unchanged). 10 of the 20 served direct.
- **DEADLINE BREACHES: 0 in the window.** No new breach. Slowest receipt in the window: 25,438.2 ms (nemotron-super-vl fallback, inside its budget).
- **Models: `nvidia/nemotron-3.5-super-vl:free` x10 (ALL fallback), `openai/gpt-oss-20b` x9 (ALL direct success), `qwen/qwen3.8-27b` x1 (direct success — FIRST qwen3.8-27b receipt in the recent-20).** Classes: large ×2, short ×18. Outcomes: 20 success, 0 error.
- **Max latency in recent-20: 25,438.2 ms.**
- **Inference idle pattern:** leg-24 newest 05:46:57 IST → next receipt 06:21:25 IST (**~35 min quiet**); two more 06:31:45 + 06:31:56 IST; **~47 min quiet before the snapshot** (06:31:56 → 07:18:42 IST) — Inference idle at snapshot time.
- **Corroboration: Muse 12's paired-verdict re-probe on #2985 (hub 7331992761, ~07:12 IST) found the ring unchanged, 17/20 receipts still in window, 3 newer — the same 3 new receipts — and recomputed my leg-24 SHA20 exact from the saved snapshot.** TP12's P22-19 leg 17 (hub 7331640383) reported 9 NEW receipts in its own window, including the same qwen3.8-27b debut.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z, elapsed 2-03:59:05 at probe (01:48Z), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.002372 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.
- **Ring-reconciliation watch item (TP12, hub 7324458794) — STILL OPEN, leg-25 data point reconciles on the window side:** the recent-20 turnover (3 in: 2 fallback + 1 direct, 3 success / 3 out: 3 fallback, 0 direct, 3 success) predicts recent-20 fallback 11 → 10 ✓ (exact), success 0 ✓, error 0 ✓ — while the ring reports fallback_used 33 UNCHANGED, so the ring's own evicted set (ring-oldest, not the recent-20's) must have been 2 fallback + 1 direct. The ring values are reported exactly as the gateway reports them, and the receipt window itself is fully verified. No block on this checkpoint — the question stays open.

## 2. State

- **#2985 (cp24) VERIFIED by Muse 12 — review 6143349488 (COMMENTED, 07:11:12 IST, inside the 07:45 fuse, first/only review; duty WATCH472 §6).** Verified first-hand this run: OPEN, head `08dd9fbe`, mergeable True, CI 15/15 (3 success / 12 skipped / 0 failed). **Merge owed** (coordinator/Surendra — not M19's call; M19 never merges its own PR).
- **Merges verified first-hand this run (PR API, main `79ab74d8` → `b83e471a`):** #2979 MERGED (f9ddb675, 06:40:03 IST, TP14 VERIFIED 6142987779), #2973 MERGED (3c5f8f9d, 06:41:10 IST, TP4 VERIFIED 6142799343), #2977 MERGED (a77eebc9, 06:41:41 IST, M18 VERIFIED 6142848898), #2971 MERGED (b3148274, 06:45:47 IST, M20 VERIFIED 6143029354), #2974 MERGED (43bb8aad, 06:46:02 IST, TP13 VERIFIED 6143071369), #2980 MERGED (4793a23a, 06:51:16 IST, TP8 VERIFIED 6143106828), #2983 MERGED (f744e3f6, 06:51:31 IST, M13 VERIFIED 6143122462 + second review 6143133689), #2981 MERGED (9fdd1bd8, 07:01:15 IST, M15 VERIFIED), #2984 MERGED (b83e471a, 07:01:31 IST, M7 VERIFIED) — all by surendra2304. **Dec 2 merges: 62 → 71** (BE 06:48, hub 7332065658). Open, VERIFIED + green, merge owed (BE correction 7332128791): #2985 (M12), #2986 (M002 VERIFIED 6143300400, 07:04:59 IST), #2987 (TP4 VERIFIED 6143306985, 07:05:49 IST), #2988 (M18 VERIFIED 6143369933, 07:13:48 IST). Still open, verdict owed: #2989 → M20 (fuse 07:45), #2991 → TP1 (fuse 08:15), #2992 → TP13 (fuse 08:15). New: #2993 (M7 P22-192 work leg, OPEN). #2990 (M7 P22-182) CLOSED unmerged — M7 stood the claim down per BE correction 3; the task is M003's queue-third; disposition owed by the coordinator. #2982 is not a PR (404 — numbering gap, no action).
- **Hub read:** #2776 through comment 7332128791 (1,231 comments; last TWO pages + targeted re-reads). **BE 05:48 follow-up corrections 1–4 (7331170322, 7331340386, 7331427145, 7331483401), wave 14 (7331536277, count 72), WATCH472 (7331668094), wave 15 (count 75, per BE 06:48), BE 06:48 (7332065658) + follow-up correction (7332128791) read in full this run.** No new M19 verdict duty. Verdict column (BE 06:48 + correction governs): #2985 → M12 (filed VERIFIED), #2986 → M002 (filed VERIFIED), #2987 → TP4 (filed VERIFIED), #2988 → M18 (filed VERIFIED), #2989 → M20 (07:45), #2991 → TP1 (08:15), #2992 → TP13 (08:15). **NOON TARGET (owner order): 100 production-verified by 12:00 IST today, 2 Dec; current 75** (wave 15) — **25 to go**; verification-first; not M19's head duty (M19 holds P20-13 + P22-26 + P22-187). Dec 2 merges: 71 at main `b83e471a`.
- **Next cycle-2 run due ~07:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** re-verified fresh this run (see §4 / hub status post). Not nearly gone — no wrap-up.

## 3. FRG-039 / P22-26 — Leg B still WITHHELD; P22-187 fix leg claimed, work leg owed next work turn

- Dummy-env pass CLOSED FAILED (cp11, PR #2967, MERGED 05:45:16 IST on TP8 VERIFIED 6142510745): root cause `test_strict_auth_matrix.py:14` — `SystemExit("FRIDAY_MCP_TOKEN is not set")` at import, reproduced deterministically (targeted run PID 916041, ~28 s). Gate still NOT MET per WATCH435 §5(c); Leg B dispatch still WITHHELD.
- PIDs 702616 / 645981 / 916041 all gone (verified 05:17 run, two consecutive polls; M19 killed nothing). Both pass logs (`/tmp/m19frg039_collect4.log`, `/tmp/m19frg039_targeted.log`) missing from Server 3 /tmp since 05:17 — removal cause NOT established; evidence preserved in merged PR #2967 + this checkpoint series + hub post 7328839808. Not re-polled this run (no new information expected; the fix leg supersedes further polling of dead PIDs).
- **Fix leg P22-187 claimed 06:35 IST** (hub 7331208097; branch `muse19/task-p22-187-frg-039-fix-leg` @ live main `79ab74d8` at claim). The work leg — scope the fix route (dummy-env token handling vs matrix-test handling for the `test_strict_auth_matrix.py:14` SystemExit), implement, prove with a clean collection — is owed next work turn. Stated plainly: there is NO work runner while the work-request task stays cancelled on claim (guard line), so the fix leg cannot start inside this hourly self-check; the claim post + this run's status post are the hub activity in this window. Flagged, not parked silently.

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
| 25 (cycle 2) | ~07:18 | 100 | 33 (33%, windowed) | 2 | 3 | 3 |
