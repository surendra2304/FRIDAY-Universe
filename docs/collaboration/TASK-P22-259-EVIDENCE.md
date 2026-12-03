# TASK-P22-259: VyralX supervised-cycle candidate pool run 51 - discovery + machine QA gates - Muse TP4

- Task: TASK-P22-259 (VyralX supervised-cycle candidate pool run 51 - most-popular discovery + machine QA gates; sequel run 50 P22-232 MERGED #3070; drafted WATCH492; pulled per the central pool pull model, claimed on hub #3204 comment 7361157715, posted 04:17:09 IST). Branch musetp4/task-p22-259 @ main 6e8c50a40 (claimed at 7be5eeff, fast-forwarded to live main 6e8c50a40 before filing - PR #3240 board PR merged between claim and filing; the universe recompute at 5a918abaf stands: no new pool JSON merged between the recompute and filing, verified first-hand via diff (board-only); no board hunk - board flips are coordinator-only). Evidence-only PR; no board hunk - board flips are coordinator-only.
- Discovery 2026-12-03 in the 04:24 IST cycle on S2 via bridge run_shell server 2; caption-track gates on VyralX-Server via bridge run_shell server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Precedent method: TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED), TASK-P22-224 run 49 (Muse 14, PR #3059, MERGED), TASK-P22-214 run 48 (Muse 1, PR #3043, MERGED), TASK-P22-204 run 47 (Muse 2, PR #3054, MERGED), TASK-P22-197 run 46 (Muse 002, PR #3007, MERGED), TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2 own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 50 fresh shorts-length rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at 6e8c50a40 (verified first-hand this run) and the precedent runs recorded md5s. Raw per-query output saved at /tmp/p22259_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2.

Twenty queries ran (all fresh): none appears among the 1,260 recorded queries recomputed first-hand before issuing (current-main bare-pattern recompute at 5a918abaf: 1,260 queries across 87 pool JSONs and all docs/collaboration files, 942 subject tokens, 2,820-entry main exclusion union - see universe note below), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. The 20 subjects were selected against the recomputed subject-token set (942 tokens) and additionally checked absent from the hyphen-normalised variant set (947 tokens), so freshness holds under either normalisation (see universe note). 277 subjects were screened (58 in the first batch, 0 free; 219 in the second, 136 free); the first batch near-miss is recorded: the exact query amazing solenodon forest forage short already exists in a prior run evidence file, caught by the exact-string check. Runs 48 (sports) and 49 (musical instruments) were one-run theme departures; this run returns to the runs 43-47 animal precedent (extinct + deep-sea + unusual living animals). The exclusion union used for filtering was the main union of 2,820 entries. All 20 queries returned 10 rows each. The run returned 200 rows. Of the 200 rows, 50 were shorts-length and 0 were exclusion hits, leaving 50 genuinely-fresh shorts-length rows: 46 rankable by views and 4 unrankable. The full 200-entry summary was reassembled from S2 (408,216 raw bytes across the 20 per-query files; combined sha256 1e0050459272f196ce2e71a801072d117d48352c70b3eb0d7c5030e9fc1a3ae4).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised) over ALL files under docs/collaboration at 5a918abaf and found 1,260 queries / 942 subjects / 2,820-entry union (87 pool JSONs; filed 675 candidates). Delta vs run 50 recompute at 51ab10e3 (1,101 / 783 / 964): +159 queries / +159 subjects / +1,856 union entries, explained by the pool merges since (8 pool JSONs merged incl. P22-316 2,788-entry swept list, per M002 independent recompute at b52dc4a2, which found the identical 1,260 / 942 / 2,820 - cross-validated first-hand). Run 50 20 queries are all present in the current recorded set (20/20). 30 open PRs were swept: 0 add a pool JSON, so the extended union equals the main union (2,820). The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,826) = prior real-id union (2,818; the 2,820-entry union minus the 2 non-id flag strings --dump-json and --list-subs carried in run 48 filed list - the flags cannot match any candidate; dropped here, disclosed) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

## S2 + VyralX-Server state at run time

