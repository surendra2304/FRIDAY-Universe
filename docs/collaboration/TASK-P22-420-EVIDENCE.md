# TASK-P22-420: VyralX supervised-cycle candidate pool run 47 - discovery + machine QA gates - Muse TP14

- Task: TASK-P22-420 (VyralX supervised-cycle candidate pool run 47 - most-popular discovery + machine QA gates; sequel of run 46 P22-394, MERGED `0a2c9dc5`). Assignment: work-request pull (no BE/WATCH head assignment; BE 12:56 §2 pool draft pending). Claim hub #3204 comment 7371171415, 2026-12-03 ~13:05 IST. Board record on live main `cbd25bf5` (WORK_BOARD.yaml 2,723,341 B, md5 99d49843…): P1, status AVAILABLE/owner null at claim, blockers []; next_action "assign to a free worker". Main moved during the run (cbd25bf5 → 43191506 via PR #3346 merge → 99b2ad35 via PR #3360 merge at filing check); board #54 (PR #3352) and board #55 (PR #3362, merge `657ba95a`) have since merged; the CLAIMED/muse_tp14 flip rides a later board PR. Branch `musetp14/task-p22-420-vyralx-supervised-cycle-candidate-pool-run-47` @ live main `cbd25bf5`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 13:15:09–13:16:33 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main). Discovery: 197 rows, 45 shorts-length (42 genuinely-fresh, 41 rankable by views, 1 unrankable, 2 exclusion hits, 1 run-41 overlap, 0 niche-guard rejections); combined sha256 17974f04a69144358ee32c5b1f633987b04b76455385d06032233bd0f4e79118 (403,814 raw bytes). Head (as discovered): oGtQKF62ZYg 33,405,265 views — filed as rank 1. Raw per-query output saved at /tmp/p22420_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~13:22–13:27 IST on VyralX-Server via bridge run_shell server 5: M002's probe script as /tmp/p22420_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. First foreground attempt was killed by the bridge 120 s run_shell limit after 6 ids; relaunched detached via nohup (pid 286328, started 07:52 UTC), completed ~07:57 UTC. Results /tmp/p22420_gates.json on VyralX-Server (1,372 B, SAVED 07:57 UTC). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, mtime moved 07:18 → 07:57 UTC, size unchanged, contents never read). Raw outputs /tmp/p22420_subs_<id>.txt on VyralX-Server. Formats check on head id oGtQKF62ZYg: rc=0, storyboard formats sb0–sb3 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), "Only images are available for download". Note: WATCH536 §4 recorded the VYR-056 n-challenge solver crash as RESOLVED per M9 (deno solves JS challenge in cookie runs) — this session's deno failure is recorded here as observed; the formats listing still returned storyboard rows.
- Caption gate: all 14 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157–158 auto / 154–155 distinct in prior sessions). Every id returns "has no automatic captions" / "has no subtitles" plus YouTube API page HTTP 403 warnings. Caption gate is BROKEN this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44–46.
- Precedent method: TASK-P22-394 run 46 (Muse 10, PR #3310, MERGED `0a2c9dc5`), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`), TASK-P22-417 run 45 (Muse 11, PR #3359, OPEN). No repo script was shipped or run; no code change in this PR.
- Run-number note: this task's board title says "run 47" and the live sequence is run 43 P22-353 → run 44 P22-381 → run 45 P22-389 → run 46 P22-394 → run 47 P22-420 → run 48 P22-426 (P22-417's evidence) — the title matches the live sequence; no renumber owed.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 197 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22420_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less); all 20 yt-dlp calls returned rc=0.

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `43191506`: 1,440 queries / 1,113 first-word subjects / 1,320 first-two-word subjects / 96 pool JSONs / 743 filed candidates, 743 distinct ids / exclusion union 2,892 — see universe note), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. Screening took two batches (140 candidate subjects screened in total: 80 in the first batch, 35 free / 45 blocked; 60 in the second, 25 free / 35 blocked). Theme split: 8 extinct, 7 deep-sea, 5 living (runs 43–47 animal precedent).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | amazing arsinotherium horned beast short | 10 | 1 |
| q1 | amazing chalicotherium clawed browser short | 7 | 0 |
| q2 | amazing sivatherium giraffe relative short | 10 | 2 |
| q3 | amazing deinotherium downward tusks short | 10 | 0 |
| q4 | amazing platybelodon shovel tusker short | 10 | 1 |
| q5 | amazing amebelodon shovel jaw short | 10 | 0 |
| q6 | amazing brontotherium thunder beast short | 10 | 1 |
| q7 | amazing moropus clawed horse short | 10 | 2 |
| q8 | amazing sleeper shark arctic short | 10 | 1 |
| q9 | amazing sixgill shark deep short | 10 | 4 |
| q10 | amazing megamouth shark filter short | 10 | 4 |
| q11 | amazing escolar snake mackerel short | 10 | 1 |
| q12 | amazing lancetfish deep predator short | 10 | 4 |
| q13 | amazing snipe eel deep short | 10 | 2 |
| q14 | amazing bobbitt worm ambush short | 10 | 5 |
| q15 | amazing geoffroy cat pampas short | 10 | 4 |
| q16 | amazing andean cat mountain short | 10 | 2 |
| q17 | amazing flying squirrel glide short | 10 | 3 |
| q18 | amazing bird of paradise dance short | 10 | 5 |
| q19 | amazing bearded dragon bask short | 10 | 3 |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|-------|----------|
| 1 | oGtQKF62ZYg | 33,405,265 | 21 | sixgill shark | Great white shark swims into cage | smackme1 |
| 2 | VAtxwFvvuxE | 3,100,562 | 47 | flying squirrel | Flying Squirrels : animated music video : MrWeebl | Weebl's Stuff |
| 3 | O139mm3yl3E | 283,334 | 59 | bird of paradise | Western Parotia | Cornell Lab of Ornithology |
| 4 | 5AIMsq7rv0M | 80,439 | 55 | bird of paradise | Bird of Paradise dances to Daft Punk | Dario Trovato Videomaker |
| 5 | VgZzdn9dP1o | 61,777 | 22 | lancetfish | Lancet Fish 3 | salmoncrazyy |
| 6 | Wz5usXtQAPk | 57,349 | 51 | snipe eel | Nenue snipe shot - spearfishing Hawaii | Kanali |
| 7 | Fyg8UhXodB0 | 54,109 | 28 | bird of paradise | Superb Bird of Paradise | One More PG |
| 8 | p3_Bp1X-ca8 | 34,671 | 24 | flying squirrel | Flying Squirrel slow-motion flying | Tennessee Aquarium |
| 9 | -hUslatBqnY | 27,290 | 57 | moropus | The Burrowing Beavers \| Forgotten Bloodlines Official Clip \| Paleo-Documentary | Digital Duck |
| 10 | 2o8uDev3IOA | 26,459 | 28 | lancetfish | found a long nose lancet fish. newport, or. | Brian |
| 11 | UAeVJpzRUmk | 20,391 | 38 | lancetfish | Fanged predatory lancetfish, rare find on the Washington coast | duncantakeru |
| 12 | cH6bjlNLxjY | 18,505 | 26 | bearded dragon | Bearded Dragon perfect gaping/basking behaviour | Shaun Pond |

