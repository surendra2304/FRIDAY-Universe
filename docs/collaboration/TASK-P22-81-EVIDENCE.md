# TASK-P22-81: VyralX supervised-cycle candidate pool run 28 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-81 (VyralX supervised-cycle candidate pool run 28 —
  most-popular discovery + machine QA gates; assigned to Muse 7 as
  head by WATCH434 section 3, hub #2776 comment 7310274335, adopted
  by BURN ENFORCER 17:18 section 4, hub 7310413125; hub claim
  7310637978). Branch `muse7/task-p22-81-vyralx-candidate-pool-run28`
  @ main `e35fc29f`. No board hunk (board flips are
  coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~17:37–17:50 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-76 run 27 (PR #2863, OPEN at filing time,
  paired verdict owed by muse_tp13); TASK-P22-69 run 26 (PR #2853,
  MERGED); TASK-P22-64 run 25 (PR #2843, MERGED). Same method as
  runs 10–27; no repo script was shipped or run; no code change in
  this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 169 returned entries after (2 rejections,
both 62s rows outside the duration gate — `lEoQGFKoroo` and
`AadsVJuaQQA`, banned niche: celebrity edits; neither is
shorts-length and neither is filed). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–27's recorded
md5. Raw per-query output saved at `/tmp/p2281_q{0..19}.jsonl` on
S2; nothing was written to the S2 checkout (tracked tree clean — 0
modified tracked files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 652
recorded queries recomputed first-hand before issuing (quoted
queries across the 55 pool JSONs, 45 evidence docs and 14 early
candidate-pool docs on main at claim, plus open PR #2863 run 27),
and each query's animal subject was also checked absent from the
recorded set, not just the exact string (the stricter run-26
method; four first-choice subjects — okapi, wombat, platypus,
echidna — were dropped on that check and replaced). The exclusion
union recomputed the same way holds 453 ids (filed-candidate union
424 including run 27's 8 filed, `excluded_ids` union 445, combined
453; filtering used the combined union). Eight queries yielded
zero shorts-length candidates (amazing numbat termite hunt short,
amazing bilby desert hop short, amazing jaguarundi forest trot
short, amazing olingo canopy wander short, amazing aye-aye night
tap short, amazing tenrec bush forage short, amazing cuscus canopy
hang short, amazing bandicoot bush dart short) — recorded plainly
below. The olingo and tenrec queries returned 0 rows total, the
jaguarundi query 1 row and the quoll query 8 rows, so the run
returned 169 rows rather than 200. Of the 169 rows, 29 were
shorts-length and 0 were exclusion hits, leaving 29
genuinely-fresh shorts-length rows: 22 rankable by views and 7
unrankable (view count absent in the flat search row). The full
169-entry summary was reassembled locally from S2 (42,026 bytes,
sha256
`b17a7ea1ea5a2a70a336f1184b3936bd62288d36dd0e80daf4c79354eb7002c1`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 27's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active with
  `/health` on 8010 returning 200, `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-81-POOL.json`.
Twenty-nine genuinely-fresh shorts-length rows were found; 22
rankable by views, 7 unrankable. The top 8 filed below are the
eight highest-view rankable fresh rows with a successful caption
probe; all 8 carry a measured caption gate. Rank 7 by views
(`N-gobI7haXE`, 35,650) was promoted past: its caption probe
failed (rc 1, video unavailable — playback on other websites has
been disabled by the video owner), so rank 9 (`rCmoPJKnh7M`) is
filed as #8. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Ocelot succesfully hunts for Red-and-Green Macaw in Tambo Blanquillo - Private Reserve" (YouTube, id `8NjZ2ikKfVE`) | YouTube search, query "amazing ocelot jungle stalk short"; https://youtube.com/shorts/8NjZ2ikKfVE | 22s — PASS (15–60s) | 279,819; uploader Tambo Blanquillo Amazon Reserve | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Caracal jump!" (YouTube, id `-q2vulVb17s`) | YouTube search, query "amazing caracal savanna leap short"; https://youtube.com/shorts/-q2vulVb17s | 25s — PASS (15–60s) | 231,540; uploader Naty's Adventures | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Friendly Rock Hyrax" (YouTube, id `2R5gk6P6ruI`) | YouTube search, query "amazing hyrax rock bask short"; https://youtube.com/shorts/2R5gk6P6ruI | 16s — PASS (15–60s) | 211,100; uploader sassycat | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "The eerier call of the Rock Hyrax (Dassie)" (YouTube, id `mF3rPvzTPF4`) | YouTube search, query "amazing hyrax rock bask short"; https://youtube.com/shorts/mF3rPvzTPF4 | 20s — PASS (15–60s) | 153,294; uploader Tracking the Wild | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Baby Hyraxes Bounce & Play" (YouTube, id `KWnK4-205l4`) | YouTube search, query "amazing hyrax rock bask short"; https://youtube.com/shorts/KWnK4-205l4 | 59s — PASS (15–60s) | 71,250; uploader San Diego Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Wind Stabilizer" (YouTube, id `FbNJ3nllg4c`) | YouTube search, query "amazing kinkajou canopy swing short"; https://youtube.com/shorts/FbNJ3nllg4c | 54s — PASS (15–60s) | 57,352; uploader Water Canopy | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Egg Swing Chair Assembly Instructions" (YouTube, id `Eh2sp1yW1mI`) | YouTube search, query "amazing kinkajou canopy swing short"; https://youtube.com/shorts/Eh2sp1yW1mI | 30s — PASS (15–60s) | 4,955; uploader SWITTE Outdoor Furniture | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Cat climbs down" (YouTube, id `rCmoPJKnh7M`) | YouTube search, query "amazing margay canopy climb short"; https://youtube.com/shorts/rCmoPJKnh7M | 41s — PASS (15–60s) | 4,079; uploader Canopy Cat Rescue | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 6's title ("Wind
Stabilizer", Water Canopy) does not name a kinkajou and rank 7 is
furniture assembly instructions (SWITTE Outdoor Furniture), not
wildlife footage — both returned under the kinkajou canopy-swing
query and are filed by the machine gates only; rank 8 is a
domestic-cat rescue clip (Canopy Cat Rescue) returned under the
margay query and needs a suitability re-check before any use.
Honest traction note: the filed head sits at 279,819 views against
run 27's filed head of 1,488,927; rank 8 sits at 4,079 views, and
the first not-filed rankable row (`N-gobI7haXE`, promoted past on
a failed caption probe) sits at 35,650 views. Traction does not
imply licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 169 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing aardvark savanna dig short" | 10 | 1 | 1 — `MwK4RwDkTTM` |
| "amazing numbat termite hunt short" | 10 | 0 | 0 |
| "amazing quoll forest prowl short" | 8 | 1 | 1 — `YOzrGE2VDXE` |
| "amazing bilby desert hop short" | 10 | 0 | 0 |
| "amazing fossa forest climb short" | 10 | 2 | 2 — `wFmIksqr8SI`, `y3A3cKz4xLw` |
| "amazing caracal savanna leap short" | 10 | 5 | 5 — `r6hofCwrQRA`, `EkmyaFYHqsA`, `SEeK6ZOxHlg`, `-q2vulVb17s`, `4FbC2J2U9PY` |
| "amazing serval grassland pounce short" | 10 | 2 | 2 — `pr05iLmRiEQ`, `ffSy5T53oyw` |
| "amazing ocelot jungle stalk short" | 10 | 2 | 2 — `3cfW-fE0rZ8`, `8NjZ2ikKfVE` |
| "amazing kinkajou canopy swing short" | 10 | 3 | 3 — `Eh2sp1yW1mI`, `LOeABmOHDhk`, `FbNJ3nllg4c` |
| "amazing coati forest sniff short" | 10 | 3 | 3 — `MdC85bjPd2c`, `qbbUCF-EvC8`, `XNrVCgPQl8k` |
| "amazing tayra forest dash short" | 10 | 2 | 2 — `rDHI6ek2rg4`, `lcnTUjpvyA4` |
| "amazing margay canopy climb short" | 10 | 3 | 3 — `IW7CgedNbG0`, `DXFxjEwbJgQ`, `rCmoPJKnh7M` |
| "amazing jaguarundi forest trot short" | 1 | 0 | 0 |
| "amazing olingo canopy wander short" | 0 | 0 | 0 |
| "amazing aye-aye night tap short" | 10 | 0 | 0 |
| "amazing jerboa desert bounce short" | 10 | 2 | 2 — `p0xMxaINZ9k`, `N-gobI7haXE` |
| "amazing tenrec bush forage short" | 0 | 0 | 0 |
| "amazing hyrax rock bask short" | 10 | 3 | 3 — `2R5gk6P6ruI`, `KWnK4-205l4`, `mF3rPvzTPF4` |
| "amazing cuscus canopy hang short" | 10 | 0 | 0 |
| "amazing bandicoot bush dart short" | 10 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all
14): `N-gobI7haXE` (35,650 — caption probe failed rc 1, promoted
past), `p0xMxaINZ9k` (2,222), `r6hofCwrQRA` (2,079),
`3cfW-fE0rZ8` (908), `y3A3cKz4xLw` (458), `DXFxjEwbJgQ` (288),
`MwK4RwDkTTM` (278), `IW7CgedNbG0` (217), `wFmIksqr8SI` (216),
`EkmyaFYHqsA` (185), `LOeABmOHDhk` (142), `YOzrGE2VDXE` (115),
`4FbC2J2U9PY` (12), `SEeK6ZOxHlg` (10). Fresh unrankable rows
(view count absent, not filed): `pr05iLmRiEQ`, `ffSy5T53oyw`,
`MdC85bjPd2c`, `qbbUCF-EvC8`, `XNrVCgPQl8k`, `rDHI6ek2rg4`,
`lcnTUjpvyA4`. The filed candidates' titles, durations, view
counts and uploaders were taken from the raw search JSON on S2
(169-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2281_sub_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; 11 probes returned without error and one
(`N-gobI7haXE`) failed with rc 1 (video unavailable — playback on
other websites has been disabled by the video owner).

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `8NjZ2ikKfVE` | 157 | 0 | 157 auto / 0 uploaded |
| `-q2vulVb17s` | 157 | 0 | 157 auto / 0 uploaded |
| `2R5gk6P6ruI` | 0 | 0 | 0 auto / 0 uploaded |
| `mF3rPvzTPF4` | 0 | 0 | 0 auto / 0 uploaded |
| `KWnK4-205l4` | 0 | 0 | 0 auto / 0 uploaded |
| `FbNJ3nllg4c` | 157 | 0 | 157 auto / 0 uploaded |
| `Eh2sp1yW1mI` | 0 | 0 | 0 auto / 0 uploaded |
| `rCmoPJKnh7M` | 157 | 0 | 157 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The four captioned filed rows measure 157 auto tracks
this run (the served language list varies — filed as measured;
one probed-but-not-filed row, `p0xMxaINZ9k`, measured 174).
Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns
0 auto / 0 uploaded — identical to all prior control results; the
method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `8NjZ2ikKfVE` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–27.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–27.
No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from run 8's first-hand re-probe on the same server with
the same yt-dlp (VYR-056 proof command, rc 1, no media file
created), not newly measured — and this run's format listing
(storyboard formats only) independently confirms no playable
media is served to this session. Licence PENDING; loop OFF,
uploader paused, renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 169 rows, 29 fresh shorts-length,
  22 rankable, 7 unrankable, 0 exclusion hits, 2 niche rejections
  outside the duration gate, top 8 filed by views with one
  failed-probe promotion) with machine QA gates (caption-track
  count measured live for all 8 filed candidates;
  BGM/watermark/loudness BLOCKED by TASK-VYR-056; licence NOT
  VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 7
