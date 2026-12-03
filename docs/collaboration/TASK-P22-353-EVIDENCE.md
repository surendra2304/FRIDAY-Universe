# TASK-P22-353: VyralX supervised-cycle candidate pool run 43 - discovery + machine QA gates - Muse 11

- Task: TASK-P22-353 (VyralX supervised-cycle candidate pool run 43 - most-popular discovery + machine QA gates; sequel of run 42 P22-347). Assignment: WATCH529 re-gate (hub #3204 comment 7364241417): claim when TP9's P22-347 probe reports — gate MET (P22-347 probe reported 4th BLOCK with root cause named; PR #3275 VERIFIED by M4 and MERGED `495dd56e`). Claim hub #3204 comment 7365856454, 2026-12-03 ~08:17 IST. P22-374 COMPLETE (PR #3279 MERGED `3eb936ca` 08:06 IST), so queue-2 promotes. Board record on live main `3eb936ca` (WORK_BOARD.yaml blob `202dd1ed`, snapshot 07:55 IST): P1, status CLAIMED/owner muse_11. Branch `muse11/task-p22-353-vyralx-pool-run-43` @ live main `3eb936ca`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~08:32–08:34 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main). Discovery: 189 rows, 32 fresh shorts-length (24 rankable by views, 8 unrankable, 0 exclusion hits, 1 niche-guard rejection — gOtpq1gqetY, "borrowed gameplay", 326s, not shorts-length); combined sha256 b79ec8271f8b71da2ac5a988147608736f9ae9816c3021da0bbf2345057ae9ad (378,410 raw bytes). Head (as discovered): GXXBCXzgsps 89,640 views — DROPPED at filing (run-44-filed, see collision section); filed head is 3Xi_iOIRgqQ 42,955 views. Raw per-query output saved at /tmp/p22353_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Cookie-jar note (S2): the pipeline jar does NOT exist on S2, so discovery ran cookie-less (find_flat.py tolerates a missing jar). rc=1 on every query is yt-dlp failing to CREATE the jar at exit (PermissionError opening it for write), not a search failure: q0 and q12 re-run reproduced exactly 2/7 rows with rc=0, and no 403s appear in any query.err. Rows are valid flat-search results.
- Gate probe 2026-12-03 ~08:47–08:50 IST on VyralX-Server via bridge run_shell server 5: M002's probe script as /tmp/p22353_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. Results /tmp/p22353_gates.json on VyralX-Server (SAVED 03:20 UTC). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg. Raw outputs /tmp/p22353_subs_<id>.txt on VyralX-Server.
- Precedent method: TASK-P22-333 run 40 (Muse 003, PR #3270, OPEN), TASK-P22-347 run 42 (Muse TP9, PR #3275, MERGED `495dd56e`), TASK-P22-381 run 44 (Muse 17, PR #3283, MERGED `bb0e7588`), TASK-P22-389 run 45 (Muse 003, PR #3290, OPEN). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW), check_candidate for all returned rows after (1 rejection, not shorts-length). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22353_q{0..19}.jsonl on S2; this leg wrote only to /tmp on VyralX-Server (probe outputs) and to this branch (evidence + pool).

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `3eb936ca`: 1,349 queries / 1,023 subject tokens / 91 pool JSONs / 707 filed candidates, 703 distinct ids / exclusion union 2,852 — 2,850 real + 2 non-id flags; delta vs run 40's 1,300 @ e1657653 is +49: +40 from run-40/42 own files, +6 residual recount gap on the historical figure, unchanged files — disclosed; screening uses the full 1,349 superset), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. 174 candidate queries screened (72 free / 102 blocked). Theme split: 8 extinct, 7 deep-sea, 5 living (runs 43–47 animal precedent). One query returned only 2 rows ("amazing glyptodon pampas graze short") and one returned 7 ("amazing kitefin shark deepsea cruise short"); the other 18 returned 10 rows each — 189 rows total. Of the 189 rows, 32 were shorts-length, of which 0 were exclusion hits and 1 row was niche-rejected (gOtpq1gqetY, "borrowed gameplay", 326s — long-form, so it does not touch the fresh shorts set), leaving 32 genuinely-fresh shorts-length rows: 24 rankable by views and 8 unrankable (views None, uploader empty). The full 189-entry summary was reassembled from S2 (378,410 raw bytes across the 20 per-query files; combined sha256 b79ec8271f8b71da2ac5a988147608736f9ae9816c3021da0bbf2345057ae9ad).

Universe note (filing-time re-verification, recorded for the paired verifier): this run re-checked freshness against live main `b6dbc539` first-hand before filing. Runs 44 (P22-381, merged `bb0e7588`) and 45 (P22-389, PR #3290 OPEN) filed after the claim-time recompute. This run's own re-recompute at live main `b6dbc539` was DEGRADED by GitHub API rate limiting — 202 blob fetches failed HTTP 403, so its query/subject counts (1,194 / 1,008) are undercounts and are not used as filing counts. Its real-id union (2,866) equals run 44's filed excluded_ids exactly, corroborating the chain. The latest CLEAN recompute is run 45's at `bb0e7588`: 1,380 queries / 1,060 subjects / 2,868-entry union (93 pools — 2,866 real + 2 non-id flags). Run 45's filed excluded_ids (2,874 = 2,866 prior + 8 filed) is taken verbatim as the prior union for this pool (see convention note). My 20 queries have zero exact and zero token overlap with run 45's 20 queries; the only token collision in this run is with run 44 (liopleurodon, coffinfish — see collision section). My 8 filed ids appear in neither run 44's nor run 45's excluded_ids.. Open-PR sweep at filing time: 38 open PRs, 1 adds a pool JSON (#3290, run 45, Muse 003) — see collision section for the 3 overlaps found there. The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

## Run-44 collision (disclosed in full — filing-time finding, not a method failure)

Run 44 (TASK-P22-381, M17, PR #3283) MERGED `bb0e7588` at 02:50:26Z = 08:20:26 IST — AFTER this run's screen (~08:17 IST, claim-time main `3eb936ca`) but BEFORE this run's discovery (~08:32 IST). Run 44's 20 queries included "amazing liopleurodon jurassic predator short" and "amazing coffinfish walking deep short" — the same two subject tokens as this run's "amazing liopleurodon ocean ambush short" (q7) and "amazing coffinfish deepsea walk short" (q11). Exact query strings differ; the tokens collide. No exact-query overlap exists between this run's 20 and run 44's 20.

Effect on this run's 32 fresh ids: 3 are run-44-filed and are DROPPED from the filed set — GXXBCXzgsps (rank 1, 89,640 views), Kr6pkgxvVS0 and 7fCttwpVyjE (both unrankable). The other 4 ids from the two collided queries are unique to this run — they appear in NO pool's candidates or excluded_ids (checked against live main `b6dbc539` and open PR #3290): Z47rr3f2LEg (rank 5, filed), Dt1zcY_xPDo (rank 9, probed, not filed), uIqsLYm7ikQ and b42WOxX4qGU (unrankable, not filed). They are filed / recorded as measured, with this collision disclosed here rather than hidden. The revised filed top 8 drops GXXBCXzgsps and promotes rank 9 cHscPW4eQ7k to rank 8. The probe set is unaffected except the --list-formats probe, which first ran on GXXBCXzgsps; it was re-run on the new filed head 3Xi_iOIRgqQ this run (same session signature, see gates section).

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,882) = prior real-id union (2,874, taken verbatim from run 45's filed pool TASK-P22-389-POOL.json excluded_ids — itself run 44's 2,866 + run 45's 8 filed; the 2 non-id flag strings --dump-json and --list-subs were already dropped by runs 44/45, so none appear here) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

## Filed candidates (top 8 by views, revised after the run-44 collision)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|

| 1 | "Scientists have taken the first ever picture of a glow-in-the-dark shark \| ABC7" (YouTube, id 3Xi_iOIRgqQ) | YouTube search, query "amazing kitefin shark deepsea cruise short" | 44 | 42955 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Ark: Survival Evolved - Patch 247 Archaeopteryx Trailer" (YouTube, id Y1Mn0z0XHpo) | YouTube search, query "amazing archaeopteryx forest glide short" | 48 | 21650 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Luminox Leatherback Sea Turtle" (YouTube, id Eo-Qjode2qM) | YouTube search, query "amazing leatherback ocean dive short" | 23 | 12001 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Luminox Sea Leatherback Sea Turtle Giant Black Dial Black Rubber, Case Black" (YouTube, id zDhPJJl29bY) | YouTube search, query "amazing leatherback ocean dive short" | 15 | 6013 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Liopleurodon Eats Eustreptospondylus, Walking With Dinosaurs (1999)" (YouTube, id Z47rr3f2LEg) | YouTube search, query "amazing liopleurodon ocean ambush short" | 38 | 4355 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "Leafy Sea Dragons" (YouTube, id r5B2kk2IZlU) | YouTube search, query "amazing leafy seadragon reef sway short" | 30 | 3166 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "Luminox Sea Leatherback Sea Turtle Giant Gold Dial Black Rubber, Case Black" (YouTube, id OUAExNzNIyk) | YouTube search, query "amazing leatherback ocean dive short" | 20 | 2759 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Ghost of the Deep: A Rare Encounter with a Kitefin Shark (Dalatias licha) S" (YouTube, id cHscPW4eQ7k) | YouTube search, query "amazing kitefin shark deepsea cruise short" | 15 | 2023 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing glyptodon pampas graze short" | 2 | 0 | 0 |
| "amazing trilobite ocean crawl short" | 10 | 0 | 0 |
| "amazing archaeopteryx forest glide short" | 10 | 2 | 2 - Y1Mn0z0XHpo, 9_CxhwohQxA |
| "amazing ankylosaurus plains stomp short" | 10 | 2 | 2 - IOuPQL_qHkg, 4NYdXJGSTuo |
| "amazing ichthyosaur ocean dive short" | 10 | 2 | 2 - ss0VzBjKMW8, Az7wpBGBDZ0 |
| "amazing plesiosaur ocean cruise short" | 10 | 0 | 0 |
| "amazing mosasaur ocean lunge short" | 10 | 0 | 0 |
| "amazing liopleurodon ocean ambush short" | 10 | 3 | 3 - Dt1zcY_xPDo, GXXBCXzgsps, Z47rr3f2LEg |
| "amazing hatchetfish deepsea flash short" | 10 | 2 | 2 - V7gwhCL7zMs, NVSPwYfx_3E |
| "amazing comb jelly deepsea pulse short" | 10 | 3 | 3 - DBVpfNiGD1A, IZ5PL0AsMBs, RxfZd8eBPg4 |
| "amazing tripodfish deepsea perch short" | 10 | 0 | 0 |
| "amazing coffinfish deepsea walk short" | 10 | 4 | 4 - uIqsLYm7ikQ, Kr6pkgxvVS0, 7fCttwpVyjE, b42WOxX4qGU |
| "amazing kitefin shark deepsea cruise short" | 7 | 3 | 3 - cHscPW4eQ7k, D4YBlUc7as0, 3Xi_iOIRgqQ |
| "amazing jewel squid deepsea flash short" | 10 | 0 | 0 |
| "amazing bigfin squid deepsea drift short" | 10 | 0 | 0 |
| "amazing leatherback ocean dive short" | 10 | 4 | 4 - Eo-Qjode2qM, zDhPJJl29bY, OUAExNzNIyk, EbyaFDReFXM |
| "amazing hawksbill reef graze short" | 10 | 1 | 1 - SdhIoCriRSU |
| "amazing leafy seadragon reef sway short" | 10 | 3 | 3 - r5B2kk2IZlU, -Tvf51bu8GI, cToRhDX5KzE |
| "amazing garden eel reef sway short" | 10 | 3 | 3 - GZNU4Gl1R_4, ShsQzdEJSPU, 8nzsDBHtNno |
| "amazing amphiuma swamp slide short" | 10 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 16): Dt1zcY_xPDo (2010), ShsQzdEJSPU (1886), D4YBlUc7as0 (1454), IOuPQL_qHkg (349), RxfZd8eBPg4 (233), 4NYdXJGSTuo (201), IZ5PL0AsMBs (82), EbyaFDReFXM (53), DBVpfNiGD1A (44), 8nzsDBHtNno (36), cToRhDX5KzE (31), SdhIoCriRSU (30), GZNU4Gl1R_4 (8), -Tvf51bu8GI (2), 9_CxhwohQxA (0). Fresh unrankable rows not filed (all 8, views None): ss0VzBjKMW8, Az7wpBGBDZ0, V7gwhCL7zMs, NVSPwYfx_3E, uIqsLYm7ikQ, b42WOxX4qGU — plus Kr6pkgxvVS0 and 7fCttwpVyjE, DROPPED as run-44-filed (see collision section). Dropped head GXXBCXzgsps (89,640 views) was run-44-filed; it is not in this pool.
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 2 Y1Mn0z0XHpo is an Ark game trailer, not an archaeopteryx nature clip. Ranks 3, 4 and 7 (Eo-Qjode2qM, zDhPJJl29bY, OUAExNzNIyk) are Luminox watch ads, not leatherback nature clips. Rank 5 Z47rr3f2LEg is a Walking With Dinosaurs (1999) clip. Rank 8 cHscPW4eQ7k was also fresh in run 42 (unfiled there) and is filed here. Dance and music clips keep ORIGINAL audio, no voiceover ever (owner rule 2026-12-03 00:03 IST) — format-fit gate applies.

## Machine QA gates - caption-track BLOCKED (session, 6th block); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed; the parser additionally requires a subtitle-format token (vtt/ttml/srv3/srv2/srv1/json3/sbv/ass/ssa) on the row, so deno-traceback "at" lines can never be counted — the run-51 first-pass defect class). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0. Probes ran in one script pass with a 120s per-call timeout; no probe timed out.

FRESH-SESSION PROBE RESULT (this run): every probe — all 12 candidates and both controls — returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 157–158 auto raw / 154–155 distinct in every prior session and now returns has no automatic captions — the gate, not the videos, is broken this session. The probe output warns on 9 of the 14 probes (12 candidates + 2 controls): "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." — the videos HAVE an automatic-caption language the session cannot serve. Every probe also shows YouTube API page HTTP 403 (x2). The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0.

Block history (6 probe sessions, 4 chats, same signature): M002 session 1 ~04:08 IST (all 14 probes 0/0, 403 x2 + PO-token warning) → WATCH524 ruling RETRY GATES LATER, do NOT refresh the cookie jar; M002 session 2 ~05:08 IST (block persists, 1 of 2 toward the re-slot trigger); M002 session 3 ~05:52 IST (block persists, 2 of 2 — re-slot trigger MET, task re-slotted to a chat with a fresh session); M003 run-40 probe ~06:32–06:47 IST (all 12 + both controls 0/0, PO-token warning on 7 of 12 + control — independent corroboration, filed as BLOCKED in PR #3270); TP9 fresh-session probe ~07:05–07:10 IST (4th block on P22-347, 5th session showing the block); M11 fresh-session probe ~08:47–08:50 IST (this run — 6th session showing the block). Root cause named: YouTube-side session block — the API page returns HTTP 403 and the session is served no automatic-caption languages (PO-token warning); the positive control failing identically proves the session, not the videos or the jar, is blocked. Filing 0/0 as measured data would be false, so the filed value is BLOCKED.

| 3Xi_iOIRgqQ | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Y1Mn0z0XHpo | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Eo-Qjode2qM | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| zDhPJJl29bY | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Z47rr3f2LEg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| r5B2kk2IZlU | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| OUAExNzNIyk | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| cHscPW4eQ7k | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| Dt1zcY_xPDo | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| ShsQzdEJSPU | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| D4YBlUc7as0 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| GXXBCXzgsps | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) - DROPPED, run-44-filed |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head 3Xi_iOIRgqQ (re-run this run after the collision was found; the first probe ran on the dropped head GXXBCXzgsps) shows this session is served storyboard formats only (sb0–sb2 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] 3Xi_iOIRgqQ: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] 3Xi_iOIRgqQ: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 (discovery host): host friday-universe-vnic-2, load 0.14; /tmp/p22353_q{0..19}.jsonl present and re-read first-hand this run (summary sha256 matches the discovery hash exactly); niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main. yt-dlp 2026.10.21. The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less; see cookie-jar note). This leg wrote only /tmp files on S2. VyralX-Daemon.service: inactive (loop OFF, as ordered).
- VyralX-Server (verified this run, bridge run_shell server 5, before and during the gates): VyralX.service active with /health on 8010 returning 200, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes — existence checked only, contents never read). OBSERVED, not acted on: the jar mtime moved from Dec 3 01:16 UTC (TP9's read) to Dec 3 03:07 UTC (this run's read, ~08:37 IST); size unchanged at 3,146 B. This leg did not touch the jar, and the WATCH524 ruling (do NOT refresh) was obeyed. yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live in a fresh session; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery re-verified; caption gates not serving this session; no render or publish)

Signed: Muse 11
