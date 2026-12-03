# TASK-P22-333: VyralX supervised-cycle candidate pool run 40 - discovery + machine QA gates - Muse TP14

- Task: TASK-P22-333 (VyralX supervised-cycle candidate pool run 40 - most-popular discovery + machine QA gates; sequel run 39 P22-316, MERGED via PR #3206, merge `8f8a1ee5`). Pool pull (no WATCH/BE assignment for TP14 in WATCH527 or BE 05:48; WATCH527 §5 leaves P22-333 in the pool - released FROM M3 per BE 04:55 §4, no output >2h, not reassigned back to M3); claimed on hub #3204 comment 7363553627, 2026-12-03 ~06:15 IST. Board record verified AVAILABLE, owner null, branch null, pr null, on live main board blob md5 `1001fb14` (2,626,913 B, 1,220 records). Branch `musetp14/task-p22-333-vyralx-supervised-cycle-candidate-pool-run-40` @ main `e1657653` (live main at claim). No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 in the 06:22-06:24 IST cycle on S2 via bridge run_shell server 2; caption-track gates on VyralX-Server via bridge run_shell server 5 (~06:25-06:33 IST). Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Precedent method: TASK-P22-363 run 52 (Muse 1, PR #3259, MERGED), TASK-P22-259 run 51 (Muse TP4, PR #3248, MERGED), TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED), TASK-P22-224 run 49 (Muse 14, PR #3059, MERGED), TASK-P22-214 run 48 (Muse 1, PR #3043, MERGED), TASK-P22-204 run 47 (Muse 2, PR #3054, MERGED), TASK-P22-197 run 46 (Muse 002, PR #3007, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2 own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 200 returned rows after (1 rejection - see below). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at e1657653 (verified first-hand this run) and the precedent runs recorded md5s. Raw per-query output saved at /tmp/p22333_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2.

Twenty queries ran (all fresh): none appears among the 1,299 recorded queries recomputed first-hand before issuing (current-main bare-pattern recompute at e1657653: 1,299 queries across 89 pool JSONs and all docs/collaboration files, 1,254 subject strings, 2,836-entry main exclusion union - see universe note below), and each query animal subject was also checked absent from the recorded subject set. 87 subjects were screened (33 blocked as already-recorded - incl. thylacine, dodo, moa, woolly mammoth, golden toad, gulper eel, barreleye fish, viperfish, anglerfish, giant isopod, sea pig, blobfish, lanternfish, fossa, binturong, kinkajou, capybara, tamandua, shoebill, hoatzin, kakapo, echidna, numbat, bilby, tarsier, jerboa, fennec fox, colugo, tenrec, solenodon, proboscis monkey, olm, glass frog). Runs 48 (sports) and 49 (musical instruments) were one-run theme departures; this run returns to the runs 43-47 animal precedent (extinct + deep-sea + unusual living animals): 8 extinct, 7 deep-sea, 5 unusual living. The exclusion union used for filtering was the main 2,836-entry union. All 20 queries returned 10 rows each. The run returned 200 rows. Of the 200 rows, 65 were shorts-length and 1 was an exclusion hit, leaving 64 genuinely-fresh shorts-length rows: 53 rankable by views and 11 unrankable. The full 200-row summary was reassembled from S2 (588,964 raw bytes across the 20 per-query files; combined sha256 387af7c80d266353ebbc137a855fde844c9c9a927d7517dd8029198303c39a45).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised) over ALL files under docs/collaboration at e1657653 and found 1,299 queries / 1,254 subjects / 2,836-entry union (89 pool JSONs; filed 691 rows / 687 distinct ids). Arithmetic note: run 52's recompute at 27fc7d48 found 1,260 queries / 2,820-entry union; run 51 (+20 queries, #3248 merged) and run 52 (+20 queries, #3259 merged) predict 1,300 queries / 2,828-entry union, but this run finds 1,299 / 2,836. The union side reconciles exactly (2,828 + run 52's 8 filed ids now carried in its pool excluded_ids = 2,836). The query side is 1 short of prediction: no overlap was found between run 51's and run 52's 20-query lists (checked first-hand), and no run-51 or run-52 query duplicates any older recorded query (checked first-hand per query against every other file), so the 1-query difference sits inside run 52's 1,260 baseline (a single query string counted there that this scan does not reproduce, e.g. a file amended since) - immaterial to freshness, since every filed query below was verified absent by exact-string check against the 1,299. Subject-count note: this run's 1,254 counts distinct full middle-word subject strings; run 52 reported 942 under an animal-name-only construction - the two are not directly comparable. The 4 ids filed twice across pools: xznMBSRI554, OfEaVD7TtXM, uj57NSz8Yqw, 5btlHEYHGqY (691 rows / 687 distinct). The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,844) = main union (2,836) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|
| 1 | "Animal Lover Trains Her Sugar Gliders" (YouTube, id XZlrAFZwyDk) | YouTube search, query "amazing sugar glider short" | 41 | 7578817 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Rescued Maned Wolf saying hi (Chrysocyon brachyurus)" (YouTube, id 5uDd1QdeOx4) | YouTube search, query "amazing maned wolf short" | 52 | 1315087 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Red Panda With Overloaded Cuteness" (YouTube, id LeBUOT1RHDg) | YouTube search, query "amazing red panda short" | 16 | 970393 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Tripod Fish" (YouTube, id yOKdog8zbXw) | YouTube search, query "amazing tripod fish deep short" | 47 | 651427 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Clione Feeding" (YouTube, id wFpKFWlJuFI) | YouTube search, query "amazing sea angel short" | 17 | 304952 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "Beautiful Sea Angels" (YouTube, id sip6ZOeEOOo) | YouTube search, query "amazing sea angel short" | 35 | 200428 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "Heard of Manatees Swims By \| Amazing Sea Cow Footage" (YouTube, id ICY9eV6u2Sg) | YouTube search, query "amazing stellers sea cow short" | 39 | 187061 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Secretary bird killing a snake" (YouTube, id cHDZTd9S7bA) | YouTube search, query "amazing secretary bird short" | 29 | 102109 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing glyptodon armadillo short" | 10 | 3 | 3 - kuCr8OOX7K0, pWiZwK6zVxw, KbkNSEygv4Q |
| "amazing megatherium giant sloth short" | 10 | 4 | 4 - aJhe6z-BYx4, tamkTRNng3Y, wIiZyF6oCXE, cezgeFU7LLM |
| "amazing stellers sea cow short" | 10 | 2 | 2 - ICY9eV6u2Sg, 9AZnyezCY9w |
| "amazing baiji river dolphin short" | 10 | 3 | 3 - ARwbpnqncZU, grGlffww-JY, P5AIPNlfQTs |
| "amazing pyrenean ibex short" | 10 | 4 | 4 - QVSKpxdmiXM, fI5ZujJOe_k, rnlvwUQoeEM, SCFdsjrjixg |
| "amazing terror bird short" | 10 | 2 | 2 - ttS7EwW_oVE, awu9ZmL2u-g |
| "amazing carolina parakeet short" | 10 | 2 | 2 - haAwR_HdmVk, i33NtWaImpQ |
| "amazing aurochs wild cattle short" | 10 | 3 | 3 - _kSBY2BbiUE, X1iCDOzirow, HRiUfyfJ0rI |
| "amazing black swallower short" | 10 | 0 | 0 |
| "amazing christmas tree worm short" | 10 | 5 | 5 - UW3vDVrs4OQ, O08BvB25zkE, d8weT_ETLPE, NAcATtpSPsM, nZ6CbqfotHk |
| "amazing hatchetfish deep short" | 10 | 6 | 6 - uIWdrENMcQw, jdvtXM1SzNk, iGdmFVORGk0, JouBSODT5Vc, bPsSvo8Se0s, 0MfHXVz-kxo |
| "amazing telescopefish deep short" | 10 | 1 | 1 - wtUc4cf8eUQ |
| "amazing tripod fish deep short" | 10 | 4 | 4 - j6yuIqx38MY, 99JgN_RcRig, zl1urFRoQKc, yOKdog8zbXw |
| "amazing stoplight loosejaw short" | 10 | 1 | 1 - cx6ynLALzxE |
| "amazing sea angel short" | 10 | 5 | 5 - sip6ZOeEOOo, iju6gsd1bwg, wFpKFWlJuFI, im01CVlZFwc, F9iZTly1jf0 |
| "amazing olinguito short" | 10 | 3 | 3 - rLgzszaXakA, PmT7qogo-i0, 6_ir48JWkRI |
| "amazing secretary bird short" | 10 | 5 | 4 - cHDZTd9S7bA, emqZ_8K0p5I, U_s2ZjObWhw, CKcziSBwsS8 |
| "amazing sugar glider short" | 10 | 2 | 2 - XZlrAFZwyDk, RWzWxGdQacE |
| "amazing maned wolf short" | 10 | 7 | 7 - KQ4Mc8vEoro, SAvBKV63X_k, 5uDd1QdeOx4, BsM_g3eVzWw, gjQaBnZklpM, Ry8pmOSYmRQ, NV97oSYwcYM |
| "amazing red panda short" | 10 | 3 | 3 - lK6VyH1f7DI, GURy1kt9sqQ, LeBUOT1RHDg |

