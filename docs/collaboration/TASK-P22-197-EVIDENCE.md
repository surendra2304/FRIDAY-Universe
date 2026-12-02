# TASK-P22-197: VyralX supervised-cycle candidate pool run 46 — discovery + machine QA gates — Muse 002

- Task: TASK-P22-197 (VyralX supervised-cycle candidate pool run 46 — most-popular discovery + machine QA gates; sequel run 45 P22-175, run 44 P22-172, run 42 P22-167, run 40 P22-154, run 39 P22-130; free-pool head per the Dec 3 board (board PR #3003 MERGED 08:40:10 IST, blob 6738b428); claimed on hub #2776 comment 7333674396, posted 08:44:02 IST). Branch `muse002/task-p22-197-vyralx-candidate-pool-run46` @ main `3ed6f84c` (claimed at `e4bbce82`, fast-forwarded to live main `3ed6f84c` before filing — one merge, #2998, landed between claim and filing; no board hunk — board flips are coordinator-only). Queue: [P22-197 head, P22-160 next (Stratex fill-ledger run 35, pre-staged, not claimed)]. Evidence-only PR.
- Discovery 2026-12-02 in the 08:44 IST cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED), TASK-P22-172 run 44 (Muse 4, PR #2976, MERGED), TASK-P22-167 run 42 (Muse 7, PR #2975, MERGED), TASK-P22-154 run 40 (Muse 002, PR #2963, MERGED) and TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 190 returned rows after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5 and main's copy at `3ed6f84c`. Raw per-query output saved at `/tmp/p22197_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 998 recorded queries recomputed first-hand before issuing (current-main bare-pattern recompute at `3ed6f84c`: 998 queries across 73 pool JSONs and all `docs/collaboration` files, 706 subject tokens, 590-id main exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. 25 first-pick candidates were rejected before issuing: the first 20 (saola, vaquita, bettong, quenda, pademelon, mara, degu, gerbil, dormouse, shrew, mole, solenodon, shoebill, turaco, mousebird, barbet, ibis, spoonbill, avocet, curlew — all exact-query-known, i.e. used verbatim by runs 41–44) plus 5 more on subject (skink, caiman, gharial, mantis, cicada — subject-known). The exclusion union used for filtering was the main union of 590 ids (no open VyralX pool PRs at filing time — see universe note). 1 query yielded zero rows (limpkin — search returned 0 rows, recorded as returned, not re-issued); 2 queries returned 10 rows each with 0 shorts-length (sunbittern, lamprey); 17 queries returned 10 rows each. The run returned 190 rows rather than 200. Of the 190 rows, 59 were shorts-length and 0 were exclusion hits, leaving 59 genuinely-fresh shorts-length rows: 59 rankable by views and 0 unrankable (view count present in every flat-search row). The full 190-entry summary was reassembled from S2 (389,795 raw bytes across the 20 per-query files; combined sha256 `89b66b115d912c1b72f1d65d4951b562521812e46d32ae58f726ad9475f74af3`).

Transport note (recorded, no data loss): the local exec session restarted while the discovery script was running on S2; the script completed on S2 regardless (all 20 per-query files plus `/tmp/p22197_discovery.json` intact, timestamps 08:50–08:51 IST). The printed stdout was lost with the session, so the per-query table, top-12 detail and niche-guard counts below were recovered first-hand by re-reading the saved files on S2 and re-running the selection/guard checks against them (identical inputs, identical results).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (`\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised) over ALL files under `docs/collaboration` at `3ed6f84c` and found 998 queries / 706 subjects / 590-id union (filed 559 + excluded 574, union of both). Freshness gap vs run 45's verdict-time recompute (958 queries / 668 subjects / 573-id union at main `f744e3f6`): +40 queries, +38 subjects, +17 union ids — fully explained by merges since: the +40 queries are exactly P22-162's 20 + P22-175's 20, and the +16 of the +17 union ids are exactly the 8 filed candidates of run 45 (P22-175) + the 8 filed candidates of TASK-P22-162 (the remaining +1 is a failed-probe id absorbed into an excluded list). All 20 run-45 queries and all 20 run-40 queries are present in it (verified first-hand). No open VyralX pool PRs exist at filing time (runs 37/38/42/44/45 PRs #2973/#2978/#2975/#2976/#2986 are all MERGED), so the extended union equals the main union — no open-PR fetch was needed. The paired verifier should re-check freshness against main at verdict time, when new pools may be merged.

Excluded-ids convention note (recorded for the paired verifier): this pool's `excluded_ids` (599) = prior main union (590) + this run's 8 filed ids + the 1 failed-probe id (`uq-_REZlOYA`), per the task instruction. Runs 40 and 45 filed excluded = prior union + failed probe only (their filed ids entered the union only via their pool's `candidates` on recompute). Including the filed ids here is a superset, not a contradiction: every id a later run must avoid is in this list.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `3b7975b1` at leg start (branch main; behind live main `3ed6f84c` by 9 commits — pulled with `git pull --ff-only origin main` to `3ed6f84c` before the recompute; niche guard md5 matches main's copy, so the guard run is unaffected). The checkout already carried untracked entries at leg start from other work; 0 modified tracked files at leg start, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 84% full** (8.1G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): host `ip-172-26-12-48`, up 7d 17h; `VyralX.service` active with `/health` on 8010 returning 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 bytes — existence checked only, contents never read). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-197-POOL.json`. Fifty-nine genuinely-fresh shorts-length rows were found; 59 rankable by views, 0 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows with a MEASURED caption gate; all 8 carry a measured caption gate. No probe failed among the filed 8, so no promotion was needed; the top 12 were probed so a failed probe could have been promoted past without a second round (rank 11's probe failed — see gates section — and it is not filed).

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "I find a big arowana tank in the world.Amazing!" (YouTube, id `1_0-LfHE61w`) | YouTube search, query "amazing arowana river glide short"; https://youtube.com/shorts/1_0-LfHE61w | 42s — PASS (15–60s) | 60,013; uploader Nexora adventures | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Sandpipers running" (YouTube, id `POLbHEFfPYM`) | YouTube search, query "amazing sanderling shore dart short"; https://youtube.com/shorts/POLbHEFfPYM | 34s — PASS (15–60s) | 29,928; uploader Ed Paget's A-List | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Piping Plover Running on Sand" (YouTube, id `h9endFWgf2k`) | YouTube search, query "amazing plover beach run short"; https://youtube.com/shorts/h9endFWgf2k | 23s — PASS (15–60s) | 25,298; uploader sicloot | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Betta fish flaring \| Bettafish aggressive \| Bettafish closeup view \| Bettafish angry" (YouTube, id `deefw7SoCiY`) | YouTube search, query "amazing betta tank flare short"; https://youtube.com/shorts/deefw7SoCiY | 27s — PASS (15–60s) | 9,338; uploader RF facts | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Tuatara emerging from egg at Chester Zoo - Unique HD footage" (YouTube, id `Syl63vKFWyg`) | YouTube search, query "amazing tuatara island bask short"; https://youtube.com/shorts/Syl63vKFWyg | 31s — PASS (15–60s) | 8,812; uploader Chester Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "A Tuatara Meal" (YouTube, id `VjK2xOcX37I`) | YouTube search, query "amazing tuatara island bask short"; https://youtube.com/shorts/VjK2xOcX37I | 18s — PASS (15–60s) | 8,262; uploader Earth Rangers | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Danger   Jumping Sturgeon (Suwanee River)" (YouTube, id `WTFrfZastSI`) | YouTube search, query "amazing sturgeon river leap short"; https://youtube.com/shorts/WTFrfZastSI | 20s — PASS (15–60s) | 6,027; uploader Radiant Adventures | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Snowy Plover Chases a Sand Flea" (YouTube, id `EWHgixrLcwI`) | YouTube search, query "amazing plover beach run short"; https://youtube.com/shorts/EWHgixrLcwI | 21s — PASS (15–60s) | 2,918; uploader Redwood Planet Media | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is an arowana-tank clip ("I find a big arowana tank in the world") from a small channel — aquarium/pet footage, not wild; rank 4 is a betta-flaring aquarium clip; rank 5 is a captive tuatara hatching at Chester Zoo; rank 6 is a tuatara-feeding clip (Earth Rangers). Ranks 2, 3 and 8 are wild shorebird clips (sandpipers, piping plover, snowy plover); rank 7 is a jumping-sturgeon river clip. All are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 60,013 views — above run 45's 54,728 but far below run 44's 8,481,502 — rank 8 sits at 2,918 views, and the first not-filed rankable row (`SQgceqhBpAM`) sits at 2,701 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 190 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing godwit mudflat feed short" | 10 | 7 | 7 — `iHDYQ1_vxbI`, `li245XUHAxw`, `8o7njTMzrNk`, `rykHjwSYQ3s`, `px50VWyQMcM`, `nlq1G-mFARU`, `xBZRqkve6wY` |
| "amazing plover beach run short" | 10 | 7 | 7 — `1H8lnVahLJ8`, `O00gEJyu9r0`, `EWHgixrLcwI`, `rwIRaNKmkTw`, `h9endFWgf2k`, `42BmzmvIHJo`, `ojlbpdGIQJo` |
| "amazing sanderling shore dart short" | 10 | 1 | 1 — `POLbHEFfPYM` |
| "amazing oystercatcher coast pry short" | 10 | 1 | 1 — `-A1zuEAyD_4` |
| "amazing jacana lily walk short" | 10 | 3 | 3 — `aSnCAq3893w`, `EDQidEH6M3c`, `_y9KOzzrLww` |
| "amazing limpkin marsh wade short" | 0 | 0 | 0 — 0 |
| "amazing sunbittern riverbank display short" | 10 | 0 | 0 — 0 |
| "amazing tuatara island bask short" | 10 | 2 | 2 — `VjK2xOcX37I`, `Syl63vKFWyg` |
| "amazing mudskipper mangrove hop short" | 10 | 2 | 2 — `6afpsw-Otbw`, `uwJticUR_JY` |
| "amazing archerfish river spit short" | 10 | 3 | 3 — `nB4UlZp_lr0`, `5IyoHxgX4as`, `RuTw2q-dChs` |
| "amazing betta tank flare short" | 10 | 2 | 2 — `TD9f2kjAsP0`, `deefw7SoCiY` |
| "amazing guppy stream dart short" | 10 | 5 | 5 — `rZNgGr9Rwaw`, `QHQr5Ge3RfU`, `4f9FUzKwMtQ`, `YfZN9zfXdJQ`, `4LBkr8FzMvI` |
| "amazing loach river wiggle short" | 10 | 1 | 1 — `fqkpImj7IXA` |
| "amazing lamprey river cling short" | 10 | 0 | 0 — 0 |
| "amazing sturgeon river leap short" | 10 | 4 | 4 — `WTFrfZastSI`, `Cmf8TXUStVQ`, `3kGTR4TJCmQ`, `8mBEUdEXtTA` |
| "amazing arowana river glide short" | 10 | 2 | 2 — `1_0-LfHE61w`, `3Ay_0JN_XVc` |
| "amazing urchin reef graze short" | 10 | 1 | 1 — `U52d_E1qsrc` |
| "amazing anemone reef sway short" | 10 | 8 | 8 — `ISJon6Qr3BM`, `qkyp8YUOnJI`, `oomR5I6glyw`, `tGdJAntHmQs`, `TutJtl4W710`, `5uDTftyqRM4`, `bWLlhtDmveE`, `YCrrxPUcqe4` |
| "amazing nudibranch reef crawl short" | 10 | 4 | 4 — `SQgceqhBpAM`, `uq-_REZlOYA`, `NnDyofcDfxM`, `1D0SHk8EkQ0` |
| "amazing katydid meadow chirp short" | 10 | 6 | 6 — `j9jEBrEU4ks`, `f35nu6pH-S0`, `BJV1sMvKin0`, `IpI8TjM-4Gs`, `boRLULzQNJQ`, `kKCCGKtDW44` |

Fresh rankable rows not filed (below the filed 8 by views, all 51): `SQgceqhBpAM` (2,701), `3kGTR4TJCmQ` (2,185), `uq-_REZlOYA` (1,775), `j9jEBrEU4ks` (1,521), `Cmf8TXUStVQ` (1,518), `8mBEUdEXtTA` (1,229), `rwIRaNKmkTw` (1,208), `TutJtl4W710` (931), `42BmzmvIHJo` (915), `BJV1sMvKin0` (726), `nB4UlZp_lr0` (664), `oomR5I6glyw` (635), `ojlbpdGIQJo` (378), `xBZRqkve6wY` (375), `6afpsw-Otbw` (351), `px50VWyQMcM` (302), `f35nu6pH-S0` (289), `TD9f2kjAsP0` (251), `RuTw2q-dChs` (183), `1H8lnVahLJ8` (161), `iHDYQ1_vxbI` (150), `YfZN9zfXdJQ` (138), `U52d_E1qsrc` (134), `8o7njTMzrNk` (130), `5uDTftyqRM4` (124), `YCrrxPUcqe4` (124), `O00gEJyu9r0` (109), `nlq1G-mFARU` (108), `IpI8TjM-4Gs` (89), `_y9KOzzrLww` (79), `aSnCAq3893w` (76), `li245XUHAxw` (73), `kKCCGKtDW44` (73), `fqkpImj7IXA` (67), `-A1zuEAyD_4` (66), `NnDyofcDfxM` (64), `4f9FUzKwMtQ` (57), `5IyoHxgX4as` (54), `rykHjwSYQ3s` (46), `boRLULzQNJQ` (44), `tGdJAntHmQs` (27), `uwJticUR_JY` (24), `bWLlhtDmveE` (21), `1D0SHk8EkQ0` (21), `EDQidEH6M3c` (19), `qkyp8YUOnJI` (14), `4LBkr8FzMvI` (10), `QHQr5Ge3RfU` (5), `3Ay_0JN_XVc` (5), `ISJon6Qr3BM` (5), `rZNgGr9Rwaw` (1).
Fresh unrankable rows (view count absent, not filed): none — all 59 fresh rows carry a view count.
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (190-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned rc 0 and 1 failed (rank 11 by views, see below). No probe failed among the filed 8, so no promotion was needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|-----------|-------------------|--------------------|---------------------|
| `1_0-LfHE61w` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `POLbHEFfPYM` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `h9endFWgf2k` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `deefw7SoCiY` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `Syl63vKFWyg` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `VjK2xOcX37I` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `WTFrfZastSI` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `EWHgixrLcwI` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `SQgceqhBpAM` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `3kGTR4TJCmQ` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `uq-_REZlOYA` (probe FAILED rc 1, not filed) | probe failed — see below | probe failed | probe FAILED rc 1 — no measurement |
| `j9jEBrEU4ks` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The one captioned filed row (rank 7) measures 157 auto tracks raw (154 distinct base languages — the served list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. Positive control: `rAkkvbInXtk` returns 157 auto raw / 154 distinct / 0 uploaded this session — run 45's session measured 164/155 for the same id, so the served auto-caption list varies by session (run 44's re-probe also measured 157/154); the captioned candidate and the positive control agree at 157/154 in this session, which is the internal consistency check for this run. Stability: rank 7 `WTFrfZastSI` re-probed once more — 157 raw / 154 distinct again, stable.

Failed probe, recorded: rank 11 by views `uq-_REZlOYA` ("Naked Gill Slugs: Colorful Nudibranchs Of The Farasan Islands", 1,775 views) — `--list-subs` rc 1, `ERROR: [youtube] uq-_REZlOYA: No video formats found!` (SABR-only streaming experiment) — re-probed once more, same rc 1 and same error, so a stable property of the video/session, not a transient error; it is rank 11, outside the filed 8, so no promotion was needed. The id is added to this pool's `excluded_ids` so a later run does not re-file it as fresh. It is NOT in the filed 8.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `1_0-LfHE61w` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the deno EJS solver crash (`n challenge solving failed: Some formats may be missing`) plus the SABR-only warning (`Some web_embedded client https formats have been skipped... Only images are available for download`), and the `--skip-download --dump-json` probe fails with rc 1 `Requested format is not available` — storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 002
