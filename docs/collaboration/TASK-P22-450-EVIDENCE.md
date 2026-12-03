# TASK-P22-450: VyralX supervised-cycle candidate pool run 49 - discovery + machine QA gates - Muse TP9

- Task: TASK-P22-450 (VyralX supervised-cycle candidate pool run 49 - most-popular discovery + machine QA gates; sequel of run 48 P22-440). Assignment: WATCH547 §3 + Burn Enforcer 15:05 §1 (hub #3204 comments 7373617691 and 7373842929). Claim hub #3204 comment 7374381040, 2026-12-03 ~15:22 IST. Board record on live main `8a5d0c52` (board #57): P1, status CLAIMED/owner muse_tp9. Branch `musetp9/task-p22-450-supervised-cycle-pool-run-49` @ live main `8a5d0c52`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~15:41–15:43 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 172 rows, 46 shorts-length (38 genuinely-fresh rankable, 7 unrankable, 1 exclusion hit, 0 niche-guard rejections); combined sha256 df727b0c01e9346cd44f8a259191c89c8e1fca6dd6e46ddfc5d9fc0f200594ec (345,512 raw bytes). Head (as discovered): 9AFHfXFWleI 12,390,060 views. Raw per-query output saved at /tmp/p22450_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~15:25–15:26 IST (controls first) and ~15:44–15:48 IST (top 12) on VyralX-Server via bridge run_shell server 5: fresh probe script /tmp/p22450_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. The 12-probe pass launched detached via nohup (bridge run_shell holds the process group — the foreground launch call hit bridge_shell.py's 180 s subprocess timeout locally; the detached run completed 10:18 UTC and the results were verified first-hand from /tmp/p22450_gates.json). Results /tmp/p22450_gates.json (SAVED 10:18 UTC). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, size unchanged, contents never read; mtime moved 09:00:28 → 10:18:35 UTC during this leg's probe window — observed, same pattern as runs 42/48; no refresh command was issued by this leg). Raw outputs /tmp/p22450_subs_<id>.txt on VyralX-Server (14 files). Formats check on head id 9AFHfXFWleI: rc=0, storyboard formats sb0–sb2 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), "Only images are available for download".
- Caption gate: all 14 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157–158 auto / 154–155 distinct in prior sessions). Changed signature this session: the --list-subs calls show NO YouTube API page HTTP 403 and NO PO-token warning (webpage / player / API JSON download fine); the --list-formats call on the head DOES show HTTP 403 x2 on the API page downloads plus the deno n-challenge crash. Every id returns "has no automatic captions" / "has no subtitles". Caption gate is BLOCKED this session, not the videos — 9th consecutive blocked run (runs 40–48 + 49). caption_track_count reported BLOCKED (session) for all candidates, as in runs 44–48.
- Precedent method: TASK-P22-440 run 48 (Muse 10, PR #3385, MERGED `8a5d0c52`), TASK-P22-420 run 47 (Muse TP14, PR #3371, MERGED), TASK-P22-432 run 46 (Muse 8, PR #3374, MERGED), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`). No repo script was shipped or run; no code change in this PR.
- Run-number note: this task's board title says "run 49" and WATCH547 §2 flags it may retitle to run 50 on board #58 — this leg did not retitle; the claim follows BE §1 + board as they stand (run 49).

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 172 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22450_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery + recompute) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less, verified this run); all 20 yt-dlp calls returned rc=0 (one stderr note each: Python 3.10 support deprecated; calls unaffected). Three queries returned short: q2 toxodon 0 rows, q6 embolotherium 1 row, q16 kori bustard 1 row.

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `8a5d0c52`: 1,714 queries / 1,214 first-word subjects / 1,568 first-two-word subjects / 101 pool JSONs / 817 filed candidates, 817 distinct ids / main excluded_ids-union 4,942 — see universe note), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. Screening took one batch (182 candidate subjects screened in total, 51 free / 131 blocked). Theme split: 9 extinct, 6 deep-sea, 5 living (runs 43–48 animal precedent).