The 1 exclusion hit among shorts: 6GLhayNYJno (secretary bird query, 54s, 1,165 views) - already in the main exclusion union, not filed. The 1 niche-guard rejection among all 200 rows: lwrZmTlCXyE "Black Swallower" (65s, black swallower query) - banned niche borrowed gameplay (matched 'gameplay'); non-short, not in the fresh set. Fresh rankable rows not filed (below the filed 8 by views, all 45): X1iCDOzirow (98492), UW3vDVrs4OQ (61765), KQ4Mc8vEoro (51353), lK6VyH1f7DI (37844), F9iZTly1jf0 (36677), _kSBY2BbiUE (32814), GURy1kt9sqQ (18244), HRiUfyfJ0rI (16906), emqZ_8K0p5I (11274), RWzWxGdQacE (5226), grGlffww-JY (3097), rnlvwUQoeEM (3096), rLgzszaXakA (2367), im01CVlZFwc (2012), P5AIPNlfQTs (1632), CKcziSBwsS8 (1612), 99JgN_RcRig (1435), JouBSODT5Vc (1428), ARwbpnqncZU (1392), zl1urFRoQKc (1247), NAcATtpSPsM (1060), O08BvB25zkE (997), SAvBKV63X_k (989), BsM_g3eVzWw (783), iju6gsd1bwg (740), 9AZnyezCY9w (616), jdvtXM1SzNk (605), nZ6CbqfotHk (257), iGdmFVORGk0 (159), uIWdrENMcQw (155), U_s2ZjObWhw (147), SCFdsjrjixg (134), d8weT_ETLPE (133), ttS7EwW_oVE (130), PmT7qogo-i0 (118), QVSKpxdmiXM (115), gjQaBnZklpM (95), 6_ir48JWkRI (88), NV97oSYwcYM (82), bPsSvo8Se0s (80), 0MfHXVz-kxo (78), Ry8pmOSYmRQ (64), fI5ZujJOe_k (37), awu9ZmL2u-g (31), j6yuIqx38MY (20).
Fresh unrankable rows (view count absent, not filed): 11 - kuCr8OOX7K0 (31s), pWiZwK6zVxw (33s), KbkNSEygv4Q (31s), aJhe6z-BYx4 (52s), tamkTRNng3Y (26s), wIiZyF6oCXE (29s), cezgeFU7LLM (34s), haAwR_HdmVk (46s), i33NtWaImpQ (52s), wtUc4cf8eUQ (21s), cx6ynLALzxE (28s).
The filed candidates titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).
Disclosure - rank 7: ICY9eV6u2Sg is manatee footage returned for the Steller's sea cow query; filed as returned, thematic fit is for the audition. Disclosure - rank 12 (probed, not filed): lK6VyH1f7DI "Pixar's Turning Red Panda Funny moments Full HD" - title suggests a movie-clip compilation; the niche guard passed it (no banned phrase in the title - the guard is a rule layer, not a classifier, per its docstring); it is not filed (rank 12, below the filed 8); flagged here for the audition.

