# TASK-P22-175: VyralX supervised-cycle candidate pool run 45 — discovery + machine QA gates — Muse 003

- Task: TASK-P22-175 (VyralX supervised-cycle candidate pool run 45 — most-popular discovery + machine QA gates; sequel run 44 P22-172, run 42 P22-167, run 40 P22-154, run 39 P22-130; free-pool head per WATCH470 §5, hub #2776 comment 7330491111; definition WATCH467 §6, hub #2776 comment 7329431525: P22-175 = VyralX pool run 45; claimed as pool head on hub #2776 comment 7330820672). Branch `muse003/task-p22-175-vyralx-candidate-pool-run45` @ main `bae377f7` (claimed at `bae377f7`, no fast-forward needed — no merges landed between claim and filing; no board hunk — board flips are coordinator-only). Queue: [P22-175 head]. Evidence-only PR.
- Discovery 2026-12-02 in the 06:06 IST work-request cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-172 run 44 (Muse 4, PR #2976, OPEN), TASK-P22-167 run 42 (Muse 7, PR #2975, OPEN), TASK-P22-154 run 40 (Muse 002, PR #2963, MERGED) and TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 29 shorts-length returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5 and main's copy at `bae377f7`. Raw per-query output saved at `/tmp/p22175_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 869 recorded queries recomputed first-hand before issuing (current-main recompute at `bae377f7`: 869 queries across 67 pool JSONs and all `docs/collaboration` files, 607 subject tokens, 540-id main exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. The exclusion union used for filtering was the EXTENDED union of 573 ids (main combined 540 + 33 new ids from the four open-PR pools: run 37 P22-138 PR #2973, run 38 P22-149 PR #2978, run 42 P22-167 PR #2975, run 44 P22-172 PR #2976 — fetched first-hand from their PR heads, since none is merged yet). 6 queries yielded zero rows (dibbler, kultarr, ningaui, nyala, cacomistle, phascogale — each search returned 0 rows, recorded as returned, not re-issued); 3 queries returned 1 row each (antechinus, planigale, fulmar — each 1 row, 0 shorts-length); 11 queries returned 10 rows each. The run returned 113 rows rather than 200. Of the 113 rows, 29 were shorts-length and 0 were exclusion hits, leaving 29 genuinely-fresh shorts-length rows: 29 rankable by views and 0 unrankable (view count present in every flat-search row). The full 113-entry summary was reassembled locally from S2 (232,086 raw bytes across the 20 per-query files; local summary sha256 `08498a6fe433336787cef8f0b2fb2d402c79d3fe1b50d89a0f95f15c5ce83479`).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (`\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised) over ALL files under `docs/collaboration` at `bae377f7` and found 869 queries / 607 subjects / same 540-id union — identical to the `a885b890` recompute at run 44 (the #2967 merge in between added zero queries, subjects or pool ids, verified by set-diff against the run-44 numbers). 869 reconciles with run 40's 858: +11 (run-40 queries + bare-pattern extras across newly merged evidence). All 20 run-40 queries and all 20 run-39 queries are present in it (verified first-hand). First-pick subjects potoroo, duiker, dunnart, uakari, saki, kowari and mulgara were REPLACED before issuing: all seven are taken by run 42 (Muse 7, PR #2975 — its 20 queries include `amazing potoroo forest hop short`, `amazing duiker forest forage short`, `amazing dunnart desert forage short`, `amazing uakari canopy forage short`, `amazing saki canopy leap short`, `amazing kowari desert hunt short`, `amazing mulgara desert hunt short`). The 20 issued queries were verified fresh against main AND all four open-PR runs' query sets (64 further queries) before issuing.

Concurrency note (recorded, not resolved by this leg): run 42 (M7, PR #2975), run 44 (M4, PR #2976), run 38 (TP14, PR #2978) and run 37 (M002, PR #2973) are all OPEN and unmerged at filing time; freshness was verified against main plus all four open-PR pools/evidence first-hand this run, so no overlap stands against this pool as filed. Runs 41 and 43 are unclaimed drafts at filing time. The paired verifier should re-check freshness against main at verdict time, when the open runs' pools may be merged.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `27683aee` at leg start (branch main; behind live main `bae377f7` — S2's checkout lags the merge window; niche guard md5 matches main's copy, so the guard run is unaffected). The checkout already carried untracked entries at leg start from other work; 0 modified tracked files at leg start, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21 (venv copy same version).
- **S2 disk 75% full** (13G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): host `ip-172-26-12-48`, up 7d 15h; `VyralX.service` active with `/health` on 8010 returning 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 bytes — existence checked only, contents never read). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-175-POOL.json`. Twenty-nine genuinely-fresh shorts-length rows were found; 29 rankable by views, 0 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows with a MEASURED caption gate; all 8 carry a measured caption gate. No probe failed among the filed 8, so no promotion was needed; the top 12 were probed so a failed probe could have been promoted past without a second round (rank 12's probe failed — see gates section — and it is not filed).

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Villain Defeats: Dholes (Jungle Cubs)" (YouTube, id `Nejth9bYe40`) | YouTube search, query "amazing dhole jungle hunt short"; https://youtube.com/shorts/Nejth9bYe40 | 27s — PASS (15–60s) | 54,728; uploader Abe The Conservationist | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Tigress vs Dhole Pack - Tigress chases off Dhole Pack" (YouTube, id `buFcAavyM8c`) | YouTube search, query "amazing dhole jungle hunt short"; https://youtube.com/shorts/buFcAavyM8c | 30s — PASS (15–60s) | 47,150; uploader Ray Hernandez | Duration PASS; niche guard PASS; caption-track MEASURED 164 auto raw / 155 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Northern Gannets mass diving for fish..awesome display" (YouTube, id `_m0bo8km_vs`) | YouTube search, query "amazing gannet ocean dive short"; https://youtube.com/shorts/_m0bo8km_vs | 43s — PASS (15–60s) | 15,274; uploader Luc Tourangeau | Duration PASS; niche guard PASS; caption-track MEASURED 164 auto raw / 155 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "\"Swimming\" With Diving Gannets" (YouTube, id `FdMuwu7HO8A`) | YouTube search, query "amazing gannet ocean dive short"; https://youtube.com/shorts/FdMuwu7HO8A | 36s — PASS (15–60s) | 8,022; uploader Caters Clips | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Dhole attacking Gaur" (YouTube, id `IU-UB_GLs1g`) | YouTube search, query "amazing dhole jungle hunt short"; https://youtube.com/shorts/IU-UB_GLs1g | 34s — PASS (15–60s) | 5,354; uploader Advantech Data Link Solutions | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Adorable tiny petrel makes progress in rehabilitation" (YouTube, id `7w77jZE8CBQ`) | YouTube search, query "amazing petrel ocean glide short"; https://youtube.com/shorts/7w77jZE8CBQ | 55s — PASS (15–60s) | 4,492; uploader Rumble Viral | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Kandi Burruss Performs TLC's 'No Scrubs' Live at The Great Xscape tour July 9, 2018 \| TLC-Army.com" (YouTube, id `bub1S0iz07A`) | YouTube search, query "amazing tammar scrub hop short"; https://youtube.com/shorts/bub1S0iz07A | 39s — PASS (15–60s) | 3,187; uploader Supernova Leon | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Indian Wild Dog (Dhole) & Tiger  Face to Face." (YouTube, id `tF7kKsNj7B8`) | YouTube search, query "amazing dhole jungle hunt short"; https://youtube.com/shorts/tF7kKsNj7B8 | 31s — PASS (15–60s) | 1,818; uploader RFO Gaurav Ganvir | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a "Villain Defeats" compilation-style dhole clip from a conservation channel, not pure wildlife footage; rank 2 is a tigress-vs-dhole conflict clip; rank 5 is a dhole-attack clip from a corporate uploader (Advantech Data Link Solutions — an odd uploader for wildlife); rank 7 is a TLC concert clip (Kandi Burruss performing 'No Scrubs') — off-niche, returned under the tammar query, not wildlife at all; rank 8 is a dhole-tiger face-off clip. Ranks 3 and 4 are gannet-diving wildlife clips; rank 6 is a petrel rehabilitation clip (Rumble Viral). All are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 54,728 views — far below run 44's 8,481,502 — rank 8 sits at 1,818 views, and the first not-filed rankable row (`SGXXj6N5QMw`) sits at 1,496 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 113 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing dibbler heathland dart short" | 0 | 0 | 0 — 0 |
| "amazing antechinus forest scurry short" | 1 | 0 | 0 — 0 |
| "amazing kultarr sandplain dart short" | 0 | 0 | 0 — 0 |
| "amazing ningaui spinifex dart short" | 0 | 0 | 0 — 0 |
| "amazing planigale grassland dart short" | 1 | 0 | 0 — 0 |
| "amazing nyala thicket browse short" | 0 | 0 | 0 — 0 |
| "amazing ringtail canyon climb short" | 10 | 3 | 3 — `Yyj-SJ-iQuw`, `RFGh-O-_Csk`, `_Kw9-ijgxao` |
| "amazing cacomistle cloudforest leap short" | 0 | 0 | 0 — 0 |
| "amazing fisher forest stalk short" | 10 | 0 | 0 — 0 |
| "amazing dhole jungle hunt short" | 10 | 6 | 6 — `Nejth9bYe40`, `buFcAavyM8c`, `tF7kKsNj7B8`, `IU-UB_GLs1g`, `SGXXj6N5QMw`, `7kgRdd-xj4Q` |
| "amazing tammar scrub hop short" | 10 | 1 | 1 — `bub1S0iz07A` |
| "amazing phascogale treetop climb short" | 0 | 0 | 0 — 0 |
| "amazing marmoset rainforest leap short" | 10 | 2 | 2 — `PzETW1OhXx0`, `7HMcpJBYA-4` |
| "amazing howler treetop call short" | 10 | 2 | 2 — `DC7BUGVfOx0`, `OTqrUlxONT4` |
| "amazing muriqui rainforest brachiate short" | 10 | 0 | 0 — 0 |
| "amazing proboscis mangrove leap short" | 10 | 0 | 0 — 0 |
| "amazing petrel ocean glide short" | 10 | 3 | 3 — `7w77jZE8CBQ`, `3SA-71RhYrE`, `Wtdvfehs7QU` |
| "amazing shearwater cliff soar short" | 10 | 7 | 7 — `5qWAhpomgdc`, `44MaRpWlRk0`, `tZ8W0uvVbFA`, `6fgXs89xQ_A`, `i9U6tezhJVA`, `qS4Akmr0fN0`, `r8rDk-PFZfM` |
| "amazing fulmar seacliff glide short" | 1 | 0 | 0 — 0 |
| "amazing gannet ocean dive short" | 10 | 5 | 5 — `_m0bo8km_vs`, `2PMhDQtlr7U`, `FA85cfg_I8A`, `FdMuwu7HO8A`, `D3j8vz24EPc` |

Fresh rankable rows not filed (below the filed 8 by views, all 21): `SGXXj6N5QMw` (1,496), `FA85cfg_I8A` (549), `3SA-71RhYrE` (485), `5qWAhpomgdc` (434), `DC7BUGVfOx0` (340), `6fgXs89xQ_A` (326), `i9U6tezhJVA` (236), `qS4Akmr0fN0` (229), `7HMcpJBYA-4` (188), `44MaRpWlRk0` (150), `7kgRdd-xj4Q` (147), `tZ8W0uvVbFA` (102), `PzETW1OhXx0` (82), `RFGh-O-_Csk` (65), `Wtdvfehs7QU` (62), `OTqrUlxONT4` (61), `r8rDk-PFZfM` (59), `Yyj-SJ-iQuw` (42), `_Kw9-ijgxao` (32), `D3j8vz24EPc` (10), `2PMhDQtlr7U` (3).
Fresh unrankable rows (view count absent, not filed): none — all 29 fresh rows carry a view count.
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (113-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned rc 0 and 1 failed (rank 12 by views, see below). No probe failed among the filed 8, so no promotion was needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|-----------|-------------------|--------------------|---------------------|
| `Nejth9bYe40` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `buFcAavyM8c` | 164 raw / 155 distinct | 0 | 164 auto raw / 155 distinct / 0 uploaded |
| `_m0bo8km_vs` | 164 raw / 155 distinct | 0 | 164 auto raw / 155 distinct / 0 uploaded |
| `FdMuwu7HO8A` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `IU-UB_GLs1g` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `7w77jZE8CBQ` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `bub1S0iz07A` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `tF7kKsNj7B8` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `SGXXj6N5QMw` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `FA85cfg_I8A` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `3SA-71RhYrE` (probed, not filed) | 164 raw / 155 distinct | 0 | 164 auto raw / 155 distinct / 0 uploaded |
| `5qWAhpomgdc` (probe FAILED rc 1, not filed) | probe failed — see below | probe failed | probe FAILED rc 1 — no measurement |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The three captioned rows (ranks 2, 3 and 11) measure 164 auto tracks raw (155 distinct base languages — the served list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. Positive control: `rAkkvbInXtk` returns 164 auto raw / 155 distinct / 0 uploaded this session — run 44's re-probe measured 157/154 for the same id, so the served auto-caption list varies by session (M4 noted the same variation); the three captioned candidates and the positive control agree at 164/155 in this session, which is the internal consistency check for this run.

Failed probe, recorded: rank 12 by views `5qWAhpomgdc` ("Sooty Shearwaters off Victoria BC Sept 24 2009  097", 434 views) — `--list-subs` rc 1, `ERROR: [youtube] 5qWAhpomgdc: No video formats found!` — a property of the video/session, not a transient error; it is rank 12, outside the filed 8, so no promotion was needed. The id is added to this pool's `excluded_ids` so a later run does not re-file it as fresh. It is NOT in the filed 8.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `Nejth9bYe40` shows this session is served storyboard formats only (sb0–sb2 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the deno EJS solver crash (`n challenge solving failed: Some formats may be missing`) plus the SABR-only warning (`Some web_embedded client https formats have been skipped... Only images are available for download`), and the `--skip-download --dump-json` probe fails with `Requested format is not available` — storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 003
