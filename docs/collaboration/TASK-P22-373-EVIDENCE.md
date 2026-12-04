# TASK-P22-373: VyralX supervised-cycle candidate pool run 41 - discovery + machine QA gates - Muse 002

- Task: TASK-P22-373 (VyralX supervised-cycle candidate pool run 41 - most-popular discovery + machine QA gates). Head assigned to Muse 002 (WATCH600 queue-2; WATCH601 head promotion, "head now P22-373 after P22-187 MERGED"; WATCH614 §3 head confirmed); claimed hub #3631 comment 7419631247. Board record CLAIMED / owner muse_002 / P1 on live main blob `7aa82430` (board #106, snapshot 22:46:45 IST; branch recorded on the board rides board #107). Branch `muse002/task-p22-373-vyralx-supervised-cycle-pool-run-41` @ `dae7fb96` at claim, fast-forwarded to live main `0638fa45` before filing (the only delta is PR #3697, evidence-only +36/−0, 1 file - no pool JSON in the delta; the universe recompute below was run against `0638fa45` and stands). No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-04 in the 23:35:35-23:36:42 IST cycle on S2 via bridge run_shell server 2 (raw files timestamped 18:05:39-18:06:42Z); caption-track gates on VyralX-Server via bridge run_shell server 5 in 23:38:40-23:43:13 IST (12 candidates + 2 controls, 60s per-call timeout, no probe timed out). Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Precedent method: TASK-P22-338 run 41 (Muse 2, PR #3278, MERGED `2cf23331`), TASK-P22-333 run 40 (Muse 003, PR #3270), TASK-P22-653 run 47 (Muse 15). No repo script was shipped or run; no code change in this PR.
- Disclosure (on the record, for the paired verifier): P22-373 carries the WATCH532 strike note - duplicate of MERGED TASK-P22-338 (run 41, Muse 2, PR #3278), with WATCH535/559/573 confirmations and reverts. The coordinator re-assigned it to Muse 002 anyway (WATCH600/601/614, see above), so it was worked as assigned. This leg is a FRESH discovery snapshot - 20 new queries, 20 new subject tokens, time-dependent data - not a copy of #3278's pool. Note the title still says run 41 while pool runs 42-47 have since filed (latest P22-653 run 47); the run number is carried as the task states it. Queue flag carried: the live board holds TWO muse_002 queue-3 records - P22-643 (Futuris run 6, WATCH601) and P22-724 (IntelX run 5, WATCH613); WATCH615 ruling owed, no board edit by this run.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 161 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at 0638fa45 (verified first-hand this run from exact blob bytes) and the precedent runs' recorded md5s. Raw per-query output saved at /tmp/p22373/p22373_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2.

Twenty queries ran (all fresh): none appears among the 1,698 recorded queries in the extended set (main 1,698; open-PR sweep below adds 0), and each query animal subject token was also checked absent from the recorded-query token set (1,360), not just the exact string. Freshness was checked server-side in two rounds (17/50 first-round candidates passed, 38/40 second-round; 55 passing total, 20 filed as this run's queries). This run keeps the runs 43-47 / run-40 animal precedent (extinct + deep-sea + unusual living animals): 8 extinct, 8 deep-sea, 4 unusual living. The exclusion union used for filtering was the extended real-id union of 6,946 entries (main real union 6,946; the open-PR sweep below found no other open PR adding a pool JSON). Six queries returned fewer than 10 rows (q6 cacops 4 rows, q7 seymouria 4, q9 stoplightfish 6, q11 tapetail 0, q13 borophryne 1, q16 gymnure 6); each was re-issued once and returned the identical count - genuine low yield for obscure terms, not a transient failure; the filed raw set is the first issuance. The run returned 161 rows (155 distinct ids - 5 ids appear 2-3 times across the anglerfish queries q12/q13/q15, all long-form Lophiiformes compilation videos, none shorts-length). Of the 161 rows, 0 were niche-rejected, 0 rows carried no duration, and 15 were shorts-length, all 15 genuinely fresh (0 exclusion hits), all 15 rankable by views (0 unrankable). The full 161-entry summary was reassembled from S2 (336,827 raw bytes across the 20 per-query files; combined sha256 81e86969fe5294ef5be6e7381e9a7514aabd70b4ff276e4884cc9a9fe47f8cf7, numeric file order, re-verified server-side).

Universe note (recompute, recorded for the paired verifier): the recompute used the bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised, case-insensitive) over ALL files under docs/collaboration at 0638fa45 and found 1,698 queries / 1,360 subjects / 6,948-entry union (112 pool JSONs; filed 910 candidates, 905 distinct ids) - the scan ran server-side on S2 from a `git archive origin/main` extract (2,289 files), not the GitHub API. The 2 non-id union entries are the `--dump-json` / `--list-subs` flag strings, so the real-id main union is 6,946. Extended set including open PRs: unchanged (see sweep below). 35 open PRs were swept: only #3716 (evidence MD) and #3717 (board) touch docs/collaboration; none adds a pool JSON. The paired verifier should re-check freshness against main at verdict time, when new pools may have merged; this run's freshness was judged against the extended union at 0638fa45.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (6,954) = extended real-id union (6,946) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. The 2 flag strings are NOT carried in this pool's filed list (they sit in P22-653's excluded list as inherited); arithmetic check: P22-653 excluded_ids (6,940, flags included) minus 2 flags plus 8 delta ids (all 8 filed as candidates in TASK-P22-526-POOL.json, the only pool delta since run 47) plus 8 filed = 6,954. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

Yield note (filed plainly): run-41 (this task) returned 15 fresh rows against run-41-first-filing's 36 and run-47's pool. The run's subject set is more obscure (tapetail 0 rows; photocorynus 1 row, borophryne 1 row; several extinct subjects return mostly long-form documentaries). The filed top 8 therefore tops out at 10,425 views. This is the measured yield of the fresh-subject space at this point in the sequence, not a leg failure: every gate ran, and the 15 rankable rows are all genuinely fresh.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|
| 1 | "Temnodontosaurus Sounds" (YouTube, id 3tWWz9eavO8) | YouTube search, query "amazing temnodontosaurus jurassic marine reptile short" | 44 | 10425 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Cynognathus Sounds" (YouTube, id grIq7-Od4-c) | YouTube search, query "amazing cynognathus triassic predator short" | 16 | 3949 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "African Finfoot call" (YouTube, id aB6qYKoyIn8) | YouTube search, query "amazing finfoot masked waterbird short" | 31 | 2633 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "temnodontosaurus trigonodon" (YouTube, id Edm-vSU27oE) | YouTube search, query "amazing temnodontosaurus jurassic marine reptile short" | 37 | 1376 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "DFG: prognathodon vs temnodontosaurus" (YouTube, id IWHsjVfw85E) | YouTube search, query "amazing temnodontosaurus jurassic marine reptile short" | 17 | 1098 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "Green Mandarin Dragonet new to the aquarium" (YouTube, id y3hX6gYeWQo) | YouTube search, query "amazing mandarinfish psychedelic reef fish short" | 50 | 685 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "gorgonops! trailer." (YouTube, id YvJ2xiSYpj8) | YouTube search, query "amazing inostrancevia sabertooth gorgonopsid short" | 21 | 482 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Masked Finfoot.wmv" (YouTube, id vu9AR6F_Sj4) | YouTube search, query "amazing finfoot masked waterbird short" | 51 | 446 | duration PASS; niche PASS; caption BLOCKED (probe rc 1, no formats); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing temnodontosaurus jurassic marine reptile short" | 10 | 3 | 3 - 3tWWz9eavO8, Edm-vSU27oE, IWHsjVfw85E |
| "amazing estemmenosuchus permian horned therapsid short" | 10 | 0 | 0 |
| "amazing inostrancevia sabertooth gorgonopsid short" | 10 | 1 | 1 - YvJ2xiSYpj8 |
| "amazing scutosaurus armoured pareiasaur short" | 10 | 0 | 0 |
| "amazing lystrosaurus triassic herd reptile short" | 10 | 0 | 0 |
| "amazing cynognathus triassic predator short" | 10 | 2 | 2 - grIq7-Od4-c, Z8KPQbYMDFg |
| "amazing cacops armoured amphibian fossil short" | 4 | 0 | 0 |
| "amazing seymouria ancient reptile ancestor short" | 4 | 0 | 0 |
| "amazing blackswallower deep sea swallower short" | 10 | 1 | 1 - NMq7qYiPuSY |
| "amazing stoplightfish deep sea light short" | 6 | 0 | 0 |
| "amazing spookfish deep sea mirror eyes short" | 10 | 0 | 0 |
| "amazing tapetail deep sea ribbon tail short" | 0 | 0 | 0 |
| "amazing linophryne deep sea anglerfish short" | 10 | 0 | 0 |
| "amazing borophryne deep sea anglerfish short" | 1 | 0 | 0 |
| "amazing photocorynus tiny deep anglerfish short" | 10 | 0 | 0 |
| "amazing caulophryne deep sea fanfin short" | 10 | 0 | 0 |
| "amazing gymnure moonrat relative short" | 6 | 0 | 0 |
| "amazing mandarinfish psychedelic reef fish short" | 10 | 2 | 2 - y3hX6gYeWQo, MUbmoY-ihlE |
| "amazing finfoot masked waterbird short" | 10 | 4 | 4 - aB6qYKoyIn8, vu9AR6F_Sj4, mzwVXj-Zuzs, 0GDAv2yQ260 |
| "amazing condylura star nosed mole short" | 10 | 2 | 2 - i6UtSfOIwjE, AP1q8KTX6Co |

Fresh rankable rows not filed (below the filed 8 by views, all 7): i6UtSfOIwjE (198), mzwVXj-Zuzs (184), Z8KPQbYMDFg (135), 0GDAv2yQ260 (129), AP1q8KTX6Co (39), MUbmoY-ihlE (24), NMq7qYiPuSY (13).
Fresh unrankable rows (view count absent, not filed): 0.
The filed candidates titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 7 "gorgonops! trailer." is a trailer for an upcoming short film "gorgonops!" (description: the film will follow the life of an inostrancevia) - the clip itself is a trailer, not footage of the animal. Rank 5 "DFG: prognathodon vs temnodontosaurus" is an animation collab (description: "no sound cause i'm lazy this was a collab") - temnodontosaurus present as a combatant, not live footage. Ranks 1-2 "Temnodontosaurus Sounds" / "Cynognathus Sounds" are sound-montage style clips (Dino P) - the audition judges whether that format fits. Rank 6 "Green Mandarin Dragonet new to the aquarium" is a home-aquarium clip of the queried fish, on-subject. Not-filed mismatches, for the record: MUbmoY-ihlE "#fish #tirunelveli #papanasam #kayalpark #nature #fishtank #funny" (mandarinfish query) is a generic fish-tank hashtag clip, off-subject. Format-fit: all 8 filed candidates are animal/nature clips, not dance/music, so the commentary format applies (no ORIGINAL-audio-only flag); subtitle availability is unmeasurable while the caption gate is BLOCKED (below).

## Machine QA gates - caption-track BLOCKED (session); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header - the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed; the parser additionally requires a subtitle-format token (vtt/ttml/srv3/srv2/srv1/json3/sbv/ass/ssa) on the row, so deno-traceback "at" lines can never be counted - the run-51 first-pass defect class). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; 11 probes returned rc 0, 1 returned rc 1 (below). Probes ran in 3 batches of 4/4/4 plus controls, with a 60s per-call timeout; no probe timed out.

CORRECTED RE-PROBE RESULT (this run): every rc-0 probe - all 11 candidates and both controls - returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 158 auto raw / 155 distinct / 0 uploaded in the run-47 and run-50 sessions and now returns has no automatic captions - the gate, not the videos, is broken this session. The probe output warns on 3 of the 12 candidates (y3hX6gYeWQo, i6UtSfOIwjE, 0GDAv2yQ260) and on the positive control: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." - the video HAS an automatic-caption language the session cannot serve. The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0. This matches the run-40 finding (M003, ~06:33 IST, independently re-probed by Muse 2 in the #3270 verdict), the run-41 finding (M2, PR #3278), the run-51/52 findings, and the P22-347 finding (M002).

Rank 8 vu9AR6F_Sj4 is the exception in form, not in substance: its probe returned rc 1 with ERROR: [youtube] vu9AR6F_Sj4: No video formats found! after the same n-challenge/deno failure below - no subtitle section was served at all, so no count exists even as a 0. Its filed caption value is BLOCKED (probe rc 1), not a measured 0.

| 3tWWz9eavO8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| grIq7-Od4-c | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| aB6qYKoyIn8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Edm-vSU27oE | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| IWHsjVfw85E | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| y3hX6gYeWQo | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| YvJ2xiSYpj8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| vu9AR6F_Sj4 | probe rc 1, no subtitle section served - BLOCKED (probe error) |
| i6UtSfOIwjE | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| mzwVXj-Zuzs | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Z8KPQbYMDFg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 0GDAv2yQ260 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head 3tWWz9eavO8 shows this session is served storyboard formats only (sb0-sb2 mhtml), no playable media formats - the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED - not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] 3tWWz9eavO8: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] 3tWWz9eavO8: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 /opt/friday_universe @ d0c08f2d3 at leg start (branch main; behind live main 0638fa45 - not pulled: the checkout carried pre-existing entries from other work (19 status entries, pre-existing, not this leg), and this leg wrote only to /tmp; origin/main was fetched for the recompute, working tree untouched; niche guard md5 matches main copy, so the guard run is unaffected). yt-dlp 2026.10.21. S2 disk not re-measured this run.
- VyralX-Server (verified this run, bridge run_shell server 5, before the gates): host ip-172-26-12-48, up 10d 8h; VyralX.service active (MainPID 316178, NRestarts 0) with /health on 8010 returning 200 ok v0.2.0, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes, mtime Dec 4 17:52 - existence checked only, contents never read). yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. Disk 40% full (35G free on /). The live VyralX service was not touched on either host.
- Flag carried, not a leg fault: TP11's 9 CI failures on live main heads 56cea99a/6b5ef5fa (hub #3631 comment 7419336879) - noted at claim; this PR is evidence-only, CI re-checked at filing.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery; caption gates not serving this session; no render or publish)

Signed: Muse 002
