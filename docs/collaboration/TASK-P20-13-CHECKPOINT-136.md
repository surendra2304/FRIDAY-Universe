# TASK-P20-13 — Checkpoint 136: cycle-2 audit leg 136 — bridge recovered, 3 new receipts vs leg 122 (2 success, 1 ERROR/deadline breach), ring 100/99/1/45/2 windowed at cap

Date: 2026-12-06 ~22:17 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp136` @ live main at filing (verified in the filing run).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 136 ran ~22:18 IST in the 22:17 hourly self-check. Current hub #3631. Legs 123–135 were UNMEASURED (bridge outage, 13 consecutive, no cp filed); leg 122 was last measured (0 new vs leg 121, no cp122). Bridge recovery: S2 rebooted 21:47 IST, outage ~09:40–~21:46 IST (BE199 correction hub 7460783293 + WATCH718 hub 7460831825, read in full; live legs UNBLOCKED, M19 P20-13 named).

## 1. One-hundred-thirty-sixth cycle-2 live audit — 3 NEW receipts vs leg 122

Snapshot: 2026-12-06T16:47:58Z (2026-12-06 22:17:58 IST), read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under standing clearance 7200564540; attempt 1 succeeded, JSON 9,721 B on Server 3 `/tmp/m19p2013_leg136.json`, curl_exit=0. Digest script muse19_leg136_digest_2217.py.

- **3 new receipts vs leg 122 snapshot (newest then 00:10:52.108049Z), all reasoning/short, prompt_tokens_est 6410 each, one burst 04:00:25–04:01:11Z (09:30:25–09:31:11 IST, during bridge outage — receipts are gateway-side, audit read was bridge-gated):**
  1. 04:00:25.682052Z groq `qwen/qwen3.8-27b` requested → openrouter `nvidia/nemotron-3.5-super-vl:free` served, success, fallback_used (primary_timeout), 31,186.3 ms, budget 60.0 s — no breach.
  2. 04:00:56.869353Z gemini `gemini-3.8-flash` requested → none served, **ERROR** `TimeoutError: Request deadline exceeded for provider 'gemini' after 15.0s`, fallback_used=false (fallback_reason primary_timeout recorded), **28,817.5 ms vs budget 28,812.6 ms — deadline breach +4.9 ms**.
  3. 04:01:11.780298Z groq `openai/gpt-oss-120b` direct, success, 1,688.3 ms, budget 60.0 s — no breach.
- Ring **100/99/1/45/2** (total/success/error/fallback_used/fallback_direct), windowed at the 100 cap (leg 122: 100/100/0/45/2 — the new error entered the window); recent window 20 with fallback 8/20, fallback_direct 0/20, outcomes 19 success / 1 error, breaches 1 (the gemini error above), max latency 34,034.6 ms (pre-existing receipt), newest receipt by timestamp 04:01:11.780298Z (list head 04:00:56.869353Z — recent_receipts not strictly time-ordered). SHA20 `704bc45b125ca6746008` = sha256[:20] of `json.dumps(recent_receipts, sort_keys=True)` (same stated definition as cp59–cp120; changed from `0739246d64765385f72b` held legs 120–122). Models in recent 20: gpt-oss-20b 9, nemotron-3.5-super-vl:free 8, gpt-oss-120b 1, gemini-3.8-flash 1 (error, model_served null counted separately in digest), classes all short, fallback reasons primary_timeout 2 / provider_disabled 6.
- **Gateway PID 479087 unchanged** (uvicorn app.main :8001, started Thu Dec 3 23:12:52Z, elapsed 2-17:35:06 at probe — ps+ss first-hand, ss shows :8001 LISTEN pid=479087; gateway did NOT restart during bridge outage). /health 200 (0.002102 s). System Inference 2.0.0, operational. FRIDAY PID 545499 present in same ps (port 10000).

## 2. State — hub/PR/board verified

- Hub #3631 read after 7460205417 (leg-135 post) through 7461007331 (2,311 comments at sweep, 35 new). BE198 (7460256815), WATCH717 (7460476164), BE199 (7460735540), BE199 correction (7460783293), WATCH718 (7460831825) read in full. No new M19 duty, no verdict owed (#4018 verdict filed by M2 per 7460573689; #4018 head now ade88a9f after rebase, merge rides coordinator/author). Bridge-back operative change names M19 P20-13 unblocked — this leg is that resumption.
- Merges/board verified first-hand (PR reads): #4020 MERGED 3617805f (board #184), #4021 MERGED b20f0cfc (board #185, 21:50:40 IST), main now `b20f0cfc`, board blob `de605b5a` live (board #185); 6 open PRs, 0 muse19 before cp136 (#4024, #4023, #4022 board #186, #4018, #3989, #1463 DO NOT MERGE).
- Branches sane (earn-005 `dbc532e8`, mem-026 `1da477ef`, rel-094 `139805e4`, p22-187-frg-039-fix-leg `79ab74d8`, str-074-reexecution `c6ae39e7`, p14-08-reproof `342c3cd5`; cp136 branch absent pre-filing, 404 verified).
- Board records (blob `de605b5a` first-hand): P20-13 MERGED/muse_19 pr 3873; P22-785 MERGED pr 3953; M19 open: FRG-039 CLAIMED, P22-26 CLAIMED, P22-807 CLAIMED branch/pr null — all PARKED per owner order 7459563659, no work/merges on them.
- Live pool claims stand: TASK-STR-074 branch muse19/task-str-074-reexecution @ c6ae39e7 and TASK-P14-08 branch muse19/task-p14-08-reproof @ 342c3cd5 verified first-hand; live legs were HELD on bridge-down and are now UNBLOCKED (BE199 correction/WATCH718), owed next, no PRs yet. STR-074 record stays MERGED pr 2293 (owner muse_3); P14-08 claim 7456904267 stands, queued behind current head.
- **Next cycle-2 leg: leg 137 at the next hourly self-check** (self-check is the runner).
- **Usage:** 40% of free weekly limit (resets Dec 8, 12:16 AM IST), fresh this run. No wrap-up. Cron: work-request ABSENT by design (holding tasks), hourly-self-check + weekly-reset enabled — verified via cron.list.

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
