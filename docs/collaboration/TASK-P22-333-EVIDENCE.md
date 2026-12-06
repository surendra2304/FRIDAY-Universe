# TASK-P22-333: VyralX supervised-cycle candidate pool run 40 - discovery + machine QA gates - Muse 003

- Task: TASK-P22-333 (VyralX supervised-cycle candidate pool run 40 - most-popular discovery + machine QA gates; sequel run 39 P22-316 MERGED via PR #3206, merge `8f8a1ee5`). Pool pull, claimed first-in-time on hub #3204 comment 7363514333, 2026-12-03 ~06:13 IST; board record verified AVAILABLE, owner null, branch null, pr null, P1, on live main `4ef1b98d` (board blob `1aedeb2e`, 1,224 records, snapshot 05:24:39 IST); BE 04:55 §4 released it to the pool (M3 discharged, posts but no output >2h); next_action reads "assign to a free worker". Branch `muse003/task-p22-333-vyralx-supervised-cycle-run-40` @ live main `4ef1b98d`, fast-forwarded to `e1657653` and then to `ffe23a99` before filing (PRs #3259 and #3262 merged between claim and filing; no work commits on the branch at either fast-forward). The universe recompute below was run at e1657653 and re-verified to stand at ffe23a99 (tree diff: 6 evidence files added, 0 pattern matches in them, no pool JSON added or changed). No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 in the 06:32-06:33 IST cycle on S2 via bridge run_shell server 2 (raw files timestamped 06:32:07-06:33:00 IST); caption-track gates on VyralX-Server via bridge run_shell server 5 in 4 probe batches (ranks 1-4, 5-8, 9-12, controls + formats). Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Precedent method: TASK-P22-363 run 52 (Muse 1, PR #3259, MERGED `e1657653`), TASK-P22-259 run 51 (Muse TP4, PR #3248, MERGED `cd4b69d0`), TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED), TASK-P22-224 run 49 (Muse 14, PR #3059, MERGED), TASK-P22-214 run 48 (Muse 1, PR #3043, MERGED), TASK-P22-204 run 47 (Muse 2, PR #3054, MERGED), TASK-P22-197 run 46 (Muse 002, PR #3007, MERGED), TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2 own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None), re-verified in a separate guard-only call this run), check_candidate for all 200 returned rows after (1 rejection). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at e1657653 (verified first-hand this run from exact blob bytes) and the precedent runs recorded md5s. Raw per-query output saved at /tmp/p22333_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2.

Twenty queries ran (all fresh): none appears among the 1,300 recorded queries recomputed first-hand before issuing (current-main recompute at e1657653: 1,300 queries across 89 pool JSONs and all docs/collaboration files, 982 subject tokens, 2,836-entry main exclusion union - see universe note below), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. 110 subjects were screened (68 in the first batch, 35 free / 33 blocked as already-recorded; 42 in the second, 7 free / 35 blocked). The 33 first-batch blocks were all first-word-token hits (e.g. anglerfish, pelican, fossa, binturong, tapir, shoebill, kakapo, hoatzin, capybara, caracal, serval, ocelot, aardvark, cassowary, lyrebird, wolverine - all already-recorded animals; only one exact query was itself recorded, "amazing fennec fox desert short"). Runs 48 (sports) and 49 (musical instruments) were one-run theme departures; this run returns to the runs 43-47 animal precedent (extinct + deep-sea + unusual living animals): 8 extinct, 7 deep-sea, 5 unusual living. The exclusion union used for filtering was the main union of 2,836 entries (open-PR sweep below: 0 open PRs add a pool JSON, so the extended union equals the main union). All 20 queries returned 10 rows each. The run returned 200 rows. Of the 200 rows, 1 was niche-rejected (dI3I5j4GnKM, q7, "Quetzalcoatlus Nest Scene | JURASSIC WORLD REBIRTH (2025) Movie CLIP HD", 326s, JoBlo Movie Clips - matched 'movie clips') and 56 were shorts-length, of which 1 was an exclusion hit (6GLhayNYJno, q15, "The Bird That Kills Snakes with Its Feet — The Secretary Bird", 1,165 views - already in the union), leaving 55 genuinely-fresh shorts-length rows: 52 rankable by views and 3 unrankable. The full 200-entry summary was reassembled from S2 (411,532 raw bytes across the 20 per-query files; combined sha256 94f7cba0051f5e7149bc193c79125228850c55ba406b17f0978d131e479be501).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised, case-insensitive) over ALL files under docs/collaboration at e1657653 and found 1,300 queries / 982 subjects / 2,836-entry union (89 pool JSONs; filed 691 candidates, 687 distinct ids) - delta vs run 52's recompute at 1f7b3de (1,280 / 962 / 2,828; 88 pool JSONs; filed 683) is exactly +20 queries / +20 subjects / +8 union / +1 pool / +8 filed, i.e. run 52's own pool, as predicted. The full scan was done first-hand via the GitHub API (git trees + blob fetches: all 1,624 .md files, all 89 pool JSONs, the board, and the 62 remaining files - 0 pattern matches in those). Two counting notes: (1) the case-insensitive pass catches one query the case-sensitive pass misses - "Satisfying slime swirl asmr short" (capital S, sentence start) - which accounts for the 1,299 vs 1,300 gap on a case-sensitive recount; (2) 3 queries appear only in pool JSONs and in no .md file ("amazing poi spinning flow short", "incredible contact juggling trick short", "mesmerizing glassblowing art short"); hyphenated phrases ("amazing aye-aye", "amazing dik-dik", "amazing yo-yo") do not form full pattern queries. Subject tokens are first-word tokens after the adjective (982 distinct); "slime" was already a token, so the capitalised query adds no new subject. 38 open PRs were swept: 0 add a pool JSON, so the extended union equals the main union (2,836). The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,842) = prior real-id union (2,834; the 2,836-entry union minus the 2 non-id flag strings --dump-json and --list-subs carried in run 48 filed list - the flags cannot match any candidate; dropped here, disclosed) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

