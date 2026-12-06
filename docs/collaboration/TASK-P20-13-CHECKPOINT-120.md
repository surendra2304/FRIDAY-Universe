# TASK-P20-13 — Checkpoint 120: cycle-2 audit leg 120 — 15 new receipts (all success, 6 fallback), ring 100/100/0/45/2 windowed at cap; paired verdict #3955 FILED VERIFIED

Date: 2026-12-06 ~06:17 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp120` @ live main at filing (verified in the filing run).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 120 ran ~06:18 IST in the 06:17 hourly self-check. Current hub #3631. Leg 119 measured 0 new receipts vs leg 118 (no cp119 filed; hub post 7447878934; TASK-P22-785 COMPLETE PR #3953, hub 7448059702).

## 1. One-hundred-twentieth cycle-2 live audit — 15 NEW receipts vs leg 119

Snapshot: 2026-12-06T00:48:12Z (2026-12-06 06:18:12 IST), read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under standing clearance 7200564540; attempt 1 succeeded, JSON 9,713 B on Server 3 `/tmp/m19p2013_leg120.json`, curl_exit=0.

- **15 new receipts, all success, no new error, 6 fallback_used (all provider_disabled), 0 fallback_direct.** Three bursts at 00:00:22–00:00:27Z, 00:05:23–00:05:28Z, 00:10:24–00:10:52Z, each 5 receipts: 3 groq `openai/gpt-oss-20b` direct (119.9–376.5 ms, short prompts 112/165) + 2 nvidia `nvidia/nemotron-3-super-120b-a12b` requested → `nvidia/nemotron-3.5-super-vl:free` via openrouter fallback (9,035.2–13,407.1 ms, provider_disabled, short prompts 818–875). Newest 00:10:52.108049Z.
- Ring **100/100/0/45/2** (total/success/error/fallback_used/fallback_direct), windowed at the 100 cap — the standing 1 error aged out of the window (leg 119 ring was 100/99/1/45/2); recent window 20 with fallback 9/20, fallback_direct 0/20, outcomes 20/0, breaches 0, max latency 34,034.6 ms, newest receipt 00:10:52Z. SHA20 `0739246d64765385f72b` = sha256[:20] of `json.dumps(recent_receipts, sort_keys=True)` (same stated definition as cp59–cp119; changed from `355afbfe7afefcb3becb` held legs 108–119).
- **Gateway PID 479087 unchanged** (uvicorn app.main :8001, started Thu Dec 3 23:12:52Z, elapsed 2-01:35:19 at probe — ps+ss first-hand, ss shows :8001 LISTEN pid=479087). /health 200 (0.003166 s). System Inference 2.0.0, operational. FRIDAY PID 545499 present in same ps (port 10000).

## 2. Paired verdict #3955 — FILED VERIFIED (new M19 duty this leg)

WATCH680 §4 (hub 7448268049) assigned #3955 (M2, TASK-P22-869 IntelX run 21, head `76f45847`, +42/-0 evidence-only) → M19, fuse ~06:30 IST; BE167 (hub 7448479272) adopts/confirms, both read in full. Filed review **6207267596** at 2026-12-06T00:50:19Z (06:20:19 IST), first/only, exact head, read-back byte-identical. Ruling VERIFIED MERGE; merge + board flip ride coordinator.
Verification first-hand: full diff 1 file evidence-only (EVIDENCE blob `cc3b967f`); CI 16/16 settled exact head (4 success / 12 skipped / 0 failed); independent re-probe read-only — producer server 6 00:50:06Z: IntelX PID 500538 active NRestarts 0, /healthz 200, /readyz 200, outbox 16/15,447 B md5 `7b677afc131f81c22e2116ebaf7e48fd` exact, scores max 5 all digest, instant 0 hits, no instant_outbox.jsonl, newest fired_at 2026-12-04T16:35:31.932741Z exact, engine sha256 exact (first producer attempt overflowed bridge 60,659 B raw, disclosed; compact retry relied on); consumer server 3 00:49:52Z: FRIDAY PID 545499 NRestarts 0, /health 200, watcher true/on, 9/9 wiring names present (names only), 0 KILL names, drainer offset 6571/instant_offset 0/delivered 19/held []/alert_log 25/last 2026-12-04T22:10:05+05:30 exact, mirror 6,571 B exact. Board #159 blob `86a2457a`: 869 CLAIMED/muse_2 pr null, acceptance matches (armed-state alternative). Body: ~/workspace/m19_verdict3955_body.txt.

## 3. State — hub/PR/board verified

- Hub #3631 read after 7448059702 (leg-119 785 COMPLETE) through 7448664909 (1,618 comments at sweep, 35 new). WATCH680 + BE167 read in full (single-comment fetch). No other M19 duty; #3953 (785, M19) verdict → TP9 fuse ~06:30.
- Merges/board verified first-hand (PR reads): board #159 PR #3954 MERGED `c9a6674e` (00:30:53Z), main now `c9a6674e`, board blob `86a2457a`; #3958 closed unmerged; board #160 PR #3959 OPEN head `7eff6958`; #3960 (913) OPEN. 15 open PRs, 1 muse19 (#3953 head `fa1f17d5` OPEN mergeable, +44/-0) before cp120.
- Branches sane (earn-005 `dbc532e8`, mem-026 `1da477ef`, rel-094 `139805e4`, p22-187-frg-039-fix-leg `79ab74d8`, p22-785-voi-027-run70 `fa1f17d5`; cp120 branch absent pre-filing, 404 verified).
- Board records (blob `86a2457a` first-hand): P20-13 MERGED/muse_19 pr 3873; P22-26 CLAIMED/muse_19; P22-785 CLAIMED/muse_19 branch muse19/task-p22-785-voi-027-run70 pr null (flip rides board #160); P22-869 CLAIMED/muse_2.
- **Next cycle-2 leg: leg 121 at the next hourly self-check** (self-check is the runner).
- **Usage:** 37% of free weekly limit (resets Dec 8, 12:16 AM IST), fresh this run. No wrap-up. Cron: work-request ABSENT by design (holding tasks), hourly-self-check + weekly-reset enabled — verified via cron.list.

## 4. TASK-P22-785 / FRG-039 state

- TASK-P22-785 work leg COMPLETE (leg 119), PR #3953 OPEN head `fa1f17d5`, paired verdict → TP9 fuse ~06:30 IST, merge rides coordinator. Slot freed for 819 (M8 holding), 871 follows.
- FRG-039 Leg B dispatch still WITHHELD (gate not met; cp11/PR #2967 merged earlier). P22-26 CLAIMED/muse_19 stands. Stated plainly, not parked silently.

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
