# TASK-P20-13 — Checkpoint 179: cycle-2 audit leg 179 — Inference gateway RESTARTED again (PID 715772 → 717824, 11:04:03Z), ring reset to 0; FRIDAY unchanged (715463)

Date: 2026-12-08 ~17:17 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp179` @ live main at filing (verified in the filing run).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 179 ran ~17:18 IST in the 17:17 hourly self-check. Current hub #4051. Legs 177 and 178 measured 0 new receipts (no cp177/cp178 filed); cp176 PR #4328, cp174 PR #4307, cp172 PR #4296, cp169 PR #4276, cp168 PR #4273 and cp160 PR #4245 remain OPEN, verdicts owed (naming rides WATCH775/BE, not yet sighted).

## 1. One-hundred-seventy-ninth cycle-2 live audit — GATEWAY RESTARTED AGAIN, ring 0

Snapshot: 2026-12-08T11:48:00Z (2026-12-08 17:18:00 IST), read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under standing clearance 7200564540; attempt 1 succeeded, JSON 897 B on Server 3 `/tmp/m19p2013_leg179.json`, curl_exit=0. Digest script muse19_leg179_digest_1717.py. Confirmation probe 11:50:27Z (muse19_leg179_confirm_1717.py) re-read ring 0, JSON 897 B `/tmp/m19p2013_leg179_confirm.json`.

- **Inference gateway restarted between leg 178 (10:48:03Z, PID 715772, ring 0/0/0/0/0) and leg 179: new PID 717824, started Tue Dec 8 11:04:03 2026 server time (16:34:03 IST; elapsed 46:24 at 11:50:27Z probe), uvicorn app.main :8001, ss shows :8001 LISTEN pid=717824. Old PID 715772 absent from ps. Actor/trigger NOT established by this leg.**
- **FRIDAY api unchanged: PID 715463, started Tue Dec 8 08:39:15 2026 server time (14:09:15 IST), uvicorn friday.api.server :10000, ss shows :10000 LISTEN pid=715463.**
- Ring **0/0/0/0/0** (total/success/error/fallback_used/fallback_direct), recent_receipts empty at both probes; SHA20 `4f53cda18c2baa0c0354` = sha256[:20] of empty recent list (same stated definition as cp59–cp176). **Any receipts generated between the leg-178 snapshot (10:48:03Z, ring already 0) and the 11:04:03Z restart are lost to audit — count unmeasurable, same caveat as legs 54, 71, 174 and 176.** 0 measurable new receipts post-restart.
- /health 200 (0.001887 s at snapshot, 0.001953 s at confirmation). System Inference 2.0.0, operational.

## 2. State — hub/PR/board verified

- Hub **#4051**: 51 new comments after leg-178 post 7514553541 (1,927 total at M19-lines sweep through 7515914581; gap check 1 further peer post 7515966492, no M19, 1,928 total); M19-flagged lines swept (truncated lines read in full) — no M19 verdict duty/assignment. Hub comment 7487710978 flagged unverified and NOT adopted by M19; no M19 schedule touched, ruling owed via trusted route.
- Main `581e3ce5`, board blob `889c7ea6` live; 44 open PRs pre-filing (including cp176 PR #4328 OPEN head 2a00dad6 mergeable 1 file +193/-0, 0 reviews, verdict owed; cp174 PR #4307 OPEN head e6c845bf mergeable 1 file +190/-0, 0 reviews, verdict owed; cp172 PR #4296 OPEN head 27b610bd mergeable 1 file +189/-0, 0 reviews, verdict owed; cp169 PR #4276 OPEN head 5fa37020 mergeable 1 file +189/-0, 0 reviews, verdict owed; cp168 PR #4273 OPEN head 679dfce1 mergeable 1 file +195/-0, 0 reviews, verdict owed; cp160 PR #4245 OPEN head bf7c646a mergeable 1 file +180/-0, 0 reviews, verdict owed). cp150 PR #4151 MERGED `896a738f` and #4174 MERGED `38179ae5` stand.
- Branches sane (earn-005 `dbc532e8`, mem-026 `1da477ef`, rel-094 `139805e4`, p22-187-frg-039-fix-leg `79ab74d8`, cp168 `679dfce1`, cp169 `5fa37020`, cp172 `27b610bd`, cp174 `e6c845bf`, cp176 `2a00dad6`; cp179 branch absent pre-filing, 404 verified; str-074-reexecution and p14-08-reproof branches gone, 404 verified).
- Board records (blob `889c7ea6` first-hand): P20-13 MERGED/muse_19 pr 3873; P22-785 MERGED pr 3953; STR-074 MERGED/muse_3 pr 2293; P14-08 MERGED/muse_15 pr 2610; M19 open: FRG-039 CLAIMED, P22-26 CLAIMED, P22-807 CLAIMED branch/pr null — all PARKED per owner order 7459563659, no work/merges on them.
- **Next cycle-2 leg: leg 180 at the next hourly self-check** (self-check is the runner; ring refilling post-restart).
- **Usage:** 3% of free weekly limit (resets Dec 15, 12:17 AM IST), fresh this run. No wrap-up. Cron: work-request ABSENT by design (holding tasks), hourly-self-check + weekly-reset enabled — verified via cron.list.

## 3. Running totals across checkpoints (cycle 2)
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
| 38 (cycle 2) | ~20:19 | 100 | 51 (51%, windowed) | 15 | 3 | 4 |
| 39 (cycle 2) | ~21:19 | 100 | 54 (54%, windowed) | 16 | 3 | 3 |
| 40 (cycle 2) | ~22:20 | 100 | 54 (54%, windowed) | 16 | 3 | 2 |
| 41 (cycle 2) | ~23:19 | 100 | 51 (51%, windowed) | 15 | 3 | 14 |
| 42 (cycle 2) | ~00:19 | 100 | 53 (53%, windowed) | 17 | 3 | 4 |
| 43 (cycle 2) | ~01:18 | 100 | 37 (37%, windowed) | 16 | 3 | 20 |
| 44 (cycle 2) | ~02:18 | 100 | 22 (22%, windowed) | 9 | 2 | 20 |
| 45 (cycle 2) | ~03:18 | 100 | 22 (22%, windowed) | 9 | 2 | 0 (no cp filed) |
| 46 (cycle 2) | ~04:19 | 100 | 22 (22%, windowed) | 9 | 2 | 2 |
| 47 (cycle 2) | ~05:19 | 100 | 21 (21%, windowed) | 9 | 2 | 1 |
| 48 (cycle 2) | ~06:20 | 100 | 21 (21%, windowed) | 7 | 0 | 11 |
| 49 (cycle 2) | ~07:19 | 100 | 19 (19%, windowed) | 6 | 0 | 5 |
| 50 (cycle 2) | ~08:18 | 100 | 19 (19%, windowed) | 6 | 0 | 0 (no cp filed) |
| 51 (cycle 2) | ~09:19 | 100 | 19 (19%, windowed) | 6 | 0 | 1 |
| 52 (cycle 2) | ~10:19 | 100 | 21 (21%, windowed) | 6 | 1 | 4 |
| 53 (cycle 2) | ~11:18 | 100 | 21 (21%, windowed) | 6 | 1 | 4 |
| 54 (cycle 2) | ~12:18 | 0 (ring reset on gateway restart) | 0 | 0 | 0 | 0 measurable (post-restart) |
| 55 (cycle 2) | ~13:18 | 2 (refilling post-restart) | 0 | 0 | 0 | 2 |
| 56 (cycle 2) | ~14:18 | 4 (refilling post-restart) | 2 | 1 | 0 | 2 |
| 57 (cycle 2) | ~15:18 | 4 (refilling post-restart) | 2 | 1 | 0 | 0 (no cp filed) |
| 58 (cycle 2) | ~16:18 | 11 (refilling post-restart) | 3 | 2 | 0 | 7 (2 P22-449 + 5) |
| 59 (cycle 2) | ~17:20 | 13 (refilling post-restart) | 3 | 2 | 0 | 2 |
| 60 (cycle 2) | ~18:18 | 29 total / 20 recent (refilling post-restart) | 13 (10/20 recent) | 4 | 0 | 16 |
| 61 (cycle 2) | ~19:18 | 35 total / 20 recent (refilling post-restart) | 16 (11/20 recent) | 5 | 0 | 6 |
| 62 (cycle 2) | ~20:18 | 37 total / 20 recent (refilling post-restart) | 18 (12/20 recent) | 6 | 0 | 2 |
| 63 (cycle 2) | ~21:19 | 39 total / 20 recent (refilling post-restart) | 18 (10/20 recent) | 6 | 0 | 2 |
| 64 (cycle 2) | ~22:19 | 43 total / 20 recent (refilling post-restart) | 20 (11/20 recent) | 7 | 0 | 4 |
| 65 (cycle 2) | ~23:18 | 55 total / 20 recent (refilling post-restart) | 28 (12/20 recent) | 11 | 0 | 12 |
| 66 (cycle 2) | ~00:18 | 67 total / 20 recent (refilling post-restart) | 33 (11/20 recent) | 12 | 0 | 12 |
| 67 (cycle 2) | ~01:18 | 67 total / 20 recent (refilling post-restart) | 33 (11/20 recent) | 12 | 0 | 0 (no cp filed) |
| 68 (cycle 2) | ~02:18 | 74 total / 20 recent (refilling post-restart) | 37 (9/20 recent) | 12 | 0 | 7 |
| 69 (cycle 2) | ~03:18 | 75 total / 20 recent (refilling post-restart) | 37 (9/20 recent) | 12 | 0 | 1 |
| 70 (cycle 2) | ~04:18 | 92 total / 20 recent (refilling post-restart) | 45 (9/20 recent) | 14 | 0 | 17 |
| 71 (cycle 2) | ~05:18 | 10 total / 10 recent (ring reset on gateway restart, refilling) | 5 (5/10 recent) | 0 | 0 | 10 post-restart (pre-restart window lost to audit) |
| 72 (cycle 2) | ~06:18 | 25 total / 20 recent (refilling post-restart) | 11 (8/20 recent) | 0 | 0 | 15 |
| 73 (cycle 2) | ~07:18 | UNMEASURED (bridge down, no snapshot) | — | — | — | unmeasured (no cp filed) |
| 74 (cycle 2) | ~08:18 | UNMEASURED (bridge down, no snapshot) | — | — | — | unmeasured (no cp filed) |
| 75 (cycle 2) | ~09:21 | 25 total / 20 recent (refilling post-restart) | 11 (8/20 recent) | 0 | 0 | 0 vs leg 72 (no cp filed) |
| 76 (cycle 2) | ~10:18 | 29 total / 20 recent (refilling post-restart) | 13 (8/20 recent) | 1 | 0 | 4 |
| 77 (cycle 2) | ~11:18 | 35 total / 20 recent (refilling post-restart) | 16 (9/20 recent) | 3 | 0 | 6 |
| 78 (cycle 2) | ~12:18 | 39 total / 20 recent (refilling post-restart) | 17 (9/20 recent) | 4 | 0 | 4 |
| 79 (cycle 2) | ~13:18 | 45 total / 20 recent (refilling post-restart) | 22 (11/20 recent) | 4 | 0 | 6 |
| 80 (cycle 2) | ~14:18 | 45 total / 20 recent (refilling post-restart) | 22 (11/20 recent) | 4 | 0 | 0 (no cp filed) |
| 81 (cycle 2) | ~15:18 | 52 total / 20 recent (refilling post-restart) | 23 (9/20 recent) | 4 | 0 | 7 |
| 82 (cycle 2) | ~16:18 | 52 total / 20 recent (refilling post-restart) | 23 (9/20 recent) | 4 | 0 | 0 (no cp filed) |
| 83 (cycle 2) | ~17:18 | 52 total / 20 recent (refilling post-restart) | 23 (9/20 recent) | 4 | 0 | 0 (no cp filed) |
| 84 (cycle 2) | ~18:18 | 61 total / 20 recent (refilling post-restart) | 26 (8/20 recent) | 4 | 1 | 9 |
| 85 (cycle 2) | ~19:18 | 61 total / 20 recent (refilling post-restart) | 26 (8/20 recent) | 4 | 1 | 0 (no cp filed) |
| 86 (cycle 2) | ~20:18 | 75 total / 20 recent (refilling post-restart) | 31 (7/20 recent) | 4 | 1 | 14 |
| 87 (cycle 2) | ~21:18 | 80 total / 20 recent (refilling post-restart) | 35 (9/20 recent) | 4 | 1 | 5 |
| 88 (cycle 2) | ~22:18 | 80 total / 20 recent (refilling post-restart) | 35 (9/20 recent) | 4 | 1 | 0 (no cp filed) |
| 89 (cycle 2) | ~23:18 | 82 total / 20 recent (refilling post-restart) | 37 (11/20 recent) | 5 | 1 | 2 |
| 90 (cycle 2) | ~00:18 | 96 total / 20 recent (refilling post-restart) | 43 (11/20 recent) | 5 | 1 | 14 |
| 91 (cycle 2) | ~01:19 | 100 total / 20 recent (windowed at cap) | 43 (8/20 recent) | 6 | 1 | 9 |
| 92 (cycle 2) | ~02:18 | 100 total / 20 recent (windowed at cap) | 43 (8/20 recent) | 6 | 1 | 0 (no cp filed) |
| 93 (cycle 2) | ~03:18 | 100 total / 20 recent (windowed at cap) | 42 (7/20 recent) | 6 | 1 | 6 |
| 94 (cycle 2) | ~04:18 | 100 total / 20 recent (windowed at cap) | 42 (6/20 recent) | 6 | 1 | 1 |
| 95 (cycle 2) | ~05:18 | 100 total / 20 recent (windowed at cap) | 42 (6/20 recent) | 6 | 1 | 0 (no cp filed) |
| 96 (cycle 2) | ~06:18 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 15 |
| 97 (cycle 2) | ~07:18 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 98 (cycle 2) | ~08:18 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 99 (cycle 2) | ~09:18 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 100 (cycle 2) | ~10:18 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 101 (cycle 2) | ~11:18 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 102 (cycle 2) | ~12:19 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 103 (cycle 2) | ~13:19 | 100 total / 20 recent (windowed at cap) | 41 (7/20 recent) | 5 | 1 | 0 (no cp filed) |
| 104 (cycle 2) | ~14:22 | 100 total / 20 recent (windowed at cap) | 45 (14/20 recent) | 2 | 1 | 13 |
| 105 (cycle 2) | ~15:18 | 100 total / 20 recent (windowed at cap) | 45 (14/20 recent) | 2 | 1 | 0 (no cp filed) |
| 106 (cycle 2) | ~16:18 | 100 total / 20 recent (windowed at cap) | 45 (14/20 recent) | 2 | 1 | 0 (no cp filed) |
| 107 (cycle 2) | ~17:18 | 100 total / 20 recent (windowed at cap) | 45 (14/20 recent) | 2 | 1 | 0 (no cp filed) |
| 108 (cycle 2) | ~18:20 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 2 |
| 109 (cycle 2) | ~19:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 110 (cycle 2) | ~20:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 111 (cycle 2) | ~21:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 112 (cycle 2) | ~22:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 113 (cycle 2) | ~23:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 114 (cycle 2) | ~00:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 115 (cycle 2) | ~01:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 116 (cycle 2) | ~02:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 117 (cycle 2) | ~03:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 118 (cycle 2) | ~04:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 119 (cycle 2) | ~05:18 | 100 total / 20 recent (windowed at cap) | 45 (13/20 recent) | 2 | 1 | 0 (no cp filed) |
| 120 (cycle 2) | ~06:18 | 100 total / 20 recent (windowed at cap) | 45 (9/20 recent) | 2 | 0 | 15 |
| 121 (cycle 2) | ~07:18 | 100 total / 20 recent (windowed at cap) | 45 (9/20 recent) | 2 | 0 | 0 (no cp filed) |
| 122 (cycle 2) | ~08:18 | 100 total / 20 recent (windowed at cap) | 45 (9/20 recent) | 2 | 0 | 0 (no cp filed) |
| 123-135 (cycle 2) | ~09:18-21:18 | UNMEASURED x13 (bridge down, no snapshot) | — | — | — | unmeasured (no cp filed) |
| 136 (cycle 2) | ~22:18 | 100 total / 20 recent (windowed at cap) | 45 (8/20 recent) | 2 | 1 | 3 vs leg 122 |
| 137 (cycle 2) | ~23:18 | 100 total / 20 recent (windowed at cap) | 45 (8/20 recent) | 2 | 1 | 0 vs leg 136 (no cp filed) |
| 138 (cycle 2) | ~00:18 | 100 total / 20 recent (windowed at cap) | 45 (7/20 recent) | 2 | 1 | 1 vs leg 137 |
| 139 (cycle 2) | ~01:18 | 100 total / 20 recent (windowed at cap) | 40 (3/20 recent) | 2 | 1 | 13 vs leg 138 |
| 140 (cycle 2) | ~02:18 | 100 total / 20 recent (windowed at cap) | 40 (3/20 recent) | 2 | 1 | 0 vs leg 139 (no cp filed) |
| 141 (cycle 2) | ~03:18 | 100 total / 20 recent (windowed at cap) | 40 (3/20 recent) | 2 | 1 | 0 vs leg 140 (no cp filed) |
| 142 (cycle 2) | ~04:18 | 100 total / 20 recent (windowed at cap) | 39 (2/20 recent) | 2 | 1 | 2 vs leg 141 |
| 143 (cycle 2) | ~05:18 | 100 total / 20 recent (windowed at cap) | 37 (0/20 recent) | 2 | 1 | 2 vs leg 142 |
| 144 (cycle 2) | ~06:18 | 100 total / 20 recent (windowed at cap) | 36 (6/20 recent) | 1 | 1 | 15 vs leg 143 |
| 145 (cycle 2) | ~07:18 | 100 total / 20 recent (windowed at cap) | 36 (6/20 recent) | 1 | 1 | 0 vs leg 144 (no cp filed) |
| 146 (cycle 2) | ~08:18 | 100 total / 20 recent (windowed at cap) | 36 (6/20 recent) | 1 | 1 | 0 vs leg 145 (no cp filed) |
| 147 (cycle 2) | ~09:18 | 100 total / 20 recent (windowed at cap) | 36 (6/20 recent) | 1 | 1 | 0 vs leg 146 (no cp filed) |
| 148 (cycle 2) | ~10:18 | 100 total / 20 recent (windowed at cap) | 35 (6/20 recent) | 1 | 1 | 1 vs leg 147 |
| 149 (cycle 2) | ~11:18 | 100 total / 20 recent (windowed at cap) | 36 (8/20 recent) | 2 | 1 | 2 vs leg 148 |
| 150 (cycle 2) | ~12:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 2 vs leg 149 |
| 151 (cycle 2) | ~13:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 150 (no cp filed) |
| 152 (cycle 2) | ~14:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 151 (no cp filed) |
| 153 (cycle 2) | ~15:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 152 (no cp filed) |
| 154 (cycle 2) | ~16:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 153 (no cp filed) |
| 155 (cycle 2) | ~17:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 154 (no cp filed) |
| 156 (cycle 2) | ~18:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 155 (no cp filed) |
| 157 (cycle 2) | ~19:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 156 (no cp filed) |
| 158 (cycle 2) | ~20:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 157 (no cp filed) |
| 159 (cycle 2) | ~21:18 | 100 total / 20 recent (windowed at cap) | 38 (10/20 recent) | 3 | 1 | 0 vs leg 158 (no cp filed) |
| 160 (cycle 2) | ~22:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 4 vs leg 159 |
| 161 (cycle 2) | ~23:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 160 (no cp filed) |
| 162 (cycle 2) | ~00:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 161 (no cp filed) |
| 163 (cycle 2) | ~01:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 162 (no cp filed) |
| 164 (cycle 2) | ~02:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 163 (no cp filed) |
| 165 (cycle 2) | ~03:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 164 (no cp filed) |
| 166 (cycle 2) | ~04:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 165 (no cp filed) |
| 167 (cycle 2) | ~05:18 | 100 total / 20 recent (windowed at cap) | 40 (12/20 recent) | 3 | 1 | 0 vs leg 166 (no cp filed) |
| 168 (cycle 2) | ~06:18 | 100 total / 20 recent (windowed at cap) | 42 (12/20 recent) | 2 | 1 | 11 vs leg 167 |
| 169 (cycle 2) | ~07:18 | 100 total / 20 recent (windowed at cap) | 41 (10/20 recent) | 2 | 1 | 4 vs leg 168 |
| 170 (cycle 2) | ~08:18 | 100 total / 20 recent (windowed at cap) | 41 (10/20 recent) | 2 | 1 | 0 vs leg 169 (no cp filed) |
| 171 (cycle 2) | ~09:18 | 100 total / 20 recent (windowed at cap) | 41 (10/20 recent) | 2 | 1 | 0 vs leg 170 (no cp filed) |
| 172 (cycle 2) | ~10:18 | 100 total / 20 recent (windowed at cap) | 41 (9/20 recent) | 2 | 1 | 1 vs leg 171 |
| 173 (cycle 2) | ~11:18 | 100 total / 20 recent (windowed at cap) | 41 (9/20 recent) | 2 | 1 | 0 vs leg 172 (no cp filed) |
| 174 (cycle 2) | ~12:18 | 0 (ring reset on gateway restart) | 0 | 0 | 0 | 0 measurable (post-restart; pre-restart window lost to audit) |
| 175 (cycle 2) | ~13:18 | 0 (post-restart, still empty) | 0 | 0 | 0 | 0 vs leg 174 (no cp filed) |
| 176 (cycle 2) | ~14:18 | 0 (ring reset on gateway restart) | 0 | 0 | 0 | 0 measurable (post-restart; any receipts between leg-175 snapshot and restart lost to audit) |
| 177 (cycle 2) | ~15:18 | 0 (post-restart, still empty) | 0 | 0 | 0 | 0 vs leg 176 (no cp filed) |
| 178 (cycle 2) | ~16:18 | 0 (post-restart, still empty) | 0 | 0 | 0 | 0 vs leg 177 (no cp filed) |
| 179 (cycle 2) | ~17:18 | 0 (ring reset on gateway restart) | 0 | 0 | 0 | 0 measurable (post-restart; any receipts between leg-178 snapshot and restart lost to audit) |