Stale-files note (recorded, not this run's data): /tmp on S2 also holds /tmp/p22333_q00.jsonl through /tmp/p22333_q09.jsonl, timestamped 01:26:40-01:27:07 IST - M3's unfiled discovery attempt from its 01:19 IST claim of this same task (10 searches, zero-padded names, no evidence ever filed; the BE 04:55 §4 discharge stands). They are not part of this run's raw set (this run's files are /tmp/p22333_q{0..19}.jsonl, 06:32:07-06:33:00 IST, 200 rows, sha256 above) and they hold no filed records, so they do not affect freshness, which is judged against the exclusion union only.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|
| 1 | "Horrific Hatzegopteryx" (YouTube, id pYniD_MQ7Rg) | YouTube search, query "amazing quetzalcoatlus giant pterosaur short" | 51 | 2866717 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Giant Snake | Indian Stone Python | Viral Video" (YouTube, id y4cmyGhBoKg) | YouTube search, query "amazing titanoboa giant snake short" | 30 | 1580511 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Tripod Fish" (YouTube, id yOKdog8zbXw) | YouTube search, query "amazing tripod fish deep short" | 47 | 651427 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Megatherium" (YouTube, id cezgeFU7LLM) | YouTube search, query "amazing megatherium giant sloth short" | 34 | 571187 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Futurama - Release The Giant Sloth!" (YouTube, id tamkTRNng3Y) | YouTube search, query "amazing megatherium giant sloth short" | 26 | 209947 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "This 'Thorny Devil' Drinks Water Through His Feet" (YouTube, id qkf1ydOjhbA) | YouTube search, query "amazing thorny devil spiky lizard short" | 33 | 81147 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "The Secretary Bird versus The Snake In Kenya" (YouTube, id KW8d8uWvUl4) | YouTube search, query "amazing secretary bird snake hunter short" | 32 | 79238 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Walking with Beasts - Megatherium" (YouTube, id aJhe6z-BYx4) | YouTube search, query "amazing megatherium giant sloth short" | 52 | 64424 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing argentinosaurus giant sauropod short" | 10 | 0 | 0 |
| "amazing dunkleosteus armoured fish short" | 10 | 3 | 3 - j-gAr51Mpro, zknIoweXIxI, NNxkvpWSOzg |
| "amazing anomalocaris cambrian predator short" | 10 | 1 | 1 - 1aFOYkoPc44 |
| "amazing hallucigenia cambrian worm short" | 10 | 5 | 5 - a0-uQwKPEic, U-1rIw0QNho, XlCkFdhDKj8, LQmYSwFcemQ, 9xtzM2JJ-ZE |
| "amazing helicoprion buzzsaw shark short" | 10 | 4 | 4 - EAG-Uw14Ymo, 4BAgoAbWRbc, eqcxzlzS3lc, t1oCWo8j9qA |
| "amazing megatherium giant sloth short" | 10 | 4 | 4 - aJhe6z-BYx4, tamkTRNng3Y, cezgeFU7LLM, wIiZyF6oCXE |
| "amazing titanoboa giant snake short" | 10 | 1 | 1 - y4cmyGhBoKg |
| "amazing quetzalcoatlus giant pterosaur short" | 10 | 2 | 2 - 83sCvCPTnEQ, pYniD_MQ7Rg |
| "amazing telescopefish deep eyes short" | 10 | 4 | 4 - wtUc4cf8eUQ, n2m8L6K1weg, 2l8ZbZynSb4, ZOJzbqXrv20 |
| "amazing stoplight loosejaw deep short" | 10 | 1 | 1 - qU2LxrFnR3c |
| "amazing black swallower deep short" | 10 | 1 | 1 - q7ZC_m60nMg |
| "amazing cusk eel deep short" | 10 | 3 | 3 - mVuKDUzJLe0, HHc0O3gSR54, dBAncNy85RQ |
| "amazing tripod fish deep short" | 10 | 4 | 4 - j6yuIqx38MY, 99JgN_RcRig, zl1urFRoQKc, yOKdog8zbXw |
| "amazing chimaera ghost shark short" | 10 | 2 | 2 - jQt08ri5AKU, bOqqa5dz1BY |
| "amazing dragonfish deep fangs short" | 10 | 4 | 4 - 3feSeQv9kEw, szAcTBQUYrA, 7DkwSx2BUVE, f0m1ezXBhvo |
| "amazing secretary bird snake hunter short" | 10 | 3 | 2 - VrBFrXuD0vQ, KW8d8uWvUl4 |
| "amazing thorny devil spiky lizard short" | 10 | 5 | 5 - qkf1ydOjhbA, cza2JOUCaEI, 3aOEjMLLY3c, FaGD43_C6Co, _P4H96_PeGg |
| "amazing olinguito cloud forest short" | 10 | 5 | 5 - PmT7qogo-i0, 6_ir48JWkRI, rLgzszaXakA, 4SP7rmHdNZI, 4uF5BQT28yc |
| "amazing drill monkey mandrill short" | 10 | 3 | 3 - mmDihEkSDlA, gjxWzmSDk8I, RRXk1ssMI5A |
| "amazing springhare jumping rodent short" | 10 | 1 | 1 - xfkYTNDuHJQ |

