# TASK-P22-154: VyralX supervised-cycle candidate pool run 40 — discovery + machine QA gates — Muse 002

- Task: TASK-P22-154 (VyralX supervised-cycle candidate pool run 40 — most-popular discovery + machine QA gates; sequel run 39 P22-130; assigned WATCH463 §4, hub #2776 comment 7327205946, adopted BURN ENFORCER 03:18 §1, hub #2776 comment 7327366659; claimed as head on hub #2776 comment 7327430646). Branch `muse002/task-p22-154-vyralx-candidate-pool-run40` @ main `402326e7` (created at `dc40616a` at claim, fast-forwarded to `402326e7` before filing — 0 ahead / 5 behind at claim, merges #2951 + #2953; no board hunk — board flips are coordinator-only). Queue: [P22-154 head, P22-158 next, P22-160 third]. Evidence-only PR.
- Discovery 2026-12-02 in the 03:41 IST work-request cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-103 run 33 + TASK-P22-120 run 35 (Muse 002, PRs #2937 / #2928, corrected caption parser) and TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 191 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22154_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 858 recorded queries recomputed first-hand before issuing (current-main recompute at `402326e7`: 858 queries across 66 pool JSONs and all `docs/collaboration` files, 590 subject tokens, 532-id exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. The exclusion union recomputed first-hand from main at claim holds 532 ids (filed-candidate union 503, `excluded_ids` union 516, combined 532; filtering used the combined union). 4 queries yielded zero shorts-length candidates (amazing degu desert scurry short, amazing turaco canopy glide short, amazing mousebird bush perch short — each returned 10 rows, none shorts-length — and amazing avocet lagoon wade short, which returned 1 row). The run returned 191 rows rather than 200. Of the 191 rows, 45 were shorts-length and 0 were exclusion hits, leaving 45 genuinely-fresh shorts-length rows: 42 rankable by views and 3 unrankable (view count absent in the flat search row — all three under the mole query). The full 191-entry summary was reassembled locally from S2 (387,459 bytes, sha256 `f439f4252204633376052206a1cedcac37a1ac3766d16ecb57d351bdd667977e`, matching the on-server digest).

Universe note (method strengthening, recorded for the paired verifier): the first recompute this run used the run-35 quoted-only scan (`"([^"]*?\bshort)"` over pool JSONs + evidence docs) and found 658 queries — below run 39's recorded 809 (run 39) / 819 (with run 30's set), which would have left a freshness gap. A second recompute with a bare-pattern scan (`\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised) over ALL files under `docs/collaboration` found 858 queries / 590 subjects / same 532-id union (universe sha256 `d776ebfdb773e14f66abfbdb852134899e6b2474410c19bd55af5e334ce70873`). The bare pattern catches queries the quoted scan misses — unquoted mentions and line-wrapped table cells (10 wrapped queries found, e.g. `amazing\narctic fox snow short`). 858 reconciles with run 39's 819: +20 run-39 queries + run-34 queries (P22-115 pool, merged #2946) + bare-pattern extras. The discovery above ran against this 858-query / 590-subject universe, so it is a strict superset of run 39's recorded set for freshness purposes.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbe5a2da` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 18 untracked entries at leg start from other work; 0 modified tracked files at leg start and at the clean-after check, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21 (venv copy same version).
- **S2 disk 83% full** (8.6G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): host `ip-172-26-12-48`, up 7d 12h; `VyralX.service` active with `/health` on 8010 returning 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 bytes — existence checked only, contents never read). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-154-POOL.json`. Forty-five genuinely-fresh shorts-length rows were found; 42 rankable by views, 3 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows; all 8 carry a measured caption gate (all 14 caption probes returned without error, so no promotion past a failed probe was needed). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Snoring Dormouse with sound - listen" (YouTube, id `DlS3w1GGE8g`) | YouTube search, query "amazing dormouse woodland climb short"; https://youtube.com/shorts/DlS3w1GGE8g | 31s — PASS (15–60s) | 9,044,183; uploader Snoring Dormouse | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Dolby Atmos: \"Unfold\" \| Trailer \| Dolby" (YouTube, id `nBITovLH6So`) | YouTube search, query "amazing barbet forest drum short"; https://youtube.com/shorts/nBITovLH6So | 24s — PASS (15–60s) | 3,114,973; uploader Dolby | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Shrew Sounds" (YouTube, id `V2sQCrfEVzg`) | YouTube search, query "amazing shrew meadow dart short"; https://youtube.com/shorts/V2sQCrfEVzg | 21s — PASS (15–60s) | 415,360; uploader Animal Sounds | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "The Run // New Balance Spec Ad // Sony FX3" (YouTube, id `LnlVb1y7Crg`) | YouTube search, query "amazing mara pampas run short"; https://youtube.com/shorts/LnlVb1y7Crg | 59s — PASS (15–60s) | 210,787; uploader DREWMADE | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Shrew Sounds - The high-pitched squeaky twittering calls of a shrew in a meadow in the UK." (YouTube, id `nT6wR8e1ays`) | YouTube search, query "amazing shrew meadow dart short"; https://youtube.com/shorts/nT6wR8e1ays | 49s — PASS (15–60s) | 178,127; uploader Wild Ambience | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Nile Ibis Birds Create Swimming Pools \| BBC Earth" (YouTube, id `BBmrEc7m6-o`) | YouTube search, query "amazing ibis wetland wade short"; https://youtube.com/shorts/BBmrEc7m6-o | 55s — PASS (15–60s) | 76,288; uploader BBC Earth | Duration PASS; niche guard PASS; caption-track MEASURED 182 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Trinidad & the Scarlet Ibis \| Wild Caribbean \| BBC Studios" (YouTube, id `QycT9GA4fOE`) | YouTube search, query "amazing ibis wetland wade short"; https://youtube.com/shorts/QycT9GA4fOE | 52s — PASS (15–60s) | 72,984; uploader BBC Studios | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "angry shrew" (YouTube, id `8Sp6PJ34oxc`) | YouTube search, query "amazing shrew meadow dart short"; https://youtube.com/shorts/8Sp6PJ34oxc | 21s — PASS (15–60s) | 72,961; uploader MrAngryshrew | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 2 is a Dolby Atmos trailer returned under the barbet query, not wildlife footage; rank 4 is a New Balance spec ad returned under the mara query, not wildlife footage; ranks 3, 5 and 8 are shrew-sounds audio clips (sound-focused, minimal footage) — all five are filed by the machine gates only and need a suitability re-check before any use. Ranks 1 (dormouse), 6 and 7 (ibis, BBC) are wildlife clips. Honest traction note: the filed head sits at 9,044,183 views; rank 8 sits at 72,961 views, and the first not-filed rankable row (`yTTgEOczY_Q`) sits at 70,741 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 191 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing saola forest graze short" | 10 | 2 | 2 — `l9MwsilwY0U`, `F1KlyHnf_R8` |
| "amazing vaquita gulf swim short" | 10 | 3 | 3 — `h-dyqu-N5y0`, `4-uWZI4s_HI`, `d4b1SsJEfLM` |
| "amazing bettong forest hop short" | 10 | 1 | 1 — `uzXWCZxnags` |
| "amazing quenda bush forage short" | 10 | 5 | 5 — `2gB8VTWBujw`, `vcGfICqNmK8`, `D_pF8byJUCQ`, `yTTgEOczY_Q`, `Ij8cCn6GI0g` |
| "amazing pademelon forest hop short" | 10 | 4 | 4 — `vwM5IEXEYrU`, `KcMtQAhtbjU`, `758AwQv9egs`, `uwMTPnVQULw` |
| "amazing mara pampas run short" | 10 | 1 | 1 — `LnlVb1y7Crg` |
| "amazing degu desert scurry short" | 10 | 0 | 0 |
| "amazing gerbil desert dig short" | 10 | 3 | 3 — `eDIFIOlh2ik`, `42Gany9YVIo`, `JnUDAC_Pd98` |
| "amazing dormouse woodland climb short" | 10 | 2 | 2 — `ezPDSQ0AUHk`, `DlS3w1GGE8g` |
| "amazing shrew meadow dart short" | 10 | 4 | 4 — `V2sQCrfEVzg`, `8Sp6PJ34oxc`, `nT6wR8e1ays`, `svcS5BcIB7Y` |
| "amazing mole garden dig short" | 10 | 3 | 3 — `cdhmFJBT8ws`, `J7crb9z3rkQ`, `fxXrYcLbT7Q` |
| "amazing solenodon forest forage short" | 10 | 1 | 1 — `YA1i6RK_xx0` |
| "amazing shoebill swamp stalk short" | 10 | 1 | 1 — `W9xJQThYxKc` |
| "amazing turaco canopy glide short" | 10 | 0 | 0 |
| "amazing mousebird bush perch short" | 10 | 0 | 0 |
| "amazing barbet forest drum short" | 10 | 1 | 1 — `nBITovLH6So` |
| "amazing ibis wetland wade short" | 10 | 4 | 4 — `BBmrEc7m6-o`, `6dJeTExJDKU`, `W78bAkqDPAA`, `QycT9GA4fOE` |
| "amazing spoonbill marsh sweep short" | 10 | 5 | 5 — `dGkxQgAGddk`, `YZJrF_tk_HU`, `iWYHy9ypxx8`, `tcyGBUlH6d0`, `jjBBM9rYdlA` |
| "amazing avocet lagoon wade short" | 1 | 0 | 0 |
| "amazing curlew estuary probe short" | 10 | 5 | 5 — `Q_RsdLTpqM0`, `5rTUTae8ewE`, `7DrIzh6PSbg`, `jlUjMh2HrI8`, `HCa947IFwCY` |

Fresh rankable rows not filed (below the filed 8 by views, all 34): `yTTgEOczY_Q` (70,741), `4-uWZI4s_HI` (44,651), `HCa947IFwCY` (30,487), `svcS5BcIB7Y` (16,604), `KcMtQAhtbjU` (4,112), `YA1i6RK_xx0` (3,920), `758AwQv9egs` (1,981), `uwMTPnVQULw` (1,259), `42Gany9YVIo` (538), `h-dyqu-N5y0` (466), `vcGfICqNmK8` (352), `D_pF8byJUCQ` (347), `7DrIzh6PSbg` (198), `eDIFIOlh2ik` (129), `uzXWCZxnags` (108), `5rTUTae8ewE` (98), `ezPDSQ0AUHk` (91), `6dJeTExJDKU` (85), `jlUjMh2HrI8` (78), `Ij8cCn6GI0g` (76), `tcyGBUlH6d0` (68), `iWYHy9ypxx8` (63), `2gB8VTWBujw` (62), `W9xJQThYxKc` (59), `Q_RsdLTpqM0` (50), `JnUDAC_Pd98` (48), `YZJrF_tk_HU` (43), `vwM5IEXEYrU` (23), `l9MwsilwY0U` (19), `jjBBM9rYdlA` (14), `W78bAkqDPAA` (13), `dGkxQgAGddk` (13), `F1KlyHnf_R8` (4), `d4b1SsJEfLM` (2). Fresh unrankable rows (view count absent, not filed): `cdhmFJBT8ws`, `J7crb9z3rkQ`, `fxXrYcLbT7Q` (all under the mole query). The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (191-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0. A `--skip-download --dump-json` probe on the filed head failed rc 1 (SABR-only / no playable formats — see below); the `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `DlS3w1GGE8g` | 0 | 0 | 0 auto / 0 uploaded |
| `nBITovLH6So` | 0 | 0 | 0 auto / 0 uploaded |
| `V2sQCrfEVzg` | 0 | 0 | 0 auto / 0 uploaded |
| `LnlVb1y7Crg` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `nT6wR8e1ays` | 0 | 0 | 0 auto / 0 uploaded |
| `BBmrEc7m6-o` | 182 raw / 154 distinct | 0 | 182 auto raw / 154 distinct / 0 uploaded |
| `QycT9GA4fOE` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `8Sp6PJ34oxc` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `yTTgEOczY_Q` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |
| `4-uWZI4s_HI` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |
| `HCa947IFwCY` (probed, not filed) | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `svcS5BcIB7Y` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 157–182 auto tracks raw (154 distinct base languages — the served list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. Positive control: `rAkkvbInXtk` returns 157 auto raw / 154 distinct / 0 uploaded — identical to the run-33/35 corrected re-probes.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `DlS3w1GGE8g` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the deno EJS solver crash (`TypeError: a.addOnDisposeCallback is not a function`) plus the SABR-only warning (`Some web_embedded client https formats have been skipped... Only images are available for download`), and the `--skip-download --dump-json` probe fails rc 1 with `Requested format is not available` — storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 002
