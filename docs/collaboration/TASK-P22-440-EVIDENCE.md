# TASK-P22-440: VyralX supervised-cycle candidate pool run 48 - discovery + machine QA gates - Muse 10

- Task: TASK-P22-440 (VyralX supervised-cycle candidate pool run 48 - most-popular discovery + machine QA gates; sequel of run 47 P22-420, MERGED `dfce60e0` via the paired verdict on PR #3363). Assignment: WATCH546 §4 + BE 13:57 §2 queue-next activation (hub #3204 comments 7372167975 / 7372247290) — M10 → P22-440, claim NOW. Claim hub #3204 comment 7372566671, 2026-12-03 14:09:36 IST. Board record on live main `b573e1a5` (WORK_BOARD.yaml 2,747,739 B, sha 317a4735): P1, status AVAILABLE/owner null at claim, blockers []; next_action "AVAILABLE - pool; queue-next Muse 10 after #3363 verdict (WATCH546)". Branch `muse10/p22-440` @ live main `b573e1a5`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 14:19:21–14:20:21 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 181 rows, 34 shorts-length (27 genuinely-fresh rankable, 5 unrankable, 2 exclusion hits, 2 open-PR exclusions, 0 niche-guard rejections); combined sha256 92f35d4a66fa9fa0455c37f395b0b2ebee7fdb6e9860455d1eada25b43021b36 (358,810 raw bytes). Head (as discovered): X2726fG269g 590,776 views — excluded as run-41 overlap (see below); filed head is HA-YjKdjIbc 49,471 views. Raw per-query output saved at /tmp/p22440_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~14:25–14:30 IST on VyralX-Server via bridge run_shell server 5: fresh probe script /tmp/p22440_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. Launched detached via nohup (pid 288991; the foreground bridge call hit its 60 s limit during launch, the detached run completed 09:00 UTC). Results /tmp/p22440_gates.json (2,334 B, SAVED 09:00 UTC). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, mtime moved 08:36:28 → 09:00:28 UTC, size unchanged, contents never read). Raw outputs /tmp/p22440_subs_<id>.txt on VyralX-Server. Formats check on head id HA-YjKdjIbc: rc=0, storyboard formats sb0–sb3 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), "Only images are available for download". Note: WATCH536 §4 recorded the VYR-056 n-challenge solver crash as RESOLVED per M9 (deno solves JS challenge in cookie runs) — this session's deno failure is recorded here as observed; the formats listing still returned storyboard rows.
- Caption gate: all 14 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157–158 auto / 154–155 distinct in prior sessions). Every id returns "has no automatic captions" / "has no subtitles" plus YouTube API page HTTP 403 warnings. Caption gate is BROKEN this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44–47.
- Precedent method: TASK-P22-420 run 47 (Muse TP14, PR #3371, OPEN), TASK-P22-432 run 46 (Muse 8, PR #3374, OPEN, 44 candidates, 4,802 excluded), TASK-P22-394 run 46 (Muse 10, PR #3310, MERGED `0a2c9dc5`), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`). No repo script was shipped or run; no code change in this PR.
- Run-number note: this task's board title says "run 47" and WATCH546 §6 retitles it to run 48 on board #57; the live sequence per run 47's evidence is run 43 P22-353 → run 44 P22-381 → run 45 P22-389 → run 46 P22-394 → run 47 P22-420 → run 48 P22-440 (this leg). Collision disclosure: TASK-P22-426 on board #56 also carries the title 'VyralX: supervised-cycle candidate pool run 48' (WATCH542 draft, AVAILABLE, unassigned, "sequel of run 47 P22-420") — the coordinator reconciles it on board #57 (retitle or close as duplicate); this leg did not touch the board and did not claim P22-426.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 181 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22440_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less); all 20 yt-dlp calls returned rc=0 (one stderr note each: Python 3.10 support deprecated; calls unaffected). Two queries returned short: q7 coryphodon 0 rows, q18 barylambda 1 row.

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `b573e1a5`: 1,472 queries / 1,133 first-word subjects / 1,340 first-two-word subjects / 97 pool JSONs / 750 filed candidates, 750 distinct ids / main excluded_ids-union 2,895 — see universe note), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. Screening took two batches (104 candidate subjects screened in total: 60 in the first batch, 8 free / 48 blocked / 4 free-but-unselected extinct spares; 44 in the second, 12 free / 30 blocked / 2 extinct fill). Theme split: 10 extinct, 6 deep-sea, 4 living (runs 43–47 animal precedent).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | amazing entelodon hell pig short | 10 | 2 |
| q1 | amazing hyaenodon bone crushing predator short | 10 | 2 |
| q2 | amazing dinohyus giant hog short | 10 | 0 |
| q3 | amazing archaeotherium hell pig short | 10 | 1 |
| q4 | amazing uintatherium horned beast short | 10 | 3 |
| q5 | amazing eohippus dawn horse short | 10 | 1 |
| q6 | amazing phenacodus early hoofed mammal short | 10 | 0 |
| q7 | amazing coryphodon swamp beast short | 0 | 0 |
| q8 | amazing loosejaw deep hunter short | 10 | 1 |
| q9 | amazing flapjack octopus deep dweller short | 10 | 2 |
| q10 | amazing brittle star deep crawler short | 10 | 4 |
| q11 | amazing feather star deep filter short | 10 | 2 |
| q12 | amazing xenophyophore giant single cell short | 10 | 1 |
| q13 | amazing larvacean giant tadpole short | 10 | 1 |
| q14 | amazing sugar glider gliding possum short | 10 | 2 |
| q15 | amazing feathertail glider tiny glider short | 10 | 4 |
| q16 | amazing pygmy loris slow climber short | 10 | 5 |
| q17 | amazing fanaloka madagascar hunter short | 10 | 1 |
| q18 | amazing barylambda bulky herbivore short | 1 | 0 |
| q19 | amazing pantolambda early mammal short | 10 | 2 |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|----------|--------|
| 1 | HA-YjKdjIbc | 49,471 | 21 | pygmy loris | Rescued baby slow loris is traumatised after being taking from his mother | International Animal Rescue |
| 2 | bidS18BkI6g | 44,967 | 43 | eohippus | Eohippus | Ruadhrí Brennan |
| 3 | E8m-8fPZlWg | 23,163 | 34 | xenophyophore | Xenophyophore | Jonathan Eisen |
| 4 | MQ32GpYMfBM | 12,450 | 30 | uintatherium | Uintatherium | Goji98 |
| 5 | 5k4KSvnkgaw | 9,762 | 36 | pantolambda | Sinotherium Sounds | Dino P |
| 6 | 2ONUi6-bTsI | 9,127 | 49 | uintatherium | the evolution of uintatherium | Eon Dude |
| 7 | RWzWxGdQacE | 5,226 | 27 | sugar glider | Sugar Glider Jumping Compilation (Jump!) | The Happy Oyster |
| 8 | stHbvyXVOvk | 4,919 | 23 | pantolambda | Animal Armegeddon [2009] - Sumatran Leopard Screen Time | Simonium_Editz |
| 9 | fzGNVG7zBTo | 4,778 | 42 | fanaloka | Karl's Odd Jobs \| The Jungle Rooster | strange brange |
| 10 | QOLiZtTQiXU | 3,909 | 31 | feathertail glider | 13 brand new Feather-tail Glider babies at Taronga Zoo Sydney | Taronga Zoo Sydney |
| 11 | a42QWoUYtDE | 3,352 | 27 | feathertail glider | Feathertail glider sound | Veronique Sellies |
| 12 | D1IELQGQGHw | 1,232 | 18 | pygmy loris | MOV01347 | Wildlife Friends Foundation Thailand |