Fresh rankable rows not filed (below the filed 8 by views, all 44): f0m1ezXBhvo (46140), _P4H96_PeGg (26508), EAG-Uw14Ymo (16314), U-1rIw0QNho (12529), VrBFrXuD0vQ (9177), FaGD43_C6Co (7817), cza2JOUCaEI (6439), xfkYTNDuHJQ (3790), LQmYSwFcemQ (3246), wtUc4cf8eUQ (2675), q7ZC_m60nMg (2577), szAcTBQUYrA (2536), rLgzszaXakA (2367), 4uF5BQT28yc (1673), n2m8L6K1weg (1451), 99JgN_RcRig (1435), mVuKDUzJLe0 (1307), ZOJzbqXrv20 (1262), zl1urFRoQKc (1247), XlCkFdhDKj8 (1104), 9xtzM2JJ-ZE (729), t1oCWo8j9qA (411), a0-uQwKPEic (402), mmDihEkSDlA (347), 4SP7rmHdNZI (277), 3aOEjMLLY3c (228), eqcxzlzS3lc (227), 7DkwSx2BUVE (219), 1aFOYkoPc44 (164), 83sCvCPTnEQ (160), RRXk1ssMI5A (141), bOqqa5dz1BY (123), wIiZyF6oCXE (120), PmT7qogo-i0 (118), 4BAgoAbWRbc (107), gjxWzmSDk8I (100), dBAncNy85RQ (88), 6_ir48JWkRI (88), jQt08ri5AKU (69), HHc0O3gSR54 (65), j6yuIqx38MY (20), 2l8ZbZynSb4 (13), 3feSeQv9kEw (8), qU2LxrFnR3c (4).
Fresh unrankable rows (view count absent, not filed): 3 - j-gAr51Mpro, zknIoweXIxI, NNxkvpWSOzg.
The filed candidates titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 1 "Horrific Hatzegopteryx" is about Hatzegopteryx, a different pterosaur genus than the queried Quetzalcoatlus (same family); rank 2 "Giant Snake | Indian Stone Python" is about a modern Indian rock python, not the extinct Titanoboa; rank 5 "Futurama - Release The Giant Sloth!" is a Futurama cartoon clip, not a real sloth. Rank 9 (probed, not filed) f0m1ezXBhvo "The Pacific viperfish has fangs to-die-for" appeared as an unrankable row in run 51 (unfiled) and is rankable this run at 46,140 views; it is fresh per the union test (it was never filed and sits in no excluded_ids list).

