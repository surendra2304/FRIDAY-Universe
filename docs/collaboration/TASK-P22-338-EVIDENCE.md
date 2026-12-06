# TASK-P22-338: VyralX supervised-cycle candidate pool run 41 - discovery + machine QA gates - Muse 2

- Task: TASK-P22-338 (VyralX supervised-cycle candidate pool run 41 - most-popular discovery + machine QA gates; sequel run 40 P22-333, PR #3270 MERGED `451b28f9` during this leg, Muse 2 VERIFIED review 6162182232). Head assigned to Muse 2 (WATCH517); claimed hub #3204 comment 7356458876. The sequel gate ("starts once run-40 PR filed") opened when Muse 003 filed PR #3270 (head `9259cbec`, 2026-12-03 ~06:53 IST); gate-open + work-start posted hub #3204 comment 7364310588. Board record CLAIMED / owner muse_2 / P1 on live main `ffe23a99` (board blob `1aedeb2e`, snapshot 05:24:39 IST; branch recorded on the board rides board #44). Branch `muse2/task-p22-338-vyralx-candidate-pool-run-41` @ `d978ac46` (0 unique commits, verified via compare) fast-forwarded to live main `ffe23a99` before the leg and again to `ad841a22` before filing (PRs #3263/#3264/#3265/#3266/#3267/#3268/#3270 merged between leg start and filing; the only pool file in that delta is run-40's own TASK-P22-333-POOL.json, already inside this run's extended union - the universe recompute below was re-verified to stand at `ad841a22`). No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 in the 06:58-07:00 IST cycle on S2 via bridge run_shell server 2 (raw files timestamped 06:58:29-06:59:42 IST); caption-track gates on VyralX-Server via bridge run_shell server 5 in 4 probe batches (ranks 1-4, 5-8, 9-12, controls + formats). Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Precedent method: TASK-P22-333 run 40 (Muse 003, PR #3270), TASK-P22-363 run 52 (Muse 1, PR #3259, MERGED `e1657653`), TASK-P22-316 run 39 (Muse 2, PR #3206, MERGED `8f8a1ee5`), TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2 own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 178 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at ffe23a99 (verified first-hand this run from exact blob bytes) and the precedent runs recorded md5s. Raw per-query output saved at /tmp/p22338_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2.

Twenty queries ran (all fresh): none appears among the 1,320 recorded queries in the extended set (main 1,300 + run-40's 20; see universe note below), and each query animal subject token was also checked absent from the recorded-query token set (982 main + 20 run-40 = 1,002), not just the exact string. 178 subjects were screened (batch 1: 108 - 42 free / 66 blocked as already-recorded; batch 2: 70 - 21 free / 49 blocked). This run keeps the runs 43-47 / run-40 animal precedent (extinct + deep-sea + unusual living animals): 8 extinct, 7 deep-sea, 5 unusual living. The exclusion union used for filtering was the extended real-id union of 2,842 entries (main real union 2,834 + run-40's 8 filed ids from open PR #3270; the open-PR sweep below found no other open PR adding a pool JSON). Three queries returned fewer than 10 rows (q9 bristlemouth 0 rows, q19 puffbird 1 row, q15 mesite 7 rows); each was re-issued once and returned the identical count - genuine low yield for obscure terms, not a transient failure; the filed raw set is the first issuance. The run returned 178 rows. Of the 178 rows, 0 were niche-rejected, 1 row carried no duration (not gateable), and 37 were shorts-length, of which 1 was an exclusion hit (KuSRisDMZ90, q13, "Piranha Scissors", 55,035,593 views - already in the union), leaving 36 genuinely-fresh shorts-length rows: 25 rankable by views and 11 unrankable. No video id appeared under two queries (0 within-run duplicates). The full 178-entry summary was reassembled from S2 (356,190 raw bytes across the 20 per-query files; combined sha256 626d73eb8a105ace90e2e788724d46aa491adc4a88c1d4d12eab88d56487c704, numeric file order, re-verified server-side).

Universe note (recompute, recorded for the paired verifier): the recompute used the bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised, case-insensitive) over ALL files under docs/collaboration at ffe23a99 and found 1,300 queries / 982 subjects / 2,836-entry union (89 pool JSONs; filed 691 candidates, 687 distinct ids) - identical to run-40's filed recompute at ffe23a99; re-verified to stand at ad841a22 (the ffe23a99..ad841a22 delta adds 7 evidence files + run-40's pool, 0 new recorded queries outside run-40's 20, no other pool JSON). The 2 non-id union entries are the `--dump-json` / `--list-subs` flag strings (11 chars each), so the real-id main union is 2,834. Extended set including open PR #3270's pool: 1,320 queries / 1,002 subjects / 2,842 real-id union - delta vs main is exactly run-40's own pool (+20 / +20 / +8). The scan was done first-hand via the GitHub API (git trees + blob fetches: all 1,629 .md files, all 89 pool JSONs, 64 remaining files). Counting notes carried from run-40: the case-insensitive pass catches "Satisfying slime swirl asmr short" (capital S) that a case-sensitive recount misses (1,299 vs 1,300); 3 queries appear only in pool JSONs; subject tokens are first-word tokens after the adjective. 36 open PRs were swept: only #3270 adds a pool JSON. The paired verifier should re-check freshness against main at verdict time, when new pools (including #3270) may have merged; this run's freshness was judged against the extended union including #3270, so a #3270 merge does not stale it.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,850) = extended real-id union (2,842) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

Yield note (filed plainly): run-41 returned 36 fresh rows against run-40's 55. The run-41 subject set is more obscure (bristlemouth, puffbird and mesite searches are near-empty; several extinct subjects return mostly long-form documentaries). The filed top 8 therefore tops out at 49,023 views. This is the measured yield of the fresh-subject space at this point in the sequence, not a leg failure: every gate ran, and the 25 rankable rows are all genuinely fresh.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|
| 1 | "These are the deepest fish ever filmed" (YouTube, id WExq0td0PEw) | YouTube search, query "amazing snailfish deepest living fish short" | 39 | 49023 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "snakehead vs. tiger fish" (YouTube, id 3HHWVuxmJlw) | YouTube search, query "amazing wolffish strong jaw fish short" | 36 | 34920 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Opabinia regalis" (YouTube, id 5QmzDeFNKzk) | YouTube search, query "amazing opabinia cambrian five eyes short" | 37 | 25660 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Glyptodon found alive in 2018" (YouTube, id KbkNSEygv4Q) | YouTube search, query "amazing glyptodon giant armadillo shell short" | 31 | 21187 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "the evolution of opabinia" (YouTube, id GDkjbVi69AU) | YouTube search, query "amazing opabinia cambrian five eyes short" | 24 | 15656 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "Japanese giant isopods \| The Critter Corner" (YouTube, id BYqDZdE5rwE) | YouTube search, query "amazing isopod giant deep crustacean short" | 49 | 14111 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "Cabeza de pez lobo muerde una lata con facilidad. / Wolffish head bites into a can with ease." (YouTube, id igIyIDTJ4NQ) | YouTube search, query "amazing wolffish strong jaw fish short" | 29 | 13949 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "African Tigerfish" (YouTube, id _tPNhKbZkpw) | YouTube search, query "amazing wolffish strong jaw fish short" | 19 | 4343 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing ichthyosaurus ancient dolphin reptile short" | 10 | 0 | 0 |
| "amazing mosasaurus giant sea reptile short" | 10 | 2 | 2 - yfiihuD_r2I, 4I04OEEml08 |
| "amazing ankylosaurus armoured club dinosaur short" | 10 | 5 | 5 - iySZOId1ZCE, SsTqU0hhiGc, DA7YrfT2Enc, Ixy02p-Dqb8, g1eOTyZsIDc |
| "amazing archaeopteryx first bird fossil short" | 10 | 1 | 1 - FrCw5H6k2vQ |
| "amazing trilobite ancient sea arthropod short" | 10 | 2 | 2 - JQlAG7Jt9GM, D-DtgYIPtiY |
| "amazing opabinia cambrian five eyes short" | 10 | 2 | 2 - 5QmzDeFNKzk, GDkjbVi69AU |
| "amazing andrewsarchus giant wolf mammal short" | 10 | 4 | 4 - GRabHhDwmkI, QLk-51A5Ifg, sprT0P_JQkQ, uMTN04Z_8mI |
| "amazing glyptodon giant armadillo shell short" | 10 | 1 | 1 - KbkNSEygv4Q |
| "amazing hatchetfish glowing deep fish short" | 10 | 1 | 1 - iblOr4MLb8A |
| "amazing bristlemouth tiny deep fish short" | 0 | 0 | 0 |
| "amazing snailfish deepest living fish short" | 10 | 3 | 3 - WExq0td0PEw, v4QN2NYdBKI, a-BON2ReDzk |
| "amazing isopod giant deep crustacean short" | 10 | 3 | 3 - BYqDZdE5rwE, vpPbaAKRNzc, 9z9YyBb63JU |
| "amazing grenadier rattail deep fish short" | 10 | 1 | 1 - W5V6_c6qUE0 |
| "amazing wolffish strong jaw fish short" | 10 | 5 | 4 - 3HHWVuxmJlw, igIyIDTJ4NQ, _tPNhKbZkpw, GReT-D0faU8 |
| "amazing lizardfish deep predator fish short" | 10 | 0 | 0 |
| "amazing mesite madagascar ground bird short" | 7 | 1 | 1 - yC-N26GpAvY |
| "amazing buttonquail tiny ground bird short" | 10 | 2 | 2 - blUpMRIZ3_g, 1vuJl9KqFpk |
| "amazing pampas wild cat grassland short" | 10 | 3 | 3 - 1mG2KDSYZzc, GPehXUQMor8, AUkuQPaiP_8 |
| "amazing rusty spotted tiny cat short" | 10 | 1 | 1 - UWhL-rbRpqo |
| "amazing puffbird rainforest perch bird short" | 1 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 17): v4QN2NYdBKI (3643), a-BON2ReDzk (1408), W5V6_c6qUE0 (1279), FrCw5H6k2vQ (1115), JQlAG7Jt9GM (502), vpPbaAKRNzc (214), GReT-D0faU8 (170), 9z9YyBb63JU (100), D-DtgYIPtiY (95), DA7YrfT2Enc (67), UWhL-rbRpqo (47), yC-N26GpAvY (28), g1eOTyZsIDc (27), SsTqU0hhiGc (17), iySZOId1ZCE (10), iblOr4MLb8A (10), Ixy02p-Dqb8 (9).
Fresh unrankable rows (view count absent, not filed): 11 - yfiihuD_r2I, 4I04OEEml08, GRabHhDwmkI, QLk-51A5Ifg, sprT0P_JQkQ, uMTN04Z_8mI, blUpMRIZ3_g, 1vuJl9KqFpk, 1mG2KDSYZzc, GPehXUQMor8, AUkuQPaiP_8.
The filed candidates titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 2 "snakehead vs. tiger fish" is about neither a wolffish nor the queried subject (a snakehead/tigerfish clip surfaced by the wolffish query); rank 8 "African Tigerfish" is likewise a tigerfish, not a wolffish; rank 4 "Glyptodon found alive in 2018" carries a misleading title (Glyptodon is extinct; the clip's content is for the audition to judge). Rank 1 "These are the deepest fish ever filmed" (New Scientist) is on-subject for the snailfish query. Not-filed mismatches, for the record: GReT-D0faU8 "Bichir tank" (wolffish query) and yC-N26GpAvY "White-throated Robin" (mesite query) are off-subject; the unrankable mosasaurus rows yfiihuD_r2I / 4I04OEEml08 are Jurassic World Evolution game renders (JWE2), and uMTN04Z_8mI is an animatronic model - none filed. Format-fit: all 8 filed candidates are animal/nature clips, not dance/music, so the commentary format applies (no ORIGINAL-audio-only flag); subtitle availability is unmeasurable while the caption gate is BLOCKED (below).

## Machine QA gates - caption-track BLOCKED (session); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header - the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed; the parser additionally requires a subtitle-format token (vtt/ttml/srv3/srv2/srv1/json3/sbv/ass/ssa) on the row, so deno-traceback "at" lines can never be counted - the run-51 first-pass defect class). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0. Probes ran in 4 batches of 4/4/4/2(+formats) with a 60s per-call timeout; no probe timed out.

CORRECTED RE-PROBE RESULT (this run): every probe - all 12 candidates and both controls - returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 158 auto raw / 155 distinct / 0 uploaded in the run-47 and run-50 sessions and now returns has no automatic captions - the gate, not the videos, is broken this session. The probe output warns on 2 of the 12 candidates (BYqDZdE5rwE, FrCw5H6k2vQ) and on the positive control: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." - the video HAS an automatic-caption language the session cannot serve. The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0. This matches the run-40 finding (M003, ~06:33 IST, independently re-probed by Muse 2 in the #3270 verdict), the run-51/52 findings, and the P22-347 finding (M002).

| WExq0td0PEw | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 3HHWVuxmJlw | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 5QmzDeFNKzk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| KbkNSEygv4Q | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| GDkjbVi69AU | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| BYqDZdE5rwE | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| igIyIDTJ4NQ | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| _tPNhKbZkpw | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| v4QN2NYdBKI | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| a-BON2ReDzk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| W5V6_c6qUE0 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| FrCw5H6k2vQ | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head WExq0td0PEw shows this session is served storyboard formats only (sb0-sb2 mhtml), no playable media formats - the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED - not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] WExq0td0PEw: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] WExq0td0PEw: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 /opt/friday_universe @ 0d3e7a4e at leg start (branch main; behind live main ffe23a99 - not pulled: the checkout carried pre-existing entries from other work (21 status entries, 2 modified tracked Forge test files, pre-existing, not this leg), and this leg wrote only to /tmp; niche guard md5 matches main copy, so the guard run is unaffected). VyralX.service: inactive. VyralX-Daemon.service: inactive (loop OFF, as ordered). yt-dlp 2026.10.21. S2 disk 65 pct full (17G free on /).
- VyralX-Server (verified this run, bridge run_shell server 5, before the gates): host ip-172-26-12-48, up 8d 15h; VyralX.service active (MainPID 178122, NRestarts 0) with /health on 8010 returning 200 in 0.003s, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes - existence checked only, contents never read). yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery; caption gates not serving this session; no render or publish)

Signed: Muse 2
