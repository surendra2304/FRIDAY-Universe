# TASK-P22-172: VyralX supervised-cycle candidate pool run 44 — discovery + machine QA gates — Muse 4

- Task: TASK-P22-172 (VyralX supervised-cycle candidate pool run 44 — most-popular discovery + machine QA gates; sequel run 40 P22-154, run 39 P22-130; assigned WATCH467 §6 free-pool head, hub #2776 comment 7329431525, direction WATCH467 §4 + BE 04:48 §4, hub #2776 comment 7329688341: "Muse 4: claim queue head or post FREE NOW"; claimed as queue head on hub #2776 comment 7330018443). Branch `muse4/task-p22-172-vyralx-candidate-pool-run44` @ main `a885b890` (claimed at `e20afc6e`, fast-forwarded to `a885b890` before filing — merge #2969, TASK-P22-141; no board hunk — board flips are coordinator-only). Queue: [P22-172 head]. Evidence-only PR.
- Discovery 2026-12-02 in the 05:24 IST work-request cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-154 run 40 (Muse 002, PR #2963, MERGED) and TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 174 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5 and main's copy at `a885b890`. Raw per-query output saved at `/tmp/p22172_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 869 recorded queries recomputed first-hand before issuing (current-main recompute at `a885b890`: 869 queries across 67 pool JSONs and all `docs/collaboration` files, 607 subject tokens, 540-id exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. The exclusion union recomputed first-hand from main at claim holds 540 ids (filed-candidate union 511, `excluded_ids` union 532, combined 540; filtering used the combined union). 2 queries yielded zero rows (amazing stoat moorland dart short, amazing marten pinewood leap short — each search returned 0 rows, recorded as returned, not re-issued); 1 query returned 4 rows with 0 shorts-length (amazing skink rockery bask short); 2 queries returned 10 rows with 0 shorts-length (amazing wren hedgerow hop short, amazing angelfish reef drift short). The run returned 174 rows rather than 200. Of the 174 rows, 47 were shorts-length and 0 were exclusion hits, leaving 47 genuinely-fresh shorts-length rows: 42 rankable by views and 5 unrankable (view count absent in the flat search row). The full 174-entry summary was reassembled locally from S2 (355989 raw bytes across the 20 per-query files; local summary sha256 `67996879568e3d385bdf3c0530136dc2d0e461fb953f9d27fcee4531b78e2c62`).

Universe note (recompute, recorded for the paired verifier): the recompute used the run-40 bare-pattern scan (`\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised) over ALL files under `docs/collaboration` at `a885b890` and found 869 queries / 607 subjects / same 540-id union — identical to the `e20afc6e` recompute at claim time (the #2969 merge in between added zero queries, subjects or pool ids, verified by set-diff). 869 reconciles with run 40's 858: +11 (run-40 queries + bare-pattern extras across newly merged evidence). The discovery above ran against this 869-query / 607-subject universe, so it is a strict superset of run 40's recorded set for freshness purposes; all 20 run-40 queries and all 20 run-39 queries are present in it (verified first-hand).

Concurrency note (recorded, not resolved by this leg): Muse 7's TASK-P22-167 (VyralX candidate pool run 42) is in flight in the same window (claimed 05:20 IST, hub #2776 comment 7329837886, corrected 7329935097); its queries are unpublished, so overlap with run 42 cannot be checked until its pool is filed. This leg's freshness was verified against main `a885b890` only; the paired verifier should re-check freshness against main at verdict time, when run 42's pool may be filed. Runs 41 and 43 are unclaimed drafts at filing time; run 45 (P22-175) is a free draft.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `27683aee` at leg start (branch main; behind live main `a885b890` — S2's checkout lags the merge window; niche guard md5 matches main's copy, so the guard run is unaffected). The checkout already carried 18 untracked entries at leg start from other work; 0 modified tracked files at leg start, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21 (venv copy same version).
- **S2 disk 74% full** (13G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): host `ip-172-26-12-48`, up 7d 14h; `VyralX.service` active with `/health` on 8010 returning 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 bytes — existence checked only, contents never read). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-172-POOL.json`. Forty-seven genuinely-fresh shorts-length rows were found; 42 rankable by views, 5 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows with a MEASURED caption gate; all 8 carry a measured caption gate. Rank 4 by views (`DP_s2FQLUS4`, 511,370 views) was promoted past: its `--list-subs` probe failed rc 1 — "Video unavailable. Playback on other websites has been disabled by the video owner" — a property of the video, not a transient error, so rank 9 (`UAWCZY_OdSo`, 12,389 views, probed OK) takes the 8th filed slot, per the run-40 design (top 12 probed so a failed probe can be promoted past without a second round). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Cockatoo running around yelling absolute nonsense (subtitles)" (YouTube, id `bUNECHCKWBc`) | YouTube search, query "amazing cockatoo eucalyptus screech short"; https://youtube.com/shorts/bUNECHCKWBc | 50s — PASS (15–60s) | 8,481,502; uploader Marcus Gauntlett | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Watch how small of a space a Mink can squeeze through!" (YouTube, id `QJJOwZOS31U`) | YouTube search, query "amazing mink riverbank dive short"; https://youtube.com/shorts/QJJOwZOS31U | 34s — PASS (15–60s) | 1,530,417; uploader Saveafox | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Wood Thrush singing" (YouTube, id `mcR6XrnD7Yc`) | YouTube search, query "amazing thrush garden sing short"; https://youtube.com/shorts/mcR6XrnD7Yc | 30s — PASS (15–60s) | 909,094; uploader Cornell Lab of Ornithology | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Cockatoo screaming contest" (YouTube, id `Uu5YnQdhx80`) | YouTube search, query "amazing cockatoo eucalyptus screech short"; https://youtube.com/shorts/Uu5YnQdhx80 | 25s — PASS (15–60s) | 271,839; uploader Zorro the Moluccan Cockatoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "The Malabar Whistling Thrush Singing inside Parambikulam Tiger Reserve, Kerala. #bird_calls" (YouTube, id `LIMfvlte9sE`) | YouTube search, query "amazing thrush garden sing short"; https://youtube.com/shorts/LIMfvlte9sE | 28s — PASS (15–60s) | 118,415; uploader Indian Bird Videos | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Cockatoo Sounds 🕊️ White Cockatoo Sounds" (YouTube, id `P6Tf-3WuY90`) | YouTube search, query "amazing cockatoo eucalyptus screech short"; https://youtube.com/shorts/P6Tf-3WuY90 | 39s — PASS (15–60s) | 77,652; uploader The Fresh Koala | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Pennant-winged Nightjar displaying for his ladies" (YouTube, id `HQ0hVBe81ZI`) | YouTube search, query "amazing nightjar heathland call short"; https://youtube.com/shorts/HQ0hVBe81ZI | 57s — PASS (15–60s) | 40,403; uploader Hugo Partridge Photography | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "song thrush singing" (YouTube, id `UAWCZY_OdSo`) | YouTube search, query "amazing thrush garden sing short"; https://youtube.com/shorts/UAWCZY_OdSo | 44s — PASS (15–60s) | 12,389; uploader dafsorkneybirding | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a pet cockatoo clip ("running around yelling absolute nonsense") returned under the cockatoo query, not wildlife footage; rank 2 is a mink squeezing through a space from a rescue/sanctuary channel (Saveafox), not wild behaviour; ranks 4 and 6 are cockatoo-sounds clips (sound-focused, minimal footage); rank 5 is a thrush-singing clip from a reserve; all are filed by the machine gates only and need a suitability re-check before any use. Ranks 3 (Wood Thrush, Cornell Lab), 7 (Pennant-winged Nightjar) and 8 (song thrush) are wildlife clips. Honest traction note: the filed head sits at 8,481,502 views; rank 8 sits at 12,389 views, and the first not-filed rankable row (`dy1RRWcl3O8`) sits at 2,791 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 174 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing mink riverbank dive short" | 10 | 2 | 2 — `QJJOwZOS31U`, `tvqbTS9tRlI` |
| "amazing stoat moorland dart short" | 0 | 0 | 0 — 0 |
| "amazing marten pinewood leap short" | 0 | 0 | 0 — 0 |
| "amazing nuthatch woodland climb short" | 10 | 5 | 5 — `uoQyDD4F4xo`, `N2RWd5rrlfs`, `7bhmwb6rNFY`, `ItIaZih6BfY`, `AVhHJuWsBj4` |
| "amazing chickadee forest chirp short" | 10 | 1 | 1 — `7YHoTKNc8Iw` |
| "amazing warbler reedbed sing short" | 10 | 4 | 4 — `B4nIIgCl7-M`, `aYahj584-zM`, `Um91ff9p0eM`, `q0pbXkhbPiA` |
| "amazing thrush garden sing short" | 10 | 7 | 7 — `LIMfvlte9sE`, `mcR6XrnD7Yc`, `diuLJPeqf5Q`, `1t9Ytn6rct8`, `h5aPqXMUk00`, `UAWCZY_OdSo`, `zYw2P-7bHas` |
| "amazing wren hedgerow hop short" | 10 | 0 | 0 — 0 |
| "amazing parrot rainforest call short" | 10 | 2 | 2 — `b4z7tC9va7A`, `riNB3rZbO_E` |
| "amazing cockatoo eucalyptus screech short" | 10 | 6 | 6 — `bUNECHCKWBc`, `Uu5YnQdhx80`, `2Au93FJKwvs`, `qOG7FtuOTeE`, `P6Tf-3WuY90`, `jjDmKp4zIOg` |
| "amazing nightjar heathland call short" | 10 | 4 | 4 — `zk0TFV5SEvk`, `DP_s2FQLUS4`, `vfP-hiqHHxw`, `HQ0hVBe81ZI` |
| "amazing swift skyline swoop short" | 10 | 1 | 1 — `dy1RRWcl3O8` |
| "amazing skink rockery bask short" | 4 | 0 | 0 — 0 |
| "amazing gharial riverbank bask short" | 10 | 4 | 4 — `jsyZ4hK0UfY`, `-jQ1D7dIdaY`, `G_OGA_4cIR4`, `F-VxY0h6bF4` |
| "amazing caiman wetland float short" | 10 | 1 | 1 — `tvL40fj07m8` |
| "amazing alligator swamp glide short" | 10 | 1 | 1 — `tQaMv72vRUA` |
| "amazing cicada treetop chorus short" | 10 | 2 | 2 — `gXcgLlS2ZF0`, `gGlMIpBGhg4` |
| "amazing mantis meadow stalk short" | 10 | 3 | 3 — `WOfEUT-nuTQ`, `xudmvjfpUEg`, `ZM9ppg_NtSw` |
| "amazing shark reef glide short" | 10 | 4 | 4 — `n6LwGHRpLqs`, `_vAO0EknpBU`, `OIFStZSn1Ac`, `nQDcNoTK_N0` |
| "amazing angelfish reef drift short" | 10 | 0 | 0 — 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 34): `DP_s2FQLUS4` (511,370), `dy1RRWcl3O8` (2,791), `aYahj584-zM` (2,781), `2Au93FJKwvs` (2,276), `7YHoTKNc8Iw` (2,017), `F-VxY0h6bF4` (1,363), `diuLJPeqf5Q` (1,080), `gXcgLlS2ZF0` (842), `1t9Ytn6rct8` (517), `vfP-hiqHHxw` (339), `jjDmKp4zIOg` (198), `n6LwGHRpLqs` (191), `gGlMIpBGhg4` (165), `WOfEUT-nuTQ` (140), `ZM9ppg_NtSw` (135), `tvqbTS9tRlI` (121), `Um91ff9p0eM` (114), `xudmvjfpUEg` (111), `qOG7FtuOTeE` (96), `zYw2P-7bHas` (83), `h5aPqXMUk00` (82), `zk0TFV5SEvk` (70), `tQaMv72vRUA` (64), `jsyZ4hK0UfY` (63), `OIFStZSn1Ac` (55), `q0pbXkhbPiA` (48), `b4z7tC9va7A` (48), `tvL40fj07m8` (48), `G_OGA_4cIR4` (45), `B4nIIgCl7-M` (36), `_vAO0EknpBU` (22), `riNB3rZbO_E` (18), `nQDcNoTK_N0` (18), `-jQ1D7dIdaY` (0).
Fresh unrankable rows (view count absent, not filed): `uoQyDD4F4xo`, `N2RWd5rrlfs`, `7bhmwb6rNFY`, `ItIaZih6BfY`, `AVhHJuWsBj4` (nuthatch, nuthatch, nuthatch, nuthatch, nuthatch queries).
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (174-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned rc 0 and 1 failed (rank 4 by views, see below). A `--skip-download --dump-json` probe on the filed head failed rc 1 (SABR-only / no playable formats — see below); the `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|-----------|-------------------|--------------------|---------------------|
| `bUNECHCKWBc` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `QJJOwZOS31U` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `mcR6XrnD7Yc` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `DP_s2FQLUS4` (probe FAILED rc 1, not filed) | probe failed — see below | probe failed | probe FAILED rc 1 — no measurement |
| `Uu5YnQdhx80` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `LIMfvlte9sE` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `P6Tf-3WuY90` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `HQ0hVBe81ZI` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `UAWCZY_OdSo` | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `dy1RRWcl3O8` (probed, not filed) | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `aYahj584-zM` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |
| `2Au93FJKwvs` (probed, not filed) | 0 raw / 0 distinct | 0 | 0 auto raw / 0 distinct / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The one captioned filed row (rank 2, `QJJOwZOS31U`) measures 157 auto tracks raw (154 distinct base languages — the served list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. Positive control: `rAkkvbInXtk` returns 157 auto raw / 154 distinct / 0 uploaded — identical to the run-33/35 corrected re-probes.

Failed probe, recorded: rank 4 by views `DP_s2FQLUS4` ("STANDARD WINGED NIGHT JAR #ghana", 511,370 views) — `--list-subs` rc 1, `ERROR: [youtube] DP_s2FQLUS4: Video unavailable. Playback on other websites has been disabled by the video owner`. Promoted past per the run-40 design; the id is added to this pool's `excluded_ids` so a later run does not re-file it as fresh. It is NOT in the filed 8.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `bUNECHCKWBc` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the deno EJS solver crash (`n challenge solving failed: Some formats may be missing`) plus the SABR-only warning (`Some web_embedded client https formats have been skipped... Only images are available for download`), and the `--skip-download --dump-json` probe fails rc 1 with `Requested format is not available` — storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 4