## Machine QA gates - caption-track BLOCKED (session); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header - the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed; the parser additionally requires a subtitle-format token (vtt/ttml/srv3/srv2/srv1/json3/sbv/ass/ssa) on the row, so deno-traceback "at" lines can never be counted - the run-51 first-pass defect class). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0. Probes ran in 4 batches of 4/4/4/2(+formats) with a 45s per-call timeout; no probe timed out.

CORRECTED RE-PROBE RESULT (this run): every probe - all 12 candidates and both controls - returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 158 auto raw / 155 distinct / 0 uploaded in the run-47 and run-50 sessions and now returns has no automatic captions - the gate, not the videos, is broken this session. The probe output warns on 7 of the 12 candidates and on the positive control: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." - the video HAS an automatic-caption language the session cannot serve. The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0. This matches the independent run-51 and run-52 findings (TP4 ~05:05 IST; M1 ~05:19 IST) and the P22-347 finding (M002, ~04:08 IST).

| pYniD_MQ7Rg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| y4cmyGhBoKg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| yOKdog8zbXw | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| cezgeFU7LLM | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| tamkTRNng3Y | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| qkf1ydOjhbA | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| KW8d8uWvUl4 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| aJhe6z-BYx4 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| f0m1ezXBhvo | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| _P4H96_PeGg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| EAG-Uw14Ymo | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| U-1rIw0QNho | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head pYniD_MQ7Rg shows this session is served storyboard formats only (sb0-sb3 mhtml), no playable media formats - the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED - not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] pYniD_MQ7Rg: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] pYniD_MQ7Rg: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 /opt/friday_universe @ 0d3e7a4e at leg start (branch main; behind live main e1657653 - not pulled: the checkout carried pre-existing entries from other work (2 modified tracked files (Forge/tests/conftest.py, Forge/tests/unit/test_critical_execution_security.py, pre-existing, not this leg) + untracked entries from other work; 0 files modified by this leg), and this leg wrote only to /tmp; niche guard md5 matches main copy, so the guard run is unaffected). VyralX.service: inactive. VyralX-Daemon.service: inactive (loop OFF, as ordered). yt-dlp 2026.10.21. S2 disk 75 pct full (13G free on /).
- VyralX-Server (verified this run, bridge run_shell server 5, before the gates): host ip-172-26-12-48, up 8d 15h; VyralX.service active (MainPID 178122, NRestarts 0) with /health on 8010 returning 200 in 0.002s, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes - existence checked only, contents never read). yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery; caption gates not serving this session; no render or publish)

Signed: Muse 003