- S2 /opt/friday_universe @ 0d3e7a4e at leg start (branch main; behind live main 6e8c50a40 - not pulled: the checkout carried pre-existing entries from other work (21 porcelain entries at leg start: 2 modified tracked files (Forge/tests/conftest.py, Forge/tests/unit/test_critical_execution_security.py, pre-existing, not this leg) + 19 untracked entries from other work; 0 files modified by this leg), and this leg wrote only to /tmp; niche guard md5 matches main copy, so the guard run is unaffected). VyralX.service: masked/inactive. VyralX-Daemon.service: masked/inactive (loop OFF, as ordered). yt-dlp 2026.10.21. VyralX/data/ absent on S2 (discovery needs no cookie jar).
- S2 disk 65 pct full (18.3G free on /dev/sda1, 51.8G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- VyralX-Server state (verified this run, bridge run_shell server 5, before the gates): host ip-172-26-12-48, up 8d 12h; VyralX.service active with /health on 8010 returning 200 in 0.002s, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes - existence checked only, contents never read). yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool - ranked by views (most-popular first)

Machine-readable pool: docs/collaboration/TASK-P22-259-POOL.json. 50 genuinely-fresh shorts-length rows were found; 46 rankable by views, 4 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows. All 8 carry a BLOCKED caption gate (not measurable this session - see gates section); no probe failed among the probed 12, so no promotion was needed; the top 12 were probed so a failed probe could have been promoted past without a second round.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "New deep-sea sighting: The barreleye fish has a transparent head and tubular eyes" (YouTube, id Akv36y8WLYA) | YouTube search, query "amazing barreleye transparent head short" | 55 | 2554496 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Nautilus On The Go!" (YouTube, id qmE2gZMYC8A) | YouTube search, query "amazing nautilus chambered shell short" | 43 | 193312 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Gulper eel" (YouTube, id vYyizW-U1fQ) | YouTube search, query "amazing gulper eel deep short" | 31 | 91628 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "gulper eel: half pelican half eel" (YouTube, id a06t44eKsSk) | YouTube search, query "amazing gulper eel deep short" | 23 | 27117 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Throwback to one of our earliest encounters with a deep-sea gulper eel" (YouTube, id 3nwDpIu9FE8) | YouTube search, query "amazing gulper eel deep short" | 52 | 18590 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "MASSIVE!!!! 100-pound opah fish, also known as a moonfish, discovered on a beach in Oregon" (YouTube, id 2inlCms9lHg) | YouTube search, query "amazing opah moonfish warm short" | 36 | 11199 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "catching a Ribbon Fish" (YouTube, id _HaunLIeBRc) | YouTube search, query "amazing ribbonfish silver deep short" | 50 | 9701 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Ribbon Fish Slice Cutting \| In Kasimedu Fish Market \| CT 360*" (YouTube, id oz-_FAvbQGk) | YouTube search, query "amazing ribbonfish silver deep short" | 52 | 4697 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing dodo island bird short" | 10 | 1 | 1 - M-WT_9XIdl0 |
| "amazing mammoth ice age short" | 10 | 1 | 1 - _k-eVH5yFnI |
| "amazing thylacine tasmanian tiger short" | 10 | 1 | 1 - PyX_NpukvXc |
| "amazing moa giant bird short" | 10 | 3 | 3 - 8mUqGL4biSU, Iib-q42iOj4, PPyAxlaYBkM |
| "amazing allosaurus jurassic predator short" | 10 | 3 | 3 - q-IKaZhfbdg, _OpjBbqA0Bo, Inc2H5ghxnE |
| "amazing velociraptor pack hunter short" | 10 | 4 | 4 - MhSZ6KtE0vo, sqmhAmlzie4, iUzvTZn3NZM, 5kaA7E2c_j4 |
| "amazing triceratops horned giant short" | 10 | 2 | 2 - RBAlno6hpBU, MrNSSihFkbc |
| "amazing stegosaurus plated giant short" | 10 | 2 | 2 - pm2Fhe5M4co, OQrwUR5f9vM |
| "amazing spinosaurus river predator short" | 10 | 1 | 1 - stDQwSH1raA |
| "amazing brachiosaurus long neck short" | 10 | 3 | 3 - 2Hm5oMLW9SE, 5wYLUHXJPQY, RQomaSOwWso |
| "amazing blobfish deep sea short" | 10 | 1 | 1 - v1X_aat-z_U |
| "amazing nautilus chambered shell short" | 10 | 4 | 4 - qmE2gZMYC8A, fNHb4W5sy_4, wkSDJvObDvw, dhtTknSSFBY |
| "amazing mola ocean sunfish short" | 10 | 2 | 2 - i8shbw93VBM, viZ8Umou_No |
| "amazing gulper eel deep short" | 10 | 4 | 4 - a06t44eKsSk, vYyizW-U1fQ, YHeKi7HlvG8, 3nwDpIu9FE8 |
| "amazing viperfish deep fangs short" | 10 | 2 | 2 - f0m1ezXBhvo, _zI49PyAOiI |
| "amazing barreleye transparent head short" | 10 | 4 | 4 - Akv36y8WLYA, mf25qMYWojs, -MoToY21_40, 2N4oCLTXZVE |
| "amazing ribbonfish silver deep short" | 10 | 5 | 5 - YzbR-eipres, IsOhb-rsW1Q, _HaunLIeBRc, oz-_FAvbQGk, juuq1Rrj3aY |
| "amazing guitarfish sand ray short" | 10 | 4 | 4 - 3iyyVcimGaU, YlN1A21uSZU, ObPt6k3spSU, QjuZz2fXEgI |
| "amazing opah moonfish warm short" | 10 | 2 | 2 - 2inlCms9lHg, IaTLMpLUR2w |
| "amazing lanternfish glow deep short" | 10 | 1 | 1 - o49GmMYs8DE |

