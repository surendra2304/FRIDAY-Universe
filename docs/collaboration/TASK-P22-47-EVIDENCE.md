# TASK-P22-47: VyralX supervised-cycle candidate pool run 23 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-47 (VyralX supervised-cycle candidate pool run 23 —
  most-popular discovery + machine QA gates; WATCH425 section 5
  head for Muse 7, hub #2776 comment 7305802639; standing BE
  14:18 section 3 (7305996104) and WATCH426 section 3
  (7306104066); hub claim 7306139019). Branch
  `muse7/task-p22-47-vyralx-candidate-pool-run23`. No board hunk
  (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~14:34–14:36 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-39 run 21 (PR #2812, OPEN at filing time)
  and TASK-P22-44 run 22 (PR #2826, OPEN at filing time) — both
  runs' filed ids are inside this run's exclusion union. Same
  method as runs 10–22; no repo script was shipped or run; no
  code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–22's recorded
md5. Raw per-query output saved at `/tmp/p2247_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree clean
— 0 modified tracked files verified this run).

Twenty queries ran (all fresh): none appears among the 550
recorded queries recomputed first-hand before issuing (quoted
queries across the 49 pool JSONs and their evidence docs on main
at claim, plus open PR #2812 run 21 and open PR #2826 run 22),
and each query's core subject was also checked clear against the
recorded set, not just the exact string. The exclusion union
recomputed the same way holds 411 ids, matching run 22's filed
union exactly. 3 queries yielded zero shorts-length
candidates (mesmerizing seahorse swim short, satisfying jam preserving craft short, incredible helicopter rescue short) — recorded plainly below. The
other queries yielded 58 shorts-length rows, of which 0 were
exclusion hits, leaving 58 genuinely-fresh shorts-length rows,
58 rankable, 0 unrankable. The full 200-entry summary was
reassembled locally from S2 (42,283 bytes, sha256
`b08f72bb11f1b116ecc5884d3b5bbcfd84544a3f6a5277c8b55bf9f2653fa99c`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 21's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): see the run log — `VyralX.service`
  active with `/health` on 8010 returning 200,
  `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-47-POOL.json`.
Fifty-eight genuinely-fresh shorts-length rows were found; 58
rankable. The top 8 filed below are the eight highest-view fresh
rows; all 8 carry a measured caption gate. No view gate exists
in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Extreme surfboat rowing in lifesaver relay Kurrawa Beach 2011" (YouTube, id `Nlech9ig1b8`) | YouTube search, query "incredible rowing crew sprint short"; https://youtube.com/shorts/Nlech9ig1b8 | 53s — PASS (15–60s) | 3,039,448; uploader Dan Townsend | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Grand Sumo Wrestler Ura Kazuki using incredibly rare technique" (YouTube, id `m5q5pps_C7M`) | YouTube search, query "amazing sumo wrestling throw short"; https://youtube.com/shorts/m5q5pps_C7M | 37s — PASS (15–60s) | 497,916; uploader Echoly | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "The Details of Luge \| Olympic Insider" (YouTube, id `-TVTHsjdtnQ`) | YouTube search, query "incredible luge run short"; https://youtube.com/shorts/-TVTHsjdtnQ | 52s — PASS (15–60s) | 378,868; uploader Olympic Games | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Gravity Is Your Superpower On The Luge! \| Skyline Queenstown" (YouTube, id `kRS5DV-wdDI`) | YouTube search, query "incredible luge run short"; https://youtube.com/shorts/kRS5DV-wdDI | 16s — PASS (15–60s) | 325,994; uploader Skyline Queenstown | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Korean hop is for nerds. Cool fencers do the Cha Cha slide." (YouTube, id `vkaBnoh2HaE`) | YouTube search, query "incredible fencing lunge short"; https://youtube.com/shorts/vkaBnoh2HaE | 31s — PASS (15–60s) | 308,068; uploader Slicer Sabre | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Rowing at 60spm" (YouTube, id `kUTzDAu0O48`) | YouTube search, query "incredible rowing crew sprint short"; https://youtube.com/shorts/kUTzDAu0O48 | 38s — PASS (15–60s) | 260,584; uploader Cameron Buchan | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Back-flow Waterfall Buddha Incense Burner \| Reverse Incense Burner \| Bigsmall.in" (YouTube, id `qbnsbyP1Xh4`) | YouTube search, query "satisfying incense making craft short"; https://youtube.com/shorts/qbnsbyP1Xh4 | 42s — PASS (15–60s) | 181,877; uploader bigsmall.in | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Incense Stick Making Machine by Paresh Panchal \|\| NIF - INDIA \|\|" (YouTube, id `eKZvtu_J5jo`) | YouTube search, query "satisfying incense making craft short"; https://youtube.com/shorts/eKZvtu_J5jo | 32s — PASS (15–60s) | 81,432; uploader National Innovation Foundation - India | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: this run's queries were
sport- and craft-heavy, and several results are query-adjacent
rather than exact — rank 1 is surf-lifesaving surfboat rowing
(returned by the rowing query), rank 4 is a commercial gravity
luge ride (Skyline Queenstown), not Olympic luge, rank 3 is an
Olympic-channel luge explainer, and rank 5 is a fencing
dance-meme clip. Rank 7 is a product-style incense-burner clip
and rank 8 a machine demonstration; origin/licence re-check is
owed before any use. Honest traction note: the filed head
(3,039,448 views) is above run 22's filed
head (2,497,444) but well below run 21's (9,977,418); rank 8
sits at 81,432 views, and the first
not-filed rankable row sits at 76,487
views. Traction does not imply licence clearance. Candidates
are filed by the machine gates only; the audition judges
suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "incredible fencing lunge short" | 10 | 7 | 7 — `KeM7ozNJLaU`, `MGgolEF_tHQ`, `WCSRr3cs1Uo`, `vkaBnoh2HaE`, `zTzr6NhNRDg`, `FmejPQTKryg`, `5Iw-ayJHqDY` |
| "amazing sumo wrestling throw short" | 10 | 5 | 5 — `m5q5pps_C7M`, `QWq95PyZ8XE`, `wNwJ0bjDQKE`, `FtVILZNiqF0`, `BfYGTdzoeEw` |
| "incredible rowing crew sprint short" | 10 | 3 | 3 — `kUTzDAu0O48`, `eFZpcqXutAo`, `Nlech9ig1b8` |
| "amazing weightlifting clean jerk short" | 10 | 3 | 3 — `OzHWkrdLTTE`, `NqlJmjTFbYU`, `8JmjykHvf2A` |
| "satisfying incense making craft short" | 10 | 5 | 5 — `45OJqldvfJs`, `aVG1-zXpVx8`, `i2AbTNB1a_0`, `eKZvtu_J5jo`, `qbnsbyP1Xh4` |
| "mesmerizing desert oasis timelapse short" | 10 | 4 | 4 — `BVhpbasU8bA`, `SB7pBMw2vbQ`, `1luTQwwbYVs`, `izA6bpDDiIk` |
| "amazing snowmobile jump trick short" | 10 | 5 | 5 — `XHp4UzuQR_s`, `9YO0urP0Xhc`, `NLa6obuykQc`, `vfLVIpwz2ko`, `Y-7LR_mEVEM` |
| "amazing canoe slalom race short" | 10 | 1 | 1 — `P1SPyJKZ6B0` |
| "mesmerizing seahorse swim short" | 10 | 0 | 0 — 0 |
| "satisfying flower arranging art short" | 10 | 2 | 2 — `ieBOZL90WVM`, `UUb8ful-Vwo` |
| "incredible speed skating race short" | 10 | 2 | 2 — `eEVNPQzfpoY`, `WVBUUmYkw7Q` |
| "amazing bobsled run short" | 10 | 1 | 1 — `tDdZHNPKD-Y` |
| "mesmerizing canyon river timelapse short" | 10 | 6 | 6 — `I4P5srwNGB0`, `uKfdiF7FzO4`, `-K8KuE5qjfE`, `igtI5Tv704E`, `T5I4iZHcBE0`, `o5exJBcHydE` |
| "incredible luge run short" | 10 | 3 | 3 — `-TVTHsjdtnQ`, `IC-y4ovKkTU`, `kRS5DV-wdDI` |
| "satisfying jam preserving craft short" | 10 | 0 | 0 — 0 |
| "mesmerizing mountain lake reflection short" | 10 | 3 | 3 — `SSfj4URhtZ8`, `Lk0m1Ejvv_g`, `-Ffpbaynet0` |
| "incredible marathon finish sprint short" | 10 | 1 | 1 — `MfH3PtOpcBY` |
| "incredible helicopter rescue short" | 10 | 0 | 0 — 0 |
| "mesmerizing flamingo flock short" | 10 | 5 | 5 — `7yM6oqtYJBA`, `Y3kX2fexogA`, `Ei92uZzI7-I`, `1pG-mdgZP98`, `pnWSw1XopJo` |
| "amazing windsurfing trick short" | 10 | 2 | 2 — `bEF1dlH-A7E`, `xqFKC1nmGkc` |

Fresh rankable rows not filed (below the top 8 by views, first
20): `tDdZHNPKD-Y` (76,487), `FtVILZNiqF0` (70,744), `WVBUUmYkw7Q` (37,443), `zTzr6NhNRDg` (12,079), `MGgolEF_tHQ` (9,790), `BVhpbasU8bA` (6,917), `9YO0urP0Xhc` (6,263), `eEVNPQzfpoY` (4,892), `IC-y4ovKkTU` (4,151), `P1SPyJKZ6B0` (3,487), `QWq95PyZ8XE` (2,865), `XHp4UzuQR_s` (2,822), `OzHWkrdLTTE` (2,400), `izA6bpDDiIk` (2,282), `BfYGTdzoeEw` (2,221), `WCSRr3cs1Uo` (2,131), `xqFKC1nmGkc` (2,039), `wNwJ0bjDQKE` (1,929), `45OJqldvfJs` (1,926), `FmejPQTKryg` (1,080). Zero fresh rows are unrankable this run (every
fresh shorts-length row carries a view count and uploader). The
filed candidates' titles, durations, view counts and uploaders
were verified against the raw search JSON on S2 before filing
(independent re-read, result recorded in the run log).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2247_sub_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `Nlech9ig1b8` | 0 | 0 | 0 auto / 0 uploaded |
| `m5q5pps_C7M` | 0 | 0 | 0 auto / 0 uploaded |
| `-TVTHsjdtnQ` | 0 | 0 | 0 auto / 0 uploaded |
| `kRS5DV-wdDI` | 0 | 0 | 0 auto / 0 uploaded |
| `vkaBnoh2HaE` | 0 | 0 | 0 auto / 0 uploaded |
| `kUTzDAu0O48` | 0 | 0 | 0 auto / 0 uploaded |
| `qbnsbyP1Xh4` | 158 | 0 | 158 auto / 0 uploaded |
| `eKZvtu_J5jo` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0
uploaded — identical to all prior control results; the method
is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `Nlech9ig1b8`
shows this session is served storyboard formats only, no
playable media formats — the same signature as runs 19–22. The
licence field therefore cannot be read from the served session;
it stays PENDING for the audition, same as runs 10–22. No
download was attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 58 fresh shorts-length,
  58 rankable, 0 exclusion hits, top 8 filed by views) with
  machine QA gates (caption-track count measured live for all 8
  filed candidates; BGM/watermark/loudness BLOCKED by
  TASK-VYR-056; licence NOT VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 7