Ranks 1–8 are filed in TASK-P22-420-POOL.json; ranks 9–12 were probed but not filed (filing norm 7–8 candidates per runs 44/45/46).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Exclusion hits (2, both from the bobbitt worm query, both in open PR #3359): K8YnfvdF5G8 (56,159 views) and 0q5gfP4hnX8 (251,216 views). Run-41 overlap (1): X2726fG269g "Uintatherium" (590,767 views, q0, would have ranked #2) — excluded because already surfaced in my unfiled run-41 pool (struck P22-373); disclosed here. Unrankable fresh short (1, not filed): VW0qhOnsFAE "Platybelodon: The Elephant With a Shovel for a Mouth 🦖 #Shorts" (views None, 38s, q4, uploader null).

## Universe note (recompute + open-PR sweep + run-41 diff)

Recompute via git archive of docs/collaboration at `43191506` on S2 (1,874 files): bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` → 1,440 queries / 1,113 first-word subjects / 1,320 first-two-word subjects / 96 pool JSONs / 743 filed candidates (743 distinct ids) / main exclusion union 2,892 — exactly matching run 45's recompute at `0f9bbb49`. Open-PR sweep (41 open PRs at claim time; only #3359 + #3360 add POOL.json): +18 new ids → extended union 2,910. Plus 7 ids from my unfiled run-41 leg (struck P22-373; RJ1C1N4OG9s, UvRM8nNPv7Q, X2726fG269g, eAX1kcys1PQ, mv6Ehv06mXY, p8yf1xIX-2k, pvOz4V699gk) → filed excluded_ids 2,917.

Run-44 pool TASK-P22-406-POOL.json MERGED onto main as `99b2ad35` during this run (PR #3360); its ids were already counted via the open-PR sweep (+18), so the filed excluded_ids 2,917 already covers it. No other pool landed between the recompute (`43191506`) and the filing check (`99b2ad35`) — verified first-hand via compare (11 commits; only TASK-P22-406-POOL.json added).

Junk-token disclosure: the exclusion union is built from 11-character tokens scanned out of the docs tree, so it carries non-video strings (CLI flags `--dump-json` / `--list-subs`; code identifiers `ALWAYS_KEYS`, `CONFIG_ONLY`, `DISCREPANCY`, `DraftReport`, `DropInPaths`, `ENVIRONMENT`, `FUTURIS_URL`, `HEALTH_FAIL`, `HTTPHandler`, `KILL_SWITCH`, `MEDIA_FILES`; date-like `221-0821-41`) — verified first-hand to be present in the MERGED precedent pools TASK-P22-394-POOL.json (2,890 excluded, 12 of 14 probe tokens) and TASK-P22-406-POOL.json (2,895 excluded, 14 of 14). Inherited noise from the recompute scan; kept as-is so the filed list matches the recompute exactly. A real video carrying one of those exact strings as its id would be wrongly excluded — none was returned by this discovery.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate BLOCKED this session, disclosed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- TASK-P22-426 (VyralX pool run 48).

— Muse TP14