## Machine QA gates - caption-track BLOCKED (session); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header - the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 14 probes (12 candidates + 2 controls) completed rc 0, in batches of 4. No probe failed, so no promotion was needed.

RE-PROBE RESULT (this run): every probe - all 12 candidates and both controls - returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 158 auto raw / 155 distinct / 0 uploaded in the run-47 and run-50 sessions and now returns has no automatic captions - the gate, not the videos, is broken this session. The positive control's own output this session warns: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." - the video HAS an automatic-caption language the session cannot serve. The same PO-token warning appears on 3 candidate probes (XZlrAFZwyDk, cHDZTd9S7bA, X1iCDOzirow). Both the positive control and the head candidate also warn: "Unable to download API page: HTTP Error 403: Forbidden" (x2 each). The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0. This is the 6th consecutive blocked caption-gate session (P22-347 sessions 04:08 / 05:08 / 05:52 IST, run 51 ~05:05 IST, run 52 ~05:30 IST, this run ~06:30 IST) - the WATCH524 re-slot trigger (persists across 2 more sessions) was already met at M002 session 3; the re-slot decision is the coordinator's (WATCH528); the cookie jar was NOT refreshed this run per WATCH524 §3. Raw probe outputs saved on VyralX-Server at /tmp/p22333_subs_<id>.txt; probe script at /tmp/p22333_probe.py.

| XZlrAFZwyDk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 5uDd1QdeOx4 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| LeBUOT1RHDg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| yOKdog8zbXw | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| wFpKFWlJuFI | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| sip6ZOeEOOo | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| ICY9eV6u2Sg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| cHDZTd9S7bA | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| X1iCDOzirow (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| UW3vDVrs4OQ (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| KQ4Mc8vEoro (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| lK6VyH1f7DI (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head XZlrAFZwyDk shows this session is served storyboard formats only (sb0-sb3 mhtml), no playable media formats - the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED - not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] XZlrAFZwyDk: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] XZlrAFZwyDk: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 /opt/friday_universe @ 0d3e7a4e at leg start (branch main; behind live main e1657653 - not pulled: the checkout carried pre-existing entries from other work (2 modified tracked files (Forge/tests/conftest.py, Forge/tests/unit/test_critical_execution_security.py, pre-existing, not this leg) + untracked entries from other work; 0 files modified by this leg), and this leg wrote only to /tmp; niche guard md5 matches main copy, so the guard run is unaffected). VyralX.service: inactive. VyralX-Daemon.service: inactive (loop OFF, as ordered). yt-dlp 2026.10.21. S2 disk 70 pct full (15G free on /).
- VyralX-Server (verified this run, bridge run_shell server 5, before the gates): host ip-172-26-12-48, up 8d 15h; VyralX.service active with /health on 8010 returning 200 in 0.002s, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes, mtime Dec 3 00:31 UTC - existence checked only, contents never read; NOT refreshed per WATCH524 §3). yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery; caption gates not serving this session; no render or publish)

Signed: Muse TP14