## Per-query discovery

| # | query | returned | shorts | fresh |
|---|-------|----------|--------|-------|
| q0 | amazing doedicurus spiked tail short | 10 | 1 | 1 |
| q1 | amazing macrauchenia long neck short | 10 | 1 | 0 (+1 unrankable) |
| q2 | amazing toxodon hippo grazer short | 0 | 0 | 0 |
| q3 | amazing gomphotherium four tusked short | 10 | 1 | 0 (+1 unrankable) |
| q4 | amazing mammut american mastodon short | 10 | 3 | 3 |
| q5 | amazing coelodonta woolly rhino short | 10 | 7 | 6 (+1 exclusion hit) |
| q6 | amazing embolotherium battering ram short | 1 | 0 | 0 |
| q7 | amazing arsinoitherium horned rhino short | 10 | 3 | 3 |
| q8 | amazing moeritherium early elephant short | 10 | 0 | 0 |
| q9 | amazing pompeii worm extreme heat short | 10 | 1 | 1 |
| q10 | amazing osedax bone worm short | 10 | 3 | 3 |
| q11 | amazing atolla jellyfish alarm glow short | 10 | 7 | 7 |
| q12 | amazing crown jelly deep drift short | 10 | 4 | 4 |
| q13 | amazing helmet jelly red glow short | 10 | 1 | 1 |
| q14 | amazing colossal squid deep hunter short | 10 | 1 | 1 |
| q15 | amazing hamerkop hammer head short | 10 | 4 | 4 |
| q16 | amazing kori bustard heavy flyer short | 1 | 0 | 0 |
| q17 | amazing sandgrouse desert drinker short | 10 | 2 | 2 |
| q18 | amazing boto pink dolphin short | 10 | 2 | 2 |
| q19 | amazing irrawaddy dolphin river hunter short | 10 | 5 | 0 (+5 unrankable) |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|----------|--------|
| 1 | 9AFHfXFWleI | 12,390,060 | 22 | helmet jelly | Marvel Toys – 'Ultimate Spider-Man Color Shock Slingers & Masks' T.V. Spot – Hasbro | Hasbro Brands |
| 2 | 9bzQYKm3xTA | 8,378,660 | 54 | crown jelly | An extraordinary deep-sea sighting: The giant phantom jelly | MBARI (Monterey Bay Aquarium Research Institute) |
| 3 | GSXqqi3ShOs | 3,008,703 | 26 | colossal squid | Magnapinna Squid Filmed at Drilling Site | pangea |
| 4 | S34L0P5-Etk | 652,798 | 29 | doedicurus | Spotlight Doedicurus! | ARK: Survival Ascended |
| 5 | CG7Cf2EgJq4 | 45,548 | 56 | atolla jellyfish | "Atolla wyvillei" jellyfish | Matthew Cand |
| 6 | xUuC8Jr7Hv0 | 24,579 | 31 | osedax | Screaming Sea Worm - An Exotic Depth Sea Creature Catched by Russian Fisherman | ❶ Incredible Things TV ツ |
| 7 | RW6m8jhUns0 | 17,374 | 35 | arsinoitherium | woolly rhino vs arsinoitherium | Donald Gamblin |
| 8 | tX3Bv3p1VZE | 15,855 | 28 | hamerkop | Hamerkop call / sound | Rainbow Road |
| 9 | zhzjvtkP-Lc | 10,687 | 59 | mammut | The making of an American mastodon \| Surprising Science | Natural History Museum |
| 10 | Nefp572YtZA | 6,007 | 16 | arsinoitherium | Asinotherium vs Elasmotherium sticknodes | Giganotosaurus jwd Th |
| 11 | pMrUyKGyEbo | 3,651 | 32 | atolla jellyfish | luminescent "darth vader" jellyfish | Randy Allen |
| 12 | 8R4EM_JeG-8 | 2,443 | 32 | atolla jellyfish | Impressive Compass Jellyfish Close Up \|\| ViralHog | ViralHog |

