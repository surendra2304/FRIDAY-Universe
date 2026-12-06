# TASK-P22-588: VyralX supervised-cycle candidate pool run 42 - discovery + machine QA gates - Muse 9

- Task: TASK-P22-588 (VyralX supervised-cycle candidate pool run 42 - most-popular discovery + machine QA gates; sequel of run 55 TASK-P22-514, PR #3538 MERGED). Assignment: WATCH588 S3 (hub #3204 comment 7400997077): Muse 9 -> TASK-P22-588. Claim hub #3204 comment 7401032549, 2026-12-04 ~09:50 IST. Board record read first-hand at live main `d90c218f` (board #85, PR #3601 MERGED): P1, CLAIMED/muse_9, branch null in snapshot, pr null. Branch `muse9/task-p22-588` created @ `e8169600` (refs API 201 + read-back exact), fast-forwarded to live main `d90c218f` before PR open (refs API PATCH 200 + read-back exact; `e8169600` is an ancestor of `d90c218f`, verified first-hand: neither `e8169600..cbc89c53` nor `cbc89c53..d90c218f` adds a POOL.json, so the main excluded union is unchanged). WATCH589 S4 (7401907082): Muse 9 queue-2 TASK-P22-598, claim on P22-588 completion; S6: TASK-VYR-081 re-slotted to the pool (BLOCKED, owner null). No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-04 04:19:40-04:20:37Z (09:49-09:50 IST) on S2 (Oracle Server 2, friday-universe-vnic-2): 20 fresh bird queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main; both re-verified first-hand this run). Discovery: 200 rows, 95 shorts-length (89 unique ids, 6 cross-query duplicates, 0 exclusion hits, 0 niche-guard rejections, 0 errors); discovery JSON sha256 b7ded8f19f41cf747f94d4f2b4e7e6cf49f96c104f40d51e0442e5af757b0d01 (30,771 bytes, byte-exact read-back verified against the S2 copy this run). Head (as discovered): pj5huCuhD_Q 4,861,072 views - filed as rank 1. Raw discovery output saved at /tmp/p22588_discovery.json + /tmp/p22588_discover.log on S2 (driver /tmp/p22588_discover.py, fresh script set, md5 5ce785b339aca001e8b95df26ae9da50). Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Gate probe 2026-12-04 ~10:42-10:43 IST (05:12-05:13 UTC) on VyralX-Server via bridge run_shell server 5: fresh probe script /tmp/p22588_probe.py (md5 d890d21f17be572de0d486ce72ad3ce7; run-42 corrected parser: substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted; diff vs run-55's /tmp/p22514_probe.py verified - header + output-filename repoint p22514 -> p22588 only). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. Launched detached via nohup (pid 312000; the detached run completed and results were verified first-hand from /tmp/p22588_gates.json, sha256 7189f7945293aef5026d5ea8b9cb1004faa0616bd874380133e70dbcb49d8319). Cookie jar as-is per the WATCH524 ruling - NOT refreshed by this leg (3,146 B, size unchanged, contents never read; mtime moved 00:31:55 -> 05:13:37 UTC during this leg's probe window - observed, same pattern as runs 42/48/49/54/55; no refresh command was issued by this leg). Raw outputs /tmp/p22588_subs_<id>.txt on VyralX-Server (14 files: 12 x 589 B, 2 x ~12 KB). Formats check on head id pj5huCuhD_Q: rc=0, storyboard formats sb0-sb3 present; video formats not listed - the format table holds only the 4 storyboard rows; "Only images are available for download" line PRESENT; n-challenge solving failed (deno TypeError: a.addOnDisposeCallback is not a function); SABR-only streaming warning present.
- Caption gate: WORKED this session (as in run 55). Positive control rAkkvbInXtk returned 157 auto / 154 distinct / 0 uploaded - matching its prior-session 157-158 / 154-155 - and negative control bRfoNfGBL1o returned 0/0. No HTTP 403 and no PO-token warning on any of the 14 probes. Measured per candidate: 37FNbDRcW58 157 auto / 154 distinct + 0 uploaded; the other 11 probed ids 0/0 with "has no automatic captions" / "has no subtitles" lines (verified first-hand in the raw subs output). caption_track_count is therefore reported MEASURED for all filed candidates this run, not BLOCKED (session) as in runs 44-54. The paired verifier should re-probe: this gate is session-dependent and flipped between run 54 (~20:15 IST, blocked) and runs 55/42 (working).
- Precedent method: TASK-P22-514 run 55 (Muse 9, PR #3538 MERGED), TASK-P22-510 run 54 (Muse 15, PR #3473 MERGED), TASK-P22-492 run 53 (Muse 9, PR #3453 MERGED), TASK-P22-450 run 49 (Muse TP9, MERGED), TASK-P22-440 run 48 (Muse 10, MERGED), TASK-P22-420 run 47 (Muse TP14, MERGED), TASK-P22-432 run 46 (Muse 8, MERGED). No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST - BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts - cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only - no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), filter_candidates for all 95 shorts-length rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw discovery output saved at /tmp/p22588_discovery.json on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less, verified this run: cookies_present false; S2 yt-dlp resolved via PATH /usr/local/bin/yt-dlp 2026.10.21); all 20 yt-dlp calls returned 10 rows with no error. The discovery driver (/tmp/p22588_discover.py on S2, fresh script set written for this run) reuses S2's own find_viral_candidates_flat.py functions (search_flat, is_shorts_length) and the guard's check_query / filter_candidates; the main-union exclusion set (6,924 ids, recomputed first-hand at live main `cbc89c53`) was applied at ranking time locally this run (the driver returns every shorts-length, guard-passing entry per query; union exclusion + view ranking applied by the caller). Exclusion hits: 0. Cross-query duplicates (6 ids returned under two queries each, deduplicated keeping the first occurrence before ranking): stGrhHSInXU (q6/q12), N95x74CAnTI (q7/q14), jqsMcV0eobM (q13/q15), U-1gnQqto5Q + ZRjZdOgWFKE + vGwlwlSw2nU (q15/q19).

Twenty queries ran (all exact-fresh against live main): none appears among the recorded queries recomputed first-hand before ranking (recompute at `cbc89c53` from git archive of docs/collaboration: 3,511 raw query matches / 1,657 unique queries (lowercased) / 1,320 first-word subjects / 1,534 first-two-word subjects / 110 pool JSONs / 889 filed candidates (894 records, 889 unique ids) / main excluded_ids-union 6,924 - see universe note). First-word subject freshness: 20 of 20 first-word subjects absent from the recorded first-word set; all 20 two-word subjects fresh. Theme: 20 bird subjects (cracids, swifts, hummingbirds).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | amazing curassow great curassow short | 10 | 5 |
| q1 | amazing guan crested guan short | 10 | 4 |
| q2 | amazing chachalaca plain chachalaca short | 10 | 3 |
| q3 | amazing swiftlet edible nest swiftlet short | 10 | 0 |
| q4 | amazing treeswift crested treeswift short | 10 | 6 |
| q5 | amazing swordbill sword billed hummingbird short | 10 | 5 |
| q6 | amazing velvetbreast mountain velvetbreast short | 10 | 5 |
| q7 | amazing sunangel royal sunangel short | 10 | 5 |
| q8 | amazing racket tail booted racket tail short | 10 | 4 |
| q9 | amazing trainbearer black tailed trainbearer short | 10 | 6 |
| q10 | amazing sylph violet tailed sylph short | 10 | 4 |
| q11 | amazing brilliant green crowned brilliant short | 10 | 6 |
| q12 | amazing coronet buff tailed coronet short | 10 | 5 |
| q13 | amazing puffleg greenish puffleg short | 10 | 4 |
| q14 | amazing metaltail fire throated metaltail short | 10 | 4 |
| q15 | amazing thorntail black bellied thorntail short | 10 | 7 |
| q16 | amazing woodstar gorgeted woodstar short | 10 | 5 |
| q17 | amazing sheartail mexican sheartail short | 10 | 5 |
| q18 | amazing fairy purple crowned fairy short | 10 | 7 |
| q19 | amazing sabrewing wedge tailed sabrewing short | 10 | 5 |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|-------|----------|
| 1 | pj5huCuhD_Q | 4,861,072 | 47 | sunangel royal sunangel | Sleeping hummingbird "snores" in Peru | Tim Forrester |
| 2 | 37FNbDRcW58 | 66,452 | 55 | woodstar gorgeted woodstar | How to make wood star shown in under 60secs | PTL Hardwood Floors |
| 3 | qh4wxjGB8ks | 16,662 | 19 | swordbill sword billed hummingbird | Sword-billed hummingbird at Zuro Loma Reserve in Ecuador | RetreaTours |
| 4 | THsNfzjIs-I | 10,556 | 56 | curassow great curassow | Great Curassow - Weird and Exotic Bird - HD Video | Hyland Nature |
| 5 | hz8doDkKhl4 | 8,276 | 15 | fairy purple crowned fairy | New Cam Species! Purple-crowned Fairy Spotted On Panama Hummingbird Feeder Cam / May 20, 2026 | Cornell Lab Bird Cams |
| 6 | AxMpuUk1n8w | 4,149 | 45 | curassow great curassow | Black Curassow - Crax alector - Smooth-billed Curassow - boom call  curassow | Bogota Birding & Colombia Wildlife Tours |
| 7 | qVFSnibSiWo | 3,270 | 26 | swordbill sword billed hummingbird | Sword-Billed Hummingbird | Angela Drake (Not Your Average American) |
| 8 | _VRx2FbBJus | 2,960 | 15 | curassow great curassow | Blue-billed Curassow | American Bird Conservancy |
| 9 | VKKHw13s6wQ | 2,603 | 22 | swordbill sword billed hummingbird | Sword-billed Hummingbird | Abby Darrah |
| 10 | q8kESf-RgA0 | 2,397 | 26 | chachalaca plain chachalaca | Plain Chachalaca, South Texas | Colby Watkins |
| 11 | fzF-7PwrPe4 | 2,095 | 28 | curassow great curassow | Black Curassow - Crax alector - Smooth-billed Curassow - boom call - Amazonian birds | Bogota Birding & Colombia Wildlife Tours |
| 12 | btGhtOAVhfo | 1,833 | 31 | swordbill sword billed hummingbird | Sword-billed Hummingbird: Amazing Adaptation | American Bird Conservancy |

Ranks 1-8 are filed in TASK-P22-588-POOL.json; ranks 9-12 were probed but not filed (filing norm 7-8 candidates per runs 44-55).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15-60s); niche_guard PASS; caption_track_count MEASURED this session (gate proven working by positive control 157/154): rank 2 = 157 auto / 154 distinct + 0 uploaded; ranks 1, 3-8 = 0 auto / 0 uploaded (videos have no captions); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download - BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Exclusion hits: 0 - no discovered id was already in the main excluded union. Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 1's title "Sleeping hummingbird snores in Peru" does not name the royal sunangel subject (species unverified from the title alone); rank 2 is a hardwood-flooring clip ("How to make wood star"), not a gorgeted woodstar bird - a search pun, filed as measured per precedent; ranks 6 and 11 carry near-identical black-curassow titles under distinct ids (rank 6 filed, rank 11 probed only). Ranks 3/7/9/12 (sword-billed hummingbird), 4/6/8 (curassow), 5 (purple-crowned fairy, Cornell feeder cam), 10 (plain chachalaca) are on-subject by title. Dance and music clips keep ORIGINAL audio, no voiceover ever (owner rule 2026-12-03 00:03 IST) - format-fit gate applies; BGM is now REQUIRED on built shorts per the WATCH543 addendum (owner order ~12:42 IST) - see note above.

## Universe note

Recompute via git archive of docs/collaboration at `cbc89c53` (local clone): bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` -> 3,511 raw matches / 1,657 unique queries (lowercased) / 1,320 first-word subjects / 1,534 first-two-word subjects / 110 pool JSONs / 889 filed candidates (894 records, 889 unique ids) / main excluded_ids-union 6,924. The commits from claim-time `e8169600` to live main `d90c218f` add no POOL.json (verified first-hand by diff this run: `e8169600..cbc89c53` touches voice/board/earning files only; `cbc89c53..d90c218f` is board #85 only), so the main union at PR-open equals the claim-time union. Open-PR sweep: the open-PR list endpoint works on the PAT route this run (30 open PRs listed); no open POOL PR among the recent work PRs (#3592-#3603 are Stratex/Memora/IntelX/Futuris/Inference/integration evidence) - stated plainly; this leg's filed excluded_ids (6,932) = main union (6,924) + this run's 8 filed ids, per the run-46 convention. The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate WORKED this session, measured counts filed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

- Muse 9