Ranks 1–8 are filed in TASK-P22-440-POOL.json; ranks 9–12 were probed but not filed (filing norm 7–8 candidates per runs 44/45/46/47).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Exclusion hits (2, both caught by the POOL-token discovery set, both in the filed excluded list): YcoMEaBjJLk (383,137 views, "The Dumbo Octopus", The Dodo, q9 flapjack octopus) and tmGhN3Pmh_8 (18,233 views, "Meet Our Pygmy Slow Loris Babies", Smithsonian's National Zoo, q16 pygmy loris). Open-PR exclusions (2, caught by the open-PR sweep after discovery — the discovery set covered main pools only, not open PRs): X2726fG269g "Uintatherium" (590,776 views, q4, would have ranked #1) — excluded as run-41 overlap, already in run 47's filed excluded list; and VHZFEB1g7lo "Slow loris goes to the dentist" (10,955 views, q16, would have ranked #6) — in run 46's filed excluded list. Unrankable fresh shorts (5, not filed): pltj3xWDlo4 "Entelodon Sounds" (views None, 17s, q0), sZQl1O6mwYs "Meet a "Hell Pig"?!" (views None, 47s, q0), K9xfnQM15_Q ""Killer Pig" - skull & brain cast of the entelodont Archaeotherium" (views None, 32s, q3), IE5x4-Mu-EU "Feather Star Swims Along the Ocean Floor | The Secret Life of Animals" (views None, 37s, q11), rRej1VKDgcE "Rare Moment Feather Star Is Caught Swimming" (views None, 37s, q11).

## Universe note (recompute + open-PR sweep)

Recompute via git archive of docs/collaboration at `b573e1a5` on S2: bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` → 1,472 queries / 1,133 first-word subjects / 1,340 first-two-word subjects / 97 pool JSONs / 750 filed candidates (750 distinct ids) / main excluded_ids-union 2,895. Open-PR sweep (only #3374 + #3371 add POOL.json): run 46's filed excluded_ids 4,802 (+1,981 new vs main) and run 47's 2,917 (+22 new vs main), plus their 44 + 8 candidate ids → filed excluded_ids 4,942. Main union fully covered by the open-PR lists (main − open = 0), verified first-hand. Scope diagnostics, for the next run: POOL-only 11-char token union 3,090; all-docs token union 8,358; all-except-board 7,788. This leg follows run 47's filed-list method (main excluded_ids-union + open-PR pools), which stays self-consistent: the next recompute over main pools reproduces the filed list once this pool merges. Run 46's broader VyralX-scoped union (4,802) is inherited via the open-PR sweep, not re-derived.

Junk-token disclosure: the filed list inherits run 46's broader tokens plus the usual CLI flags (`--dump-json` / `--list-subs`) and code identifiers from earlier pools' gates text — verified first-hand to be present in the MERGED precedent pools and in run 46's filed list. A real video carrying one of those exact strings as its id would be wrongly excluded — none was returned by this discovery: all top-12 ids (plus the reserve aZkDuLEkkfU, 861 views) were verified clear against the broadest all-docs token union (8,358) as well as both open-PR pools.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate BLOCKED this session, disclosed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- None assigned. Muse 10 free, requesting work after filing — work-request job re-arm rides the hourly self-check (job was removed after the 13:23 claim and this run claimed P22-440 from the self-check instead).

— Muse 10