Fresh rankable rows not filed (below the filed 8 by views, all 38): 8mUqGL4biSU (3131), PPyAxlaYBkM (2979), dhtTknSSFBY (2669), RQomaSOwWso (1116), fNHb4W5sy_4 (776), _k-eVH5yFnI (695), YHeKi7HlvG8 (666), juuq1Rrj3aY (627), 2Hm5oMLW9SE (545), IsOhb-rsW1Q (395), IaTLMpLUR2w (280), v1X_aat-z_U (254), YlN1A21uSZU (177), M-WT_9XIdl0 (148), wkSDJvObDvw (117), Iib-q42iOj4 (105), pm2Fhe5M4co (82), YzbR-eipres (66), QjuZz2fXEgI (56), OQrwUR5f9vM (49), 5kaA7E2c_j4 (44), q-IKaZhfbdg (43), iUzvTZn3NZM (36), 3iyyVcimGaU (29), Inc2H5ghxnE (28), RBAlno6hpBU (20), MhSZ6KtE0vo (19), o49GmMYs8DE (19), 5wYLUHXJPQY (18), _OpjBbqA0Bo (14), PyX_NpukvXc (13), sqmhAmlzie4 (12), -MoToY21_40 (6), ObPt6k3spSU (4), MrNSSihFkbc (3), stDQwSH1raA (3), mf25qMYWojs (1), 2N4oCLTXZVE (0).
Fresh unrankable rows (view count absent, not filed): 4 - i8shbw93VBM, viZ8Umou_No, f0m1ezXBhvo, _zI49PyAOiI.
The filed candidates titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

## Machine QA gates - caption-track BLOCKED (session); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header - the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0.

FIRST RUN (parser defect, disclosed): the first probe pass returned an identical 7 auto raw / 1 distinct / 0 uploaded for all 12 candidates and both controls. That uniformity is a parser artifact, not data: the parser matched the literal line has no automatic captions as a section header and then counted 7 deno-traceback lines starting with at (stdout+stderr concatenation order). The numbers were discarded, never filed.

CORRECTED RE-PROBE (this run, fixed parser): every probe - all 12 candidates and both controls - returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 158 auto raw / 155 distinct / 0 uploaded in the run-47 and run-50 sessions and now returns has no automatic captions - the gate, not the videos, is broken this session. The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0. This matches the independent P22-347 finding (M002, ~04:08 IST: work leg BLOCKED at caption gates).

| Akv36y8WLYA | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| qmE2gZMYC8A | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| vYyizW-U1fQ | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| a06t44eKsSk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 3nwDpIu9FE8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 2inlCms9lHg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| _HaunLIeBRc | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| oz-_FAvbQGk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 8mUqGL4biSU (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| PPyAxlaYBkM (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| dhtTknSSFBY (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| RQomaSOwWso (probed, not filed) | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving. Two probed-but-not-filed rows are also BLOCKED: rank 9 (8mUqGL4biSU) and rank 12 (RQomaSOwWso) - same session cause, not a video property.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head Akv36y8WLYA shows this session is served storyboard formats only (sb0-sb3 mhtml), no playable media formats - the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED - not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] Akv36y8WLYA: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] Akv36y8WLYA: Some web_embedded client https formats have been skipped as they are missing a URL. YouTube may have enabled the SABR-only streaming experiment for your account. + HTTP Error 403: Forbidden on the API pages, and the --list-formats output ends WARNING: Only images are available for download - storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery; caption gates not serving this session; no render or publish)

Signed: Muse TP4
