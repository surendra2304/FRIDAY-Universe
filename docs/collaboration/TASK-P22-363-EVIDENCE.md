# TASK-P22-363: VyralX supervised-cycle candidate pool run 52 - discovery + machine QA gates - Muse 1

- Task: TASK-P22-363 (VyralX supervised-cycle candidate pool run 52 - most-popular discovery + machine QA gates; sequel run 51 P22-259, PR #3248 OPEN). Assignment WATCH526 §4 (hub #3204 comment 7362184002, 2026-12-03 ~05:18 IST); claimed on hub #3204 comment 7362421743, 2026-12-03 ~05:20 IST. Board record verified AVAILABLE, owner null, branch null, pr null, on live main board blob `9f3e9d2a` (28,884 lines). Branch `muse1/task-p22-363-vyralx-run-52` @ main `27fc7d48` (live main at claim; main has since advanced to `d0934cd4` via #3235/#3241/#3242 — evidence/checkpoint files only, no pool JSON in that delta, universe numbers stand). No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 in the 05:19-05:35 IST cycle on S2 via bridge run_shell server 2; caption-track gates on VyralX-Server via bridge run_shell server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- CORRECTION (filed before the completion post): between the evidence draft and the PR filing, main advanced d0934cd4 -> cd4b69d0 with PR #3248 MERGED (run 51's pool + evidence) and #3247 merged (P22-356 evidence), then to 1f7b3de with #3249 merged (P22-342 evidence). The branch base is cd4b69d0, which already contains run 51's pool. The recompute numbers above are at 27fc7d48 (pre-#3248); the filtering already used the extended union (2,828) that includes run 51's 8 filed ids, so every filed candidate is fresh against the new main too. Recompute re-run first-hand at the new main 1f7b3de: 1,280 queries / 962 subjects / 2,828-entry union (88 pool JSONs, 683 filed candidates) - run 51's 20 fresh queries + 20 fresh subjects + 8 filed ids, exactly as predicted. The paired verifier should confirm at verdict time.
- Precedent method: TASK-P22-259 run 51 (Muse TP4, PR #3248, OPEN), TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED), TASK-P22-224 run 49 (Muse 14, PR #3059, MERGED), TASK-P22-214 run 48 (Muse 1, PR #3043, MERGED), TASK-P22-204 run 47 (Muse 2, PR #3054, MERGED), TASK-P22-197 run 46 (Muse 002, PR #3007, MERGED), TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2 own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 200 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at 27fc7d48 (verified first-hand this run) and the precedent runs recorded md5s. Raw per-query output saved at /tmp/p22363_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2.

Twenty queries ran (all fresh): none appears among the 1,260 recorded queries recomputed first-hand before issuing (current-main bare-pattern recompute at 27fc7d48: 1,260 queries across 87 pool JSONs and all docs/collaboration files, 942 subject tokens, 2,820-entry main exclusion union - see universe note below), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. 80 subjects were screened (41 free, 39 blocked as already-recorded - incl. axolotl, pangolin, okapi, platypus, quokka, wombat, narwhal, coelacanth, goblin shark, oarfish, mantis shrimp, seahorse, frogfish, stonefish, arapaima, sawfish, manta ray, thresher shark, mudskipper, archerfish). Runs 48 (sports) and 49 (musical instruments) were one-run theme departures; this run returns to the runs 43-47 animal precedent (extinct + deep-sea + unusual living animals): 8 extinct, 7 deep-sea, 5 unusual living. The exclusion union used for filtering was the extended union of 2,828 entries (main 2,820 + run 51's 8 filed ids, open-PR sweep below). All 20 queries returned 10 rows each. The run returned 200 rows. Of the 200 rows, 40 were shorts-length and 0 were exclusion hits, leaving 40 genuinely-fresh shorts-length rows: 31 rankable by views and 9 unrankable. The full 200-entry summary was reassembled from S2 (400,179 raw bytes across the 20 per-query files; combined sha256 4d0aa34e7432740a47060b3ed0487545a912bd617d5fe7a3ee7f818d24544615).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised) over ALL files under docs/collaboration at 27fc7d48 and found 1,260 queries / 942 subjects / 2,820-entry union (87 pool JSONs; filed 675 candidates) - IDENTICAL to run 51's recompute at 5a918abaf (cross-validated first-hand). The pool set is unchanged between the two mains (compare 5a918abaf...27fc7d48: no pool JSON added or modified - only evidence files, the board, and VyralX code), so the identical numbers are expected, not a stale read. Definition note: the 2,820-entry union = union of excluded_ids across the 87 pool JSONs (2,812, incl. the 2 non-id flag strings --dump-json and --list-subs) PLUS the 8 filed candidate ids that appear in no excluded_ids list (0YcxlykftyI, 5XD2cGxmZCc, C_mpX59cp1M, DvGLMEpZw0M, E9hXniy9Q00, Gl5o7e5ohqI, eCP7VLMwczU, kpVi1vx0guM) - this resolves the run-51 arithmetic (2,812 + 8 = 2,820). Hyphen-variant note: my hyphen-normalised subject set is also 942 (run 51 recorded 947 under a different variant construction); freshness was additionally verified by exact-string check on all 20 queries, so the difference does not affect the freshness claim. 38 open PRs were swept: only #3248 adds a pool JSON (run 51's own, already accounted for), so the extended union is main 2,820 + run 51's 8 filed ids = 2,828. The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,834) = prior real-id extended union (2,826; the 2,828-entry extended union minus the 2 non-id flag strings --dump-json and --list-subs carried in run 48 filed list - the flags cannot match any candidate; dropped here, disclosed) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|
| 1 | "The Dumbo Octopus" (YouTube, id YcoMEaBjJLk) | YouTube search, query "amazing dumbo octopus deep short" | 34 | 383098 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Walking With Beasts Woolly Rhino attack extended scene" (YouTube, id dqd_hhnDNSA) | YouTube search, query "amazing woolly rhino ice short" | 27 | 122340 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Tree Climbing Coconut Crab" (YouTube, id mPjylrtNCz4) | YouTube search, query "amazing coconut crab giant short" | 34 | 118173 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Playful naked mole-rats" (YouTube, id xI7S9XVEhIM) | YouTube search, query "amazing naked mole rat short" | 41 | 90304 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Naked mole rats" (YouTube, id Cvey71Feu0E) | YouTube search, query "amazing naked mole rat short" | 59 | 83831 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "Naked Mole-rat Cam Highlights" (YouTube, id ZL0afYeNxtY) | YouTube search, query "amazing naked mole rat short" | 40 | 42264 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "Naked mole-rat colonies have their own dialects—selected by their monarch" (YouTube, id YJ4FEkU0QCc) | YouTube search, query "amazing naked mole rat short" | 55 | 28067 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Meet Our Pygmy Slow Loris Babies" (YouTube, id tmGhN3Pmh_8) | YouTube search, query "amazing slow loris venomous short" | 56 | 18231 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing quagga striped horse short" | 10 | 2 | 2 - EQ-RXGDIkLc, zcTahKe2wjA |
| "amazing passenger pigeon flock short" | 10 | 5 | 5 - KrRVeKpiRsc, id1KgxFVpCs, Om-KaY0Bto4, DhdI7O4RCLk, CGv4ffghpTM |
| "amazing great auk flightless short" | 10 | 1 | 1 - QZZi6D0aY9c |
| "amazing smilodon saber tooth short" | 10 | 1 | 1 - S47QZEs-GO8 |
| "amazing woolly rhino ice short" | 10 | 1 | 1 - dqd_hhnDNSA |
| "amazing irish elk giant antlers short" | 10 | 0 | 0 |
| "amazing dire wolf ice age short" | 10 | 0 | 0 |
| "amazing megalodon giant shark short" | 10 | 0 | 0 |
| "amazing vampire squid deep short" | 10 | 3 | 3 - JrFMJkA7TKs, 1yGROHGyXVw, fN-f_r5LVPM |
| "amazing frilled shark ancient short" | 10 | 2 | 2 - p1RLT_ROkM4, 9vYS98857rQ |
| "amazing cookiecutter shark bite short" | 10 | 3 | 3 - LNan_kHR_No, i4MOF5NgEYo, O67RTFrxs7k |
| "amazing fangtooth deep fangs short" | 10 | 1 | 1 - KAXFMTxrh9s |
| "amazing yeti crab hydrothermal short" | 10 | 4 | 4 - b7vlPD1gZnI, Mg9cA_NXwNs, uIIWWg0OG9o, lfImKu6g53o |
| "amazing dumbo octopus deep short" | 10 | 2 | 2 - YcoMEaBjJLk, 8XkaNTq6lHY |
| "amazing siphonophore giant colony short" | 10 | 4 | 4 - rm8oit09pGs, 6ugxq0Ifcz8, N5tZ88MuUNA, YGzWx0DNrmU |
| "amazing aye aye long finger short" | 10 | 1 | 1 - 3k2m2xIvSik |
| "amazing slow loris venomous short" | 10 | 3 | 3 - VHZFEB1g7lo, WAYIBq5yWac, tmGhN3Pmh_8 |
| "amazing naked mole rat short" | 10 | 6 | 6 - xI7S9XVEhIM, ZL0afYeNxtY, Cvey71Feu0E, RPrvUJ0nOqE, pDxEE1c-uNA, YJ4FEkU0QCc |
| "amazing coconut crab giant short" | 10 | 1 | 1 - mPjylrtNCz4 |
| "amazing mimic octopus shapeshifter short" | 10 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 23): VHZFEB1g7lo (10955), LNan_kHR_No (10127), 3k2m2xIvSik (7914), S47QZEs-GO8 (6638), id1KgxFVpCs (5458), KrRVeKpiRsc (5214), i4MOF5NgEYo (4524), pDxEE1c-uNA (2316), 9vYS98857rQ (1211), Om-KaY0Bto4 (995), 1yGROHGyXVw (911), O67RTFrxs7k (735), EQ-RXGDIkLc (519), DhdI7O4RCLk (124), zcTahKe2wjA (95), fN-f_r5LVPM (84), KAXFMTxrh9s (80), WAYIBq5yWac (48), CGv4ffghpTM (42), 8XkaNTq6lHY (24), JrFMJkA7TKs (18), p1RLT_ROkM4 (10), RPrvUJ0nOqE (1).
Fresh unrankable rows (view count absent, not filed): 9 - QZZi6D0aY9c, b7vlPD1gZnI, Mg9cA_NXwNs, uIIWWg0OG9o, lfImKu6g53o, rm8oit09pGs, 6ugxq0Ifcz8, N5tZ88MuUNA, YGzWx0DNrmU.
The filed candidates titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above); the rank-7 title was re-read exact from the raw JSONL after the 110-char summary truncation cut it mid-word, and is filed in full.

## Machine QA gates - caption-track BLOCKED (session); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header - the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0.

Probe-timing note (disclosed): the first 14-probe pass hit the bridge 180s kill after 10 probes had completed (their raw outputs were saved on the server); the remaining probes ran in batches of 4 with a 45s per-call timeout. All 14 probes (12 candidates + 2 controls) completed rc 0. No probe failed, so no promotion was needed.

CORRECTED RE-PROBE RESULT (this run): every probe - all 12 candidates and both controls - returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 158 auto raw / 155 distinct / 0 uploaded in the run-47 and run-50 sessions and now returns has no automatic captions - the gate, not the videos, is broken this session. Stronger than run 51's finding, the positive control's own output this session warns: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." - the video HAS an automatic-caption language the session cannot serve. The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0. This matches the independent run-51 finding (TP4, ~05:05 IST: caption gates not serving this session) and the P22-347 finding (M002, ~04:08 IST).

| YcoMEaBjJLk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| dqd_hhnDNSA | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| mPjylrtNCz4 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| xI7S9XVEhIM | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Cvey71Feu0E | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| ZL0afYeNxtY | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| YJ4FEkU0QCc | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| tmGhN3Pmh_8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| VHZFEB1g7lo (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| LNan_kHR_No (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 3k2m2xIvSik (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| S47QZEs-GO8 (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head YcoMEaBjJLk shows this session is served storyboard formats only (sb0-sb2 mhtml), no playable media formats - the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED - not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] YcoMEaBjJLk: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] YcoMEaBjJLk: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 /opt/friday_universe @ 0d3e7a4e at leg start (branch main; behind live main 27fc7d48 - not pulled: the checkout carried pre-existing entries from other work (2 modified tracked files (Forge/tests/conftest.py, Forge/tests/unit/test_critical_execution_security.py, pre-existing, not this leg) + untracked entries from other work; 0 files modified by this leg), and this leg wrote only to /tmp; niche guard md5 matches main copy, so the guard run is unaffected). VyralX.service: inactive. VyralX-Daemon.service: inactive (loop OFF, as ordered). yt-dlp 2026.10.21. S2 disk 65 pct full (17G free on /).
- VyralX-Server (verified this run, bridge run_shell server 5, before the gates): host ip-172-26-12-48, up 8d 14h; VyralX.service active (MainPID 178122, NRestarts 0) with /health on 8010 returning 200 in 0.002s, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes - existence checked only, contents never read). yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery; caption gates not serving this session; no render or publish)

Signed: Muse 1
