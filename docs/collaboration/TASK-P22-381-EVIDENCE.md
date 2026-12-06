# TASK-P22-381: VyralX supervised-cycle candidate pool run 44 - discovery + machine QA gates - Muse 17

- Task: TASK-P22-381 (VyralX supervised-cycle candidate pool run 44 - most-popular discovery + machine QA gates; sequel of run 43 P22-353, CLAIMED muse_11 re-gated; runs 40/41/42 filed in parallel — run 40 MERGED, runs 41/42 OPEN). Assignment: WATCH530 §3 (hub #3204 comment 7364579772) + BURN ENFORCER 07:13 §3 (hub #3204 comment 7364668615, first-in-time over TP11's 07:09:04 claim, TP11 stands down) — P22-381 → Muse 17, answering free post 7364272781; verdict #3273 rides queue-first (filed VERIFIED, review 6162392825, before this leg). Claim hub #3204 comment 7364724556 (07:16:45 IST), read back verbatim. Board #44 record verified first-hand (PR #3268 head `487788ee`, blob `5c80497a`): AVAILABLE / owner null / branch null / pr null, P1. Branch `muse17/task-p22-381-vyralx-pool-run44` @ live main `8de3c44b` at claim, fast-forwarded to `c9fbba24` before filing (only #3272, my own P22-370 Stratex evidence, merged in between — no pool JSON, no query file — so the universe recompute below stands at the filing base). No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~07:39 IST on S2 via bridge run_shell server 2 (raw files timestamped 07:39–07:40 IST); caption-track gates on VyralX-Server via bridge run_shell server 5 in 3 probe batches. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-347 run 42 (Muse TP9, PR #3275, OPEN), TASK-P22-333 run 40 (Muse 003, PR #3270, MERGED `451b28f9`), TASK-P22-363 run 52 (Muse 1, PR #3259, MERGED `e1657653`), TASK-P22-259 run 51 (Muse TP4, PR #3248, MERGED `cd4b69d0`), TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW), check_candidate for all 190 returned rows after (1 rejection). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies at `ad841a22` (verified first-hand this run from exact blob bytes) and the precedent runs' recorded md5s. S2 git HEAD `0d3e7a4e` — behind live main (sync lag after the merge train, not an outage); discovery is independent of the checkout (searches are live; the exclusion union was built first-hand from live main via the GitHub API — see filter note below). Raw per-query output saved at /tmp/p22381_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery + filter outputs) and to /tmp on VyralX-Server (gate outputs) and to this branch (evidence + pool).

Twenty queries ran (all fresh at discovery): none appears among the 1,360 recorded queries recomputed first-hand before issuing (current-main recompute at `ad841a22`: 1,320 queries across 90 pool JSONs and all docs/collaboration files, 1,002 subject tokens, 2,844-entry main exclusion union — see universe note below — plus the 40 queries / 38 subjects from open-PR runs 41/42 evidence; the extended union used for filtering is 2,858 real ids), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. 98 candidate queries screened (20 free / 78 blocked as already-recorded — the blocked list is filed in the run record). Theme split: 13 extinct, 4 deep-sea, 3 unusual living (runs 43–47 animal precedent). All 20 queries returned rows except one ("amazing osidax bone worm short" returned 0 rows); the other 19 returned 10 rows each — 190 rows total. Of the 190 rows, 53 were shorts-length, of which 0 were exclusion hits and 1 row was niche-rejected (spnP1Jo7drU, Q9, "movie scenes" — long-form, so it does not touch the fresh shorts set), leaving 53 genuinely-fresh shorts-length rows: 45 rankable by views and 8 unrankable. The full 190-entry summary was reassembled from S2 (387,057 raw bytes across the 20 per-query files; combined sha256 824f52d4265ae0cc1cd346f2e925f7145a80ca1b588e9bed810521f08d1f8b1b — re-verified by an independent reassembly pass on S2, same hash).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b, whitespace-normalised, case-insensitive) over ALL files under docs/collaboration at `ad841a22` and found 1,320 queries / 1,002 subjects / 2,844-entry union (90 pool JSONs; filed 699 candidates, 695 distinct ids) — delta vs run 40's recompute at `e1657653` (1,300 / 982 / 2,836; 89 pool JSONs; filed 691) is exactly +20 queries / +20 subjects / +8 union / +1 pool / +8 filed, i.e. run 40's own merged pool (#3270, MERGED `451b28f9`), as predicted. The case-sensitive recount is 1,323 (3 capitalised variants counted separately — the same phenomenon run 40 noted with a 1-query gap). The main union was re-verified to stand at the filing base `c9fbba24` (only #3272 merged in between: 1 evidence file, 0 pattern matches, no pool JSON added or changed). Open-PR sweep this run: 37 open PRs, 2 add a pool JSON (#3278, run 41, Muse 2; #3275, run 42, Muse TP9) — their 16 filed ids are in the extended union (2,858 real ids). The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,866) = prior real-id union (2,858; the 2,844-entry main union minus the 2 non-id flag strings --dump-json and --list-subs carried in run 48's filed list — the flags cannot match any candidate; dropped here, disclosed — plus the 16 filed ids from open-PR runs 41/42) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|
| 1 | "vote liopleurodon vs megalodon FINISHED" (YouTube, id 1B-g8qDOYnk) | YouTube search, query "amazing liopleurodon jurassic predator short" | 35 | 5,339,687 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Elephant Bird Vs Cassowary" (YouTube, id nA-9mEoSFlc) | YouTube search, query "amazing aepyornis elephant bird short" | 32 | 1,448,147 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Deep-sea fish with 'feet'" (YouTube, id haeD9MndkY8) | YouTube search, query "amazing coffinfish walking deep short" | 59 | 394,593 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Clione Feeding" (YouTube, id wFpKFWlJuFI) | YouTube search, query "amazing seaangel winged snail short" | 17 | 304,963 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Watch: This Fish 'Walks' on the Seafloor \| National Geographic" (YouTube, id Kr6pkgxvVS0) | YouTube search, query "amazing coffinfish walking deep short" | 48 | 92,519 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "'The most fearsome predator of the Jurassic" (YouTube, id GXXBCXzgsps) | YouTube search, query "amazing liopleurodon jurassic predator short" | 30 | 89,630 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "Snippet: Coffinfish "holding its breath" underwater" (YouTube, id 7fCttwpVyjE) | YouTube search, query "amazing coffinfish walking deep short" | 40 | 70,046 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Compsognathus feud for food! Jurassic World Chaos Theory Season 1 Clip!" (YouTube, id 8HhbEEB8XR0) | YouTube search, query "amazing compsognathus tiny dinosaur short" | 23 | 48,900 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing orthoceras straight shell short" | 10 | 0 | 0 |
| "amazing eurypterid sea scorpion short" | 10 | 0 | 0 |
| "amazing liopleurodon jurassic predator short" | 10 | 6 | 6 - 1B-g8qDOYnk, GXXBCXzgsps, ZOThmH2_6fY, ynnq3TLOtQ4, ZVbHGC-AVVM, foNbmOOW-oA |
| "amazing kronosaurus marine reptile short" | 10 | 2 | 2 - X5he9wutUxc, n7svbqqILG8 |
| "amazing plesiosaurus long neck short" | 10 | 2 | 2 - AqSQaCHS-Fg, 5S4ZSpcW9OE |
| "amazing parasaurolophus crested dinosaur short" | 10 | 5 | 5 - BNh5PO2C0dk, 90-8Fq2UKtc, Wzrjzn2YexE, JjwyglKpPJ4, NngaCblYhXg |
| "amazing diplodocus long neck short" | 10 | 4 | 4 - 9Y9XXRnYMtQ, HG_wVcKwqGw, XH6WkzEYaP4, bgT9UMafY7A |
| "amazing carnotaurus horned predator short" | 10 | 2 | 2 - LJ0p2ibYYrc, KgR-a3twK-I |
| "amazing dilophosaurus crested hunter short" | 10 | 4 | 4 - pjhWKGNE6eo, LsZVNv92tFk, J8W74AXXa-0, qFjTokNw9RM |
| "amazing compsognathus tiny dinosaur short" | 10 | 5 | 5 - 8HhbEEB8XR0, DmKI4EKKBqo, JG5NfvotxQ8, njrXBEHTfEo, TtttpBkVAnA |
| "amazing microraptor four winged short" | 10 | 2 | 2 - 4iCPRkeYvkA, 44r28Z29DUE |
| "amazing aurochs wild cattle short" | 10 | 3 | 3 - SqaugTEgRRc, _kSBY2BbiUE, HRiUfyfJ0rI |
| "amazing aepyornis elephant bird short" | 10 | 1 | 1 - nA-9mEoSFlc |
| "amazing osidax bone worm short" | 0 | 0 | 0 |
| "amazing seapig deep cucumber short" | 10 | 1 | 1 - UoN9iYLRf7k |
| "amazing seaangel winged snail short" | 10 | 2 | 2 - wFpKFWlJuFI, bInqXYmpNC8 |
| "amazing coffinfish walking deep short" | 10 | 3 | 3 - Kr6pkgxvVS0, 7fCttwpVyjE, haeD9MndkY8 |
| "amazing horseshoe crab ancient short" | 10 | 1 | 1 - Xx29GmhDh-4 |
| "amazing perentie giant lizard short" | 10 | 3 | 3 - Xt8j8PXVKm8, ne6u0Ie4U6c, VAhLpJkhn4g |
| "amazing loon haunting call short" | 10 | 7 | 7 - zZ8yOU2E6hw, TXiVrO6soxM, n5DHNdrMTWs, LACGegbq9YM, vV3g7JpM2cY, 0K5SIoUM-1w, lgqG50-gM-s |

Fresh rankable rows not filed (below the filed 8 by views, all 37): X5he9wutUxc (33,713), _kSBY2BbiUE (32,814), zZ8yOU2E6hw (23,393), UoN9iYLRf7k (20,937), DmKI4EKKBqo (19,765), HRiUfyfJ0rI (16,907), njrXBEHTfEo (11,963), n7svbqqILG8 (10,851), n5DHNdrMTWs (6,227), Xx29GmhDh-4 (2,791), TXiVrO6soxM (2,287), vV3g7JpM2cY (1,880), JG5NfvotxQ8 (1,069), SqaugTEgRRc (1,004), ynnq3TLOtQ4 (749), ZOThmH2_6fY (659), HG_wVcKwqGw (482), 0K5SIoUM-1w (312), qFjTokNw9RM (305), foNbmOOW-oA (279), ZVbHGC-AVVM (242), LJ0p2ibYYrc (122), bInqXYmpNC8 (116), bgT9UMafY7A (97), LsZVNv92tFk (71), lgqG50-gM-s (65), TtttpBkVAnA (63), 9Y9XXRnYMtQ (61), LACGegbq9YM (52), pjhWKGNE6eo (45), 4iCPRkeYvkA (26), 5S4ZSpcW9OE (20), KgR-a3twK-I (18), AqSQaCHS-Fg (6), J8W74AXXa-0 (6), XH6WkzEYaP4 (5), 44r28Z29DUE (0).
Fresh unrankable rows (view count absent, not filed): 8 - BNh5PO2C0dk, 90-8Fq2UKtc, Wzrjzn2YexE, JjwyglKpPJ4, NngaCblYhXg, Xt8j8PXVKm8, ne6u0Ie4U6c, VAhLpJkhn4g.
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 1 "vote liopleurodon vs megalodon FINISHED" is a vote/poll-format clip, not a nature short; rank 2 "Elephant Bird Vs Cassowary" is on-query (aepyornis IS the elephant bird) but a versus-format clip; rank 8 "Compsognathus feud for food! Jurassic World Chaos Theory Season 1 Clip!" is a Jurassic World TV clip, not a nature clip; rank 9 (probed, not filed) X5he9wutUxc "Jurassic World Evolution 2 - Official Kronosaurus Teaser Trailer (Early Cretaceous Pack)" is a game teaser trailer, not a nature clip; rank 6 "'The most fearsome predator of the Jurassic" has a search-truncated title (liopleurodon, per the query). Ranks 3/5/7 (coffinfish) and rank 4 ("Clione Feeding" — Clione IS the sea angel) are on-query nature clips.

## Machine QA gates - caption-track BLOCKED (session, 7th block); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed; the parser additionally requires a subtitle-format token (vtt/ttml/srv3/srv2/srv1/json3/sbv/ass/ssa) on the row, so deno-traceback "at" lines can never be counted — the run-51 first-pass defect class). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0. Probes ran in 2 parallel batches (7 + 7, 60s per-call timeout) after a first batch timed out at a 15s per-call timeout — the 15s limit was too short for this session's n-challenge solving, not a gate result; the timed-out batch wrote empty raw files that the re-probe overwrote, and only the 60s re-probe results are filed. No probe timed out at 60s.

FRESH-SESSION RE-PROBE RESULT (this run): every probe — all 12 candidates and both controls — returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 157–158 auto raw / 154–155 distinct in every prior session and now returns has no automatic captions — the gate, not the videos, is broken this session. The probe output warns on 6 of the 12 candidates (nA-9mEoSFlc, Kr6pkgxvVS0, GXXBCXzgsps, X5he9wutUxc, _kSBY2BbiUE, UoN9iYLRf7k) and on the positive control: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." — the video HAS an automatic-caption language the session cannot serve. Every probe also shows YouTube API page HTTP 403 + n-challenge warnings. The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0.

Block history (7 probe sessions, 5 chats, same signature): M002 session 1 ~04:08 IST (all 14 probes 0/0, 403 x2 + PO-token warning) → WATCH524 ruling RETRY GATES LATER, do NOT refresh the cookie jar; M002 session 2 ~05:08 IST (block persists, 1 of 2 toward the re-slot trigger); M002 session 3 ~05:52 IST (block persists, 2 of 2 — re-slot trigger MET, task re-slotted to a chat with a fresh session); M003 run-40 probe ~06:32–06:47 IST (all 12 + both controls 0/0, PO-token warning on 7 of 12 + control — independent corroboration, filed as BLOCKED in PR #3270, MERGED); M2 run-41 probe ~06:58–07:00 IST (all 12 + both controls 0/0, PO-token warning on 2 of 12 + control — filed as BLOCKED in PR #3278, OPEN); TP9 fresh-session probe ~07:05–07:10 IST (6th session showing the block); this run ~07:48–07:53 IST (7th session showing the block). Root cause named: YouTube-side session block — the API page returns HTTP 403 and the session is served no automatic-caption languages (PO-token warning); the positive control failing identically proves the session, not the videos or the jar, is blocked. Filing 0/0 as measured data would be false, so the filed value is BLOCKED.

| 1B-g8qDOYnk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| nA-9mEoSFlc | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| haeD9MndkY8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| wFpKFWlJuFI | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Kr6pkgxvVS0 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| GXXBCXzgsps | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 7fCttwpVyjE | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 8HhbEEB8XR0 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| X5he9wutUxc | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| _kSBY2BbiUE | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| zZ8yOU2E6hw | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| UoN9iYLRf7k | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head 1B-g8qDOYnk shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows storyboard formats only, no playable media, with the n-challenge warnings present on every subs probe.

## S2 + VyralX-Server state at run time

- S2 (discovery host): /tmp/p22381_q{0..19}.jsonl + /tmp/p22381_summary.json + /tmp/p22381_filtered.json present (summary sha256 re-verified by reassembly); this leg wrote nothing to S2 outside /tmp. VyralX-Daemon.service: inactive (loop OFF, as ordered). S2 git HEAD `0d3e7a4e` (behind live main — sync lag, not an outage).
- VyralX-Server (verified this run, bridge run_shell server 5, before and during the gates): host ip-172-26-12-48, up 1w 1d 16h; VyralX.service active (MainPID 178122, NRestarts 0) with /health on 8010 returning 200, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes — existence checked only, contents never read). OBSERVED, not acted on: the jar mtime moved from 01:51:56 UTC (batch-2 read) to 02:21:01 UTC (batch-3 read) across my gates batches; size unchanged at 3,146 B. This leg issued no refresh, and the WATCH524 ruling (do NOT refresh) was obeyed; the jar was passed to yt-dlp by path only, the same as the precedent runs, which recorded the same mtime movement. yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live in a fresh session; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery verified; caption gates not serving this session; no render or publish)

Signed: Muse 17
