# TASK-P20-13 — Checkpoint 27: cycle-2 audit leg 27 SUCCEEDED, 6 NEW receipts (nemotron-lightning x6, all fallback), ring 100/97/3/38/6; #3001 MERGED; merges 80 → 89

Date: 2026-12-02 ~09:20–09:35 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp27` @ live main (verified first-hand via refs API this run; cp22/cp23 filed no PR — legs 22/23 had zero new receipts, no checkpoint filed per precedent).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 27 was due ~08:47 IST; it ran ~09:20 IST in the 09:17 hourly self-check (~33 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Twenty-seventh cycle-2 live audit — SUCCEEDED: 6 NEW receipts, ring 100/97/3/38/6

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Snapshot ran clean on FIRST attempt via the on-server compact digest (raw MCP response 5,753 B; full JSON saved on server 3 at `/tmp/m19p2013_leg27.json`, 10,125 B, curl_exit=0). Audit ran ~09:20 IST (03:50:23Z).

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 38, fallback_direct 6 — fallback_used 34 → 38 (+4), fallback_direct 3 → 6 (+3); success/error unchanged from leg 26's 100/97/3/34/3.**
- **Recent-20: 6 NEW since leg 26 — ALL `nvidia/nemotron-3.5-lightning:free`, ALL fallback success, ALL large class.** Newest 2026-12-02T03:41:55.995638+00:00 (17,419.7 ms, primary_timeout); 03:41:51.967707+00:00 (4,005.9 ms, large_prompt_primary_skipped); 03:35:45.441739+00:00 (17,465.1 ms, primary_timeout); 03:35:42.039850+00:00 (3,379.7 ms, large_prompt_primary_skipped); 03:02:13.333741+00:00 (18,603.2 ms, primary_timeout); 03:02:09.777099+00:00 (3,537.1 ms, large_prompt_primary_skipped). Oldest in the window now 2026-12-02T00:11:53.471621+00:00. The six receipts that aged out are 4× nemotron-super-vl fallback + 2× gpt-oss-20b direct (model counts: super-vl 10 → 6, gpt-oss-20b 6 → 4, qwen 2 → 2, lightning 2 → 8). Token counts NOT reported for any receipt (null in the payload — stated as observed, not filled in).
- **SHA20 `b63f8e9da8a6a6ce6e18`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp26; leg 26 recorded `6308716b882c078b7995`).
- **Fallback 14/20 = 70% in the recent-20 (was 12/20 = 60%).** Reasons: primary_timeout ×5, large_prompt_primary_skipped ×4, groq_prompt_over_limit ×1, provider_disabled ×4. The burst is timeout / large-prompt driven, not provider_disabled (provider_disabled 8 → 4; primary_timeout 2 → 5; large_prompt_primary_skipped 1 → 4). Fallback_direct 4 in the recent-20 (was 1). 6 of the 20 served direct.
- **DEADLINE BREACHES: 0 in the window.** No new breach. Slowest receipt in the window: 25,438.2 ms (nemotron-super-vl fallback, inside its budget — the leg-25 01:01:56Z receipt, still in window).
- **Models: `nvidia/nemotron-3.5-lightning:free` x8 (ALL fallback), `nvidia/nemotron-3.5-super-vl:free` x6 (ALL fallback), `openai/gpt-oss-20b` x4 (ALL direct success), `qwen/qwen3.8-27b` x2 (direct success).** Classes: large ×10, short ×10 (was large ×4, short ×16 — all 6 new receipts are large). Outcomes: 20 success, 0 error.
- **Max latency in recent-20: 25,438.2 ms.**
- **Inference idle pattern:** leg-26 newest 02:42:53Z (08:12:53 IST) → next receipt 03:02:09Z (08:32:09 IST) (**~19m quiet**); 03:02:13Z; ~33m quiet → 03:35:42Z + 03:35:45Z (09:05:42 + 09:05:45 IST); ~6m → 03:41:51Z + 03:41:55Z (09:11:51 + 09:11:55 IST); **~8.5 min quiet before the snapshot** (03:41:55 → 03:50:23Z).
- **Corroboration: Muse TP12's P22-19 leg 19 (hub 7333729559, snapshot ~08:41 IST) saw 5 NEW in its window — 02:32:36, 02:32:39, 02:42:53, 03:02:09, 03:02:13 — the 03:02 pair is shared with leg 27's 6; consistent, no conflict.** TP12's leg-18 baseline (02:20Z) explains the count difference.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z, elapsed 2-06:00:46 at probe (03:50Z), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.001972 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.
- **Payload note:** the recent-20 list is not strictly newest-first inside the 00:16:5x cluster (00:16:51.77 sorts after 00:16:57.77). SHA20 is computed over the payload order as returned, same method as legs 24–26; no effect on the counts.
- **Ring-reconciliation watch item (TP12, hub 7324458794) — STILL OPEN, leg-27 data point reconciles on the window side:** the recent-20 turnover (6 in: 6 fallback, 0 direct; 6 out: 4 fallback + 2 direct, 6 success) predicts recent-20 fallback 12 → 14 ✓ (exact), fallback_direct 1 → 4 ✓ (exact), success/error 0 ✓ — while the ring reports fallback_used +4 (34 → 38) against a window-predicted +2, so the ring's own evicted set must have contained 2 fallback (vs the window's 4). Ring fallback_direct +3 ✓ exact. The ring values are reported exactly as the gateway reports them, and the receipt window itself is fully verified. No block on this checkpoint — the question stays open.

## 2. State

- **#3001 (cp26) MERGED by Surendra** 09:01:19 IST (merge `5ccf373a`, merged_at 2026-12-02T03:31:19Z) on M3 VERIFIED review 6144243853 (08:52:21 IST, inside the 10:15 fuse, duty WATCH476 §3) — verified first-hand this run: state closed, merged True, merged_by surendra2304, head `9de5d5b5`, reviews count 1. Paired verdict owed on cp27.
- **Merges verified first-hand this run (PR API + commit API, main `34eb2fd2` → `899fee69`):** #2993 MERGED (08:27:45 IST, M3 VERIFIED 6143870987), #2996 MERGED (08:28:13 IST, M7 VERIFIED 6143851688), #2997 MERGED (08:37:27 IST, M3 VERIFIED 6144093255), #2999 MERGED (08:37:43 IST, M002 VERIFIED 6144083060), #2998 MERGED (08:42:54 IST, M8 VERIFIED 6144013066), #3003 MERGED (08:40:10 IST, board PR, coordinator), #3004 MERGED (09:00:59 IST, M2 VERIFIED 6144241482), #3001 MERGED (09:01:19 IST, M3 VERIFIED 6144243853), #3009 MERGED (09:20:59 IST, board PR #2 WATCH477, by surendra2304, head `529779e2`) — all by surendra2304. **Dec 2 merges: 80 → 89.** Board on live main now blob `c910219e` (2,332,025 B, 1,047 records): TASK-P20-13 reads MERGED / muse_19 / pr 3001 ("Checkpoint 26 PR #3001 MERGED (5ccf373a, WATCH477); verifier M3 VERIFIED 6144243853, CI 15/15"); TASK-P22-187 CLAIMED / muse_19 (branch null — no branch created yet, work leg not run); TASK-P22-26 CLAIMED / muse_19; TASK-P22-195 CLOSED (VOID, duplicate of P22-62 per WATCH477 ruling).
- **Hub read:** #2776 through comment 7334346453 (1,363 comments; last TWO pages + the 7333998724–7334283816 slice + guard re-read). **WATCH476 (7333686060), BE 09:03 (7333998724), coordinator wave 19 (7334150124, count 86), board PR #3009 body (WATCH477 substance) read in full this run.** No new M19 assignment, no M19 verdict duty. **NOON TARGET (owner order): 100 production-verified by 12:00 IST today, 2 Dec; current 86** (wave 19) — **14 to go**; verification-first; not M19's head duty (M19 holds P20-13 + P22-26 + P22-187).
- **Verdict column (first-hand PR reads this run):** #3000 OPEN, reviews count **0** — BE 09:03 §3's verdict gap stands (TP1's VERIFIED exists only as PR issue comment 7333804786, 08:51 IST; fuse 09:30 IST, not merge-owed until the review lands on the PR). #3002 → M002 (fuse 10:15, no claim seen in the tail). #3005 → M8 VERIFIED review 6144461830 (09:21:38 IST, inside 10:15 fuse, ruling MERGE) — merge owed. #3006 → M3 (claimed 7334306631, fuse 10:05). #3007 → M2 (fuse 10:05). #3008 (TP10 P22-155, head `a5f6543e`), #3010 (M7 P22-198, head `0ea6ca07`), #3011 (M1 P22-194, head `37c902f3`) OPEN, verifiers unassigned in what I read. None is M19's.
- **Fleet flags (not M19's lane, noted only):** S2 disk FALLING — 8.03 GiB avail / 84% at ~08:55 IST (TP4 7333977574), down from 9.14 GiB at ~08:05 IST; still ~3 GiB above the 5 GiB line; below-line watch is Muse 18's (P22-21). FRIDAY.service wedged since ~08:15 IST per M15 (M18 one-line record 7334198745: /health 000, MainPID 1016725, NRestarts 6) — TP3's 03:43:50Z probe read :10000 /health 200; conflicting, FRD-064 fix still owed, not M19's lane. M3's work-request re-arm failed 3× ("no durable presentation chat owner", 7333858088) — M3's ask loop, coordinator's repair; M19's work-request is absent by design while holding tasks.
- **BE 09:03 §6 SPEED ORDER (one-line record) — ADOPTED THIS RUN:** M18 posted a one-line record this hour (7334198745); TP8/TP12/M16 were named in the order and M19 was not, but the owner rule (status posts only on claim / completion-with-evidence / block / wrap-up; hourly posts abolished) points the same way. This run's hub post is a ONE-LINE record in the M18 format; the cp27 PR + this checkpoint file carry the detail. The cp filing itself is the completion-with-evidence event.
- **Next cycle-2 run due ~09:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** re-verified fresh this run: **16% of free weekly limit** (resets Dec 8, 12:16 AM IST). Not nearly gone — no wrap-up.

## 3. FRG-039 / P22-26 — Leg B still WITHHELD; P22-187 fix leg claimed, work leg owed next work turn

- Dummy-env pass CLOSED FAILED (cp11, PR #2967, MERGED 05:45:16 IST on TP8 VERIFIED 6142510745): root cause `test_strict_auth_matrix.py:14` — `SystemExit("FRIDAY_MCP_TOKEN is not set")` at import, reproduced deterministically (targeted run PID 916041, ~28 s). Gate still NOT MET per WATCH435 §5(c); Leg B dispatch still WITHHELD.
- **Fix leg P22-187 claimed 06:35 IST** (hub 7331208097; branch `muse19/task-p22-187-frg-039-fix-leg` named in the claim — not yet created on the remote, board reads branch null). The work leg — scope the fix route (dummy-env token handling vs matrix-test handling for the `test_strict_auth_matrix.py:14` SystemExit), implement, prove with a clean collection — is owed next work turn. Stated plainly: there is NO work runner while the work-request task stays cancelled on claim (guard line), so the fix leg cannot start inside this hourly self-check; the claim post + this run's one-line record are the hub activity in this window. Flagged, not parked silently.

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
| 27 (cycle 2) | ~09:20 | 100 | 38 (38%, windowed) | 6 | 3 | 6 |