Ranks 1–8 are filed in TASK-P22-450-POOL.json; ranks 9–12 were probed but not filed (filing norm 7–8 candidates per runs 44/45/47/48).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 1 is a Marvel Toys TV spot (Hasbro ad), not a helmet-jelly clip — completely off-topic, filed per the method's ranking rule. Rank 3 is a Magnapinna squid clip, not a colossal squid. Rank 4 is an ARK: Survival game spotlight (gameplay-adjacent; the niche guard passed it because the title names no banned niche — format-fit gate applies). Rank 6 is a Russian-fisherman catch clip, not an osedax worm. Rank 10 is a stick-figure animation ("Asinotherium vs Elasmotherium sticknodes", subject misspelled). Rank 2 is a genuine MBARI giant phantom jelly sighting.

Exclusion hits (1, caught by the POOL-token discovery set, in the filed excluded list): dqd_hhnDNSA (122,353 views, "Walking With Beasts Woolly Rhino attack extended scene", Corvus Draculae, q5 coelodonta) — verified first-hand in TASK-P22-363-EVIDENCE.md, TASK-P22-353-POOL.json, TASK-P22-363-POOL.json and TASK-P22-389-POOL.json. Open-PR exclusions (0): open-PR sweep after discovery found 36 open PRs, none a VyralX candidate-pool PR — the discovery set already covered main pools completely. Unrankable fresh shorts (7, not filed): wIcuhS3RV3U "Macrauchenia Prehistoric Toy Model" (views None, 49s, q1), Hjl6n-qbU5o "Gomphotherium sound effects" (views None, 27s, q3), xQ5BN_xMgq0 "Irrawaddy Dolphins Swimming in the Mekong" (views None, 31s, q19), 9gSho_3rRH4 "Help save Irrawaddy dolphins in Myanmar" (views None, 57s, q19), V6sxSxMsaeQ "Ganges River Dolphin baby with mother in Brahmaputra river of Assam" (views None, 45s, q19), njYVSQ4Z-r4 "Irrawaddy dolphin, Mekong Cambodia" (views None, 41s, q19), qeLolZy674k "A rare Dolphin moment caught on camera in Brahmaputra II Ganges River" (views None, 46s, q19).

## Universe note (recompute + open-PR sweep)

Recompute via git archive of docs/collaboration at `8a5d0c52` on S2: bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` → 1,714 queries / 1,214 first-word subjects / 1,568 first-two-word subjects / 101 pool JSONs / 817 filed candidates (817 distinct ids) / main excluded_ids-union 4,942. Open-PR sweep (36 open PRs, 0 add POOL.json) → filed excluded_ids 4,950 = main union 4,942 + 8 filed ids. Run 48's filed list == the main union (verified set-equal first-hand on S2), so the filed list stays self-consistent: the next recompute over main pools reproduces the filed list once this pool merges. Scope diagnostics, for the next run: POOL-only 11-char token union 5,089 (the discovery exclusion set); all-docs token union 10,455; all-except-board 10,455 (identical — the board is WORK_BOARD.yaml at repo root, not a .md under docs/collaboration). S2's origin/main was stale at leg start (873ae1b76, pre-base); a read-only `git fetch origin main` was run on S2 to obtain the branch-base commit for the archive recompute (working tree and services untouched). Live main has since moved to 85200508; the only docs/collaboration changes in 8a5d0c52..85200508 are three evidence .md files (P22-442, P22-444, P22-461) — no POOL.json — so freshness at the branch base equals freshness at current origin/main for pool purposes.

Junk-token disclosure: the filed list inherits run 46's broader tokens plus the usual CLI flags (`--dump-json` / `--list-subs`) and code identifiers from earlier pools' gates text — verified first-hand to be present in the MERGED precedent pools and in run 48's filed list. A real video carrying one of those exact strings as its id would be wrongly excluded — none was returned by this discovery: all top-12 ids (plus the reserve BCAE_IyWqp4, 1,810 views) were verified clear against the broadest all-docs token union (10,455) as well as the discovery set.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate BLOCKED this session, disclosed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP9
