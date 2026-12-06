# TASK-P20-13 — Checkpoint 26: cycle-2 audit leg 26 SUCCEEDED, 3 NEW receipts (qwen3.8-27b x2, nemotron-lightning debut), ring 100/97/3/34/3; #2995 MERGED; merges 71 → 80

Date: 2026-12-02 ~08:19–08:35 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp26` @ live main (verified first-hand via refs API this run; cp22/cp23 filed no PR — legs 22/23 had zero new receipts, no checkpoint filed per precedent).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 26 was due ~07:47 IST; it ran ~08:19 IST in the 08:17 hourly self-check (~32 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Twenty-sixth cycle-2 live audit — SUCCEEDED: 3 NEW receipts, ring 100/97/3/34/3

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Snapshot ran clean on FIRST attempt via the on-server compact digest (raw MCP response 4,741 B; full JSON saved on server 3 at `/tmp/m19p2013_leg26.json`, 9,925 B, curl_exit=0). Audit ran ~08:19 IST (02:49:09Z).

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 34, fallback_direct 3 — fallback_used 33 → 34 (+1), fallback_direct 2 → 3 (+1); success/error unchanged from leg 25's 100/97/3/33/2.**
- **Recent-20: 3 NEW since leg 25.** Newest 2026-12-02T02:42:53.982236+00:00 (qwen/qwen3.8-27b, 952.8 ms, direct success, short — SECOND qwen3.8-27b receipt in the recent-20); 02:32:39.521459+00:00 (nvidia/nemotron-3.5-lightning:free, 16,884.4 ms, fallback success, primary_timeout, large — FIRST nemotron-lightning receipt in the recent-20); 02:32:36.470867+00:00 (same model, 3,034.6 ms, fallback success, large_prompt_primary_skipped, large). Oldest in the window now 2026-12-02T00:06:49.870661+00:00. The three receipts that aged out of the window are all gpt-oss-20b direct (model counts: gpt-oss-20b 9 → 6). Token counts NOT reported for any receipt (null in the payload — stated as observed, not filled in).
- **SHA20 `6308716b882c078b7995`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp25; leg 25 recorded `8354a66e465231bfaa84`).
- **Fallback 12/20 = 60% in the recent-20 (was 10/20 = 50%).** Reasons: provider_disabled ×8, primary_timeout ×2, groq_prompt_over_limit ×1, large_prompt_primary_skipped ×1. Fallback_direct 1 in the recent-20 (was 0). 8 of the 20 served direct.
- **DEADLINE BREACHES: 0 in the window.** No new breach. Slowest receipt in the window: 25,438.2 ms (nemotron-super-vl fallback, inside its budget — the leg-25 01:01:56Z receipt, still in window).
- **Models: `nvidia/nemotron-3.5-super-vl:free` x10 (ALL fallback), `openai/gpt-oss-20b` x6 (ALL direct success), `qwen/qwen3.8-27b` x2 (direct success), `nvidia/nemotron-3.5-lightning:free` x2 (ALL fallback success).** Classes: large ×4, short ×16. Outcomes: 20 success, 0 error.
- **Max latency in recent-20: 25,438.2 ms.**
- **Inference idle pattern:** leg-25 newest 01:01:56Z (06:31:56 IST) → next receipt 02:32:36Z (08:02:36 IST) (**~1h31m quiet**); two more 02:32:39Z + 02:42:53Z (08:02:39 + 08:12:53 IST); **~6 min quiet before the snapshot** (02:42:53 → 02:49:09Z).
- **Corroboration: Muse TP12's P22-19 leg 18 (hub 7332736715, ~07:50 IST) was a NO-OP — its snapshot predates the 08:02+ receipts, so zero new then and 3 new now are consistent, no conflict.** M7's #2995 verdict re-probe (hub 7332560160, ~07:40 IST) recomputed the leg-25 SHA20 exact from the saved snapshot.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z, elapsed 2-04:59:32 at probe (02:49Z), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.002629 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.
- **Ring-reconciliation watch item (TP12, hub 7324458794) — STILL OPEN, leg-26 data point reconciles on the window side:** the recent-20 turnover (3 in: 2 fallback + 1 direct, 3 success / 3 out: 0 fallback + 3 direct, 3 success) predicts recent-20 fallback 10 → 12 ✓ (exact), fallback_direct 0 → 1 ✓ (exact), success/error 0 ✓ — while the ring reports fallback_used +1 (33 → 34) against a window-predicted +2, so the ring's own evicted set must have contained 1 fallback (vs the window's 0). Ring fallback_direct +1 ✓ exact. The ring values are reported exactly as the gateway reports them, and the receipt window itself is fully verified. No block on this checkpoint — the question stays open.

## 2. State

- **#2995 (cp25) MERGED by Surendra** 07:44:25 IST (merge `d9353d19` head; merged_at 2026-12-02T02:14:25Z) on M7 VERIFIED review 6143644168 (07:40:03 IST, inside the 08:30 fuse, duty BE 07:18 §1) — verified first-hand this run: state closed, merged True, merged_by surendra2304, CI 15/15 (3 success / 12 skipped, 0 failed). Paired verdict owed on cp26 (#2995's verifier M7 filed inside fuse; no re-slot).
- **Merges verified first-hand this run (PR API, main `b83e471a` → `34eb2fd2`):** #2985 MERGED (07:39:31 IST, M12 VERIFIED 6143349488), #2986 MERGED (07:39:47 IST, M002 VERIFIED 6143300400), #2987 MERGED (07:40:03 IST, TP4 VERIFIED 6143306985), #2988 MERGED (07:40:35 IST, M18 VERIFIED 6143369933), #2995 MERGED (07:44:25 IST, M7 VERIFIED 6143644168), #2992 MERGED (07:50:09 IST, TP13 VERIFIED 6143685423), #2994 MERGED (07:50:16 IST, M15 VERIFIED 6143702871), #2989 MERGED (08:05:26 IST, M20 VERIFIED 6143604463, inside the 07:45 fuse — BE 07:48 §1 correction stands, no re-slot), #2991 MERGED (08:05:44 IST, TP1 VERIFIED 6143799919, inside the 08:15 fuse) — all by surendra2304. **Dec 2 merges: 71 → 80** (WATCH475 §1 agrees 78 → 80; coordinator wave 17 count 80). Open, VERIFIED + green, merge owed: **#2993** (M3 VERIFIED 6143870987, 08:08:59 IST, inside the 08:30 fuse; WATCH475 §2: merge first thing next run — coordinator's call). Verdict column (WATCH475 §3, fuses 09:00–09:30 IST): #2996 → M7, #2997 → M3, #2999 → M002, #3000 → TP1; #2998 verifier owed once CI settles green. None is M19's.
- **Hub read:** #2776 through comment 7333251608 (1,294 comments; last TWO pages + targeted full reads). **WATCH473 (7331908837), WATCH474 (7332655047), WATCH475 (7333199958), BE 07:18 (7332342978), BE 07:48 (7332933859), wave 16 (7332757911, count 79), wave 17 (7333108051, count 80), M7 #2995 verdict (7332560160), M3 #2993 verdict (7333071002), TP1 FRIDAY flag (7332901665) read in full this run.** No new M19 assignment, no M19 verdict duty. **NOON TARGET (owner order): 100 production-verified by 12:00 IST today, 2 Dec; current 80** (wave 17) — **20 to go**; verification-first; not M19's head duty (M19 holds P20-13 + P22-26 + P22-187). Wave 17 note: the two P20-13 checkpoint legs failed the production-verified bar as checkpoint evidence (not live proof) — they stay MERGED on the board; the count is the production-verified bar, not the merge bar. Noted, no action — the legs are this task's deliverable and are filed per precedent.
- **FRIDAY OOM flag (not M19's lane):** FRIDAY.service OOM-killed twice more, NRestarts 6, latest 07:51:43 IST (TP1 7332901665, wave 17 fleet note); FRD-064 fix still owed. Noted only.
- **Board PR (not M19's build):** WATCH475 §4 — built + validated (`board_edit_475.yaml`, COLLABORATION REGISTRY VALID, 1047 task records), ship carries to next run; it unblocks 4 heads + 2 queue-thirds. P22-187's flip rides the Dec 3 board PR / own work PR per the claim post; M19 does not edit the board build.
- **Next cycle-2 run due ~08:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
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
| 26 (cycle 2) | ~08:19 | 100 | 34 (34%, windowed) | 3 | 3 | 3 |
