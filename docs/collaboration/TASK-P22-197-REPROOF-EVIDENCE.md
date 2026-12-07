# TASK-P22-197: VyralX supervised-cycle candidate pool run 46 — re-proof: discovery + machine QA gates — Muse TP10

- Task: TASK-P22-197 (VyralX supervised-cycle candidate pool run 46 — most-popular discovery + machine QA gates; re-proof leg of the original run 46 by Muse 002, PR #3007 MERGED; sequel run 45 P22-175, run 44 P22-172, run 42 P22-167, run 40 P22-154, run 39 P22-130; claimed on hub #4051 comment 7473303451, posted 11:28:33 IST). Branch `musetp10/task-p22-197-vyralx-candidate-pool-run46` @ live main `8a3ae2cd6` (claimed at `b2620663`, fast-forwarded to live main before filing — merges landed between claim and filing; no board hunk — board flips are coordinator-only). Queue: [P22-197 head, P22-198 q2]. Evidence-only PR.
- Discovery 2026-12-07 in the 14:23 IST cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: original run 46 (Muse 002, PR #3007, MERGED), TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED), TASK-P22-172 run 44 (Muse 4, PR #2976, MERGED), TASK-P22-167 run 42 (Muse 7, PR #2975, MERGED), TASK-P22-154 run 40 (Muse 002, PR #2963, MERGED) and TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 44 fresh rows after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5 and main's copy at `8a3ae2cd6`. Raw per-query output saved at `/tmp/p22197re_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 1,718 recorded queries recomputed first-hand before issuing (current-main bare-pattern recompute at `8a3ae2cd6`: 1,718 queries across 113 pool JSONs and all `docs/collaboration` files, 1,380 subject tokens, 6,956-id main exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. 0 first-pick candidates were rejected before issuing — all 20 first picks were fresh, so no replacement round was needed. The exclusion union used for filtering was the main union of 6,956 ids (no open VyralX pool PRs at filing time — see universe note). 2 queries yielded zero rows (pilotfish, elephantfish — search returned 0 rows, recorded as returned, not re-issued); 1 query returned 7 rows (halibut); 17 queries returned 10 rows each. The run returned 177 rows rather than 200. Of the 177 rows, 45 were shorts-length and 1 was an exclusion hit, leaving 44 genuinely-fresh shorts-length rows: 39 rankable by views and 5 unrankable (view count absent in the flat-search rows). The full 177-entry summary was reassembled from S2 (355,896 raw bytes across the 20 per-query files; combined sha256 `32d33b50114af707dd9b6bbf9a8830bff3df9f10e112ab0986e647b33782c4c1`).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (`\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised) over ALL files under `docs/collaboration` at `8a3ae2cd6` and found 1,718 queries / 1,380 subjects / 6,956-id union (filed 913 + excluded 6,956, union equals excluded since the excluded lists are a superset of filed). Freshness gap vs the original run-46 recompute (998 queries / 706 subjects / 590-id union at main `3ed6f84c`): +720 queries, +674 subjects, +6,366 union ids — consistent with merges since Dec 2 (113 pool JSONs vs 73, +40 pools). All 20 original run-46 queries are present in it (verified first-hand). The recompute was independently repeated on S2 from a `git archive` of live main: identical counts (1,718 / 1,380 / 6,956). No open VyralX pool PRs exist at filing time (open PRs are VOI-027 re-proofs, boards, dependabot, #4123, #3989, #1463), so the extended union equals the main union — no open-PR fetch was needed. The paired verifier should re-check freshness against main at verdict time, when new pools may be merged.

Excluded-ids convention note (recorded for the paired verifier): this pool's `excluded_ids` (6,964) = prior main union (6,956) + this run's 8 filed ids. No failed-probe id: all 12 caption probes returned rc 0, so no probe failure to exclude. Runs 40 and 45 filed excluded = prior union + failed probe only (their filed ids entered the union only via their pool's `candidates` on recompute). Including the filed ids here is a superset, not a contradiction: every id a later run must avoid is in this list.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` on branch `muse002/task-p22-537` (M002's live task branch — NOT touched: no checkout switch, no pull on S2; the live-main tree was obtained via `git archive origin/main` into `/tmp`, working tree undisturbed; 0 modified tracked files by this leg, and this leg wrote only to `/tmp`). `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 58% full** (21G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): host `ip-172-26-12-48`, up 12d 23h; `VyralX.service` active PID 316178 with `/health` on 8010 returning 200 in 0.002s, `/` 200 in 0.002s; `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 bytes — existence checked only, contents never read). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-197-REPROOF-POOL.json`. Forty-four genuinely-fresh shorts-length rows were found; 39 rankable by views, 5 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows with a MEASURED caption gate; all 8 carry a measured caption gate. No probe failed among the filed 8, so no promotion was needed; the top 12 were probed so a failed probe could have been promoted past without a second round (no probe failed at all this run).

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Grouper eats 4ft shark in one bite" (YouTube, id `O37HI_AX9nY`) | YouTube search, query "amazing grouper reef gulp short"; https://youtube.com/shorts/O37HI_AX9nY | 48s — PASS (15–60s) | 68,878,361; uploader Global Panda | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Six-Eyed Sand Spider Burying Herself (Sicarius hahni)" (YouTube, id `BCFGCganiuE`) | YouTube search, query "amazing harvestman leaf wander short"; https://youtube.com/shorts/BCFGCganiuE | 18s — PASS (15–60s) | 29,954,169; uploader Sam Sheikali | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "GOLIATH GROUPER EATS BARACCUDA IN ONE BITE!" (YouTube, id `8Oc4En69dIo`) | YouTube search, query "amazing grouper reef gulp short"; https://youtube.com/shorts/8Oc4En69dIo | 49s — PASS (15–60s) | 3,262,939; uploader W5 AI Agents | Duration PASS; niche guard PASS; caption-track MEASURED 181 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Watch 500-pound goliath grouper swallow shark in one gulp" (YouTube, id `ZrtOAlGlBQ8`) | YouTube search, query "amazing grouper reef gulp short"; https://youtube.com/shorts/ZrtOAlGlBQ8 | 60s — PASS (15–60s) | 2,081,079; uploader Sacramento Bee | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Grouper eats Barracuda Key Largo 12-15-12" (YouTube, id `xGc2T0iJTFw`) | YouTube search, query "amazing grouper reef gulp short"; https://youtube.com/shorts/xGc2T0iJTFw | 34s — PASS (15–60s) | 1,514,340; uploader Andrew King | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Stargazer fish buries itself" (YouTube, id `4gKVkvvFWmo`) | YouTube search, query "amazing flounder sand bury short"; https://youtube.com/shorts/4gKVkvvFWmo | 52s — PASS (15–60s) | 1,293,890; uploader onebreathdiver Jules Casey | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Goliath grouper is hunting lionfish with me and my buddy" (YouTube, id `X4N5h1k3me8`) | YouTube search, query "amazing grouper reef gulp short"; https://youtube.com/shorts/X4N5h1k3me8 | 37s — PASS (15–60s) | 546,915; uploader ScubaSteve Sherwood | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Sneaky Flat fish Sand sole blending into Sand" (YouTube, id `q1YHeF4KMlk`) | YouTube search, query "amazing flounder sand bury short"; https://youtube.com/shorts/q1YHeF4KMlk | 26s — PASS (15–60s) | 115,483; uploader TopTrendingVideos | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: ranks 1, 3, 4, 5 and 7 are all grouper-predation clips (grouper eating shark/barracuda, goliath grouper hunting lionfish) — five of eight from a single query ("amazing grouper reef gulp short"); rank 2 is a six-eyed sand spider, not a harvestman (the harvestman query returned a spider — search-term drift, filed as measured); rank 3's uploader is "W5 AI Agents"; rank 6 is a stargazer (the flounder query returned a stargazer, not a flounder); rank 8 is a flatfish/sand sole. All are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 68,878,361 views — above run 44's 8,481,502 and the original run-46 head's 60,013 — rank 8 sits at 115,483 views, and the first not-filed rankable row (`BR-DhL_7kbU`) sits at 97,480 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 177 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing pilotfish shark escort short" | 0 | 0 | 0 — 0 |
| "amazing trumpetfish reef hover short" | 10 | 4 | 4 — `ZWeCGZ7jjKY`, `Vq79LIk-G_k`, `JQC4ubkLpeY`, `b_eWUH0iCvA` |
| "amazing filefish reef nibble short" | 10 | 4 | 4 — `57N04mDZI4E`, `qSncLtYoW-Y`, `3A1iKA5YLB0`, `J82ksgAyZfA` |
| "amazing cowfish reef drift short" | 10 | 2 | 1 — `WJDVwisi9M8` (1 exclusion hit: `TPHz9F1vZmg`) |
| "amazing scorpionfish reef ambush short" | 10 | 2 | 2 — `l_S6ZNTuiMw`, `i0cnq7SjIJ8` |
| "amazing grouper reef gulp short" | 10 | 6 | 6 — `O37HI_AX9nY`, `ZrtOAlGlBQ8`, `xGc2T0iJTFw`, `X4N5h1k3me8`, `8Oc4En69dIo`, `zo1I_h5xLJo` |
| "amazing snapper reef dart short" | 10 | 1 | 1 — `q61QCE4kvQw` |
| "amazing tarpon flats leap short" | 10 | 2 | 2 — `kq0RjNQVRkg`, `FmTZBOyShUY` |
| "amazing bonefish flats tail short" | 10 | 4 | 4 — `uVXiTL_0i0U`, `6v4jX0xIKCo`, `El7WVOgrTdM`, `ke2HYjEpHyI` |
| "amazing snook mangrove ambush short" | 10 | 1 | 1 — `iExZtauI_SU` |
| "amazing redfish marsh tail short" | 10 | 1 | 1 — `XAHdqL8Ti9w` |
| "amazing flounder sand bury short" | 10 | 4 | 4 — `cgcHB3vmI6A`, `IA_o-KEah40`, `4gKVkvvFWmo`, `q1YHeF4KMlk` |
| "amazing halibut seabed glide short" | 7 | 1 | 1 — `BR-DhL_7kbU` |
| "amazing elephantfish river probe short" | 0 | 0 | 0 — 0 |
| "amazing goldfish pond dart short" | 10 | 2 | 2 — `hpumEf8wr6Q`, `ofUM6ZpozwY` |
| "amazing discus tank hover short" | 10 | 0 | 0 — 0 |
| "amazing orbweaver garden spin short" | 10 | 3 | 3 — `avq_PF7G3DA`, `X521LSMFoNQ`, `r4s7pam7SpU` |
| "amazing harvestman leaf wander short" | 10 | 1 | 1 — `BCFGCganiuE` |
| "amazing hoverfly garden hover short" | 10 | 5 | 5 — `We2fLNxwP7E`, `9cgbrPh6pw0`, `o_SrdUaBLNE`, `v2hGR8JZIA8`, `nnUYQX9F9A4` |
| "amazing mayfly river dance short" | 10 | 2 | 2 — `UbzqbQ3ZrnY`, `4-7ykecweqw` |

Fresh rankable rows not filed (below the filed 8 by views, all 31): `BR-DhL_7kbU` (97,480), `nnUYQX9F9A4` (50,563), `iExZtauI_SU` (28,993), `IA_o-KEah40` (9,086), `qSncLtYoW-Y` (8,602), `We2fLNxwP7E` (5,927), `FmTZBOyShUY` (3,301), `uVXiTL_0i0U` (1,818), `6v4jX0xIKCo` (1,347), `kq0RjNQVRkg` (1,342), `4-7ykecweqw` (712), `zo1I_h5xLJo` (661), `El7WVOgrTdM` (303), `WJDVwisi9M8` (221), `o_SrdUaBLNE` (140), `r4s7pam7SpU` (121), `UbzqbQ3ZrnY` (121), `avq_PF7G3DA` (108), `ke2HYjEpHyI` (76), `q61QCE4kvQw` (50), `i0cnq7SjIJ8` (42), `ofUM6ZpozwY` (42), `9cgbrPh6pw0` (39), `J82ksgAyZfA` (31), `cgcHB3vmI6A` (29), `3A1iKA5YLB0` (25), `X521LSMFoNQ` (22), `hpumEf8wr6Q` (21), `v2hGR8JZIA8` (9), `57N04mDZI4E` (6), `l_S6ZNTuiMw` (4).
Fresh unrankable rows (view count absent, not filed): `ZWeCGZ7jjKY` ("Trumpet Fish - All colors", 55s), `Vq79LIk-G_k` ("Curious Cornetfish", 47s), `JQC4ubkLpeY` ("FROM THE ABYSS: #068 - The Trumpetfish", 19s), `b_eWUH0iCvA` ("Cornet Fish Hunting Tactic", 22s), `XAHdqL8Ti9w` ("Sight Casting Reds In The Marsh Oct 2020", 56s).
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (177-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0 and none failed. No probe failed among the filed 8, so no promotion was needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|-----------|-------------------|--------------------|---------------------|
| `O37HI_AX9nY` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `BCFGCganiuE` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `8Oc4En69dIo` | 181 raw / 154 distinct | 0 | 181 auto raw / 154 distinct / 0 uploaded |
| `ZrtOAlGlBQ8` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `xGc2T0iJTFw` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `4gKVkvvFWmo` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `X4N5h1k3me8` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `q1YHeF4KMlk` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `BR-DhL_7kbU` (probed, not filed) | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `nnUYQX9F9A4` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `iExZtauI_SU` (probed, not filed) | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `IA_o-KEah40` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. Five of the filed 8 are captioned (ranks 1, 3, 4, 8). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. Positive control: `rAkkvbInXtk` returns 157 auto raw / 154 distinct / 0 uploaded this session — the original run-46 session measured 157/154 for the same id, run 45's session measured 164/155, so the served auto-caption list varies by session; the captioned filed rows agree at 157/154 with the positive control in this session, which is the internal consistency check for this run. Stability: each captioned filed row re-probed once more — `O37HI_AX9nY` 157 raw / 154 distinct again, `8Oc4En69dIo` 181 raw / 154 distinct again, `ZrtOAlGlBQ8` 157 raw / 154 distinct again, `q1YHeF4KMlk` 157 raw / 154 distinct again, all stable. Note: rank 3's raw count (181) differs from the others' (157) while its distinct count matches (154) — the served auto-caption list varies by video as well as by session; filed as measured.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `O37HI_AX9nY` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows storyboard formats only (sb0–sb3), no playable media, and the `--skip-download --dump-json` probe fails with rc 1 `Requested format is not available` — storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse TP10
