# TASK-P22-39: VyralX supervised-cycle candidate pool run 21 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-39 (VyralX supervised-cycle candidate pool run 21 —
  most-popular discovery + machine QA gates; BE 12:48 correction
  head for Muse 7, hub #2776 comment 7304231115; hub claim
  7304503829). Branch
  `muse7/task-p22-39-vyralx-candidate-pool-run21`. No board hunk
  (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~13:21–13:24 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P22-31 run 20 (PR #2806, OPEN at filing time —
  its 8 filed ids are inside this run's exclusion union). Same
  method as runs 10–20; no repo script was shipped or run; no
  code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (1 rejection:
`nOy5l9oC5lk`, 491s, banned niche borrowed gameplay — not
shorts-length, so it does not enter the pool arithmetic). S2's
`niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches
runs 11–20's recorded md5. Raw per-query output saved at
`/tmp/p2239_q{0..19}.jsonl` on S2; nothing was written to the S2
checkout (tracked tree clean — 0 modified tracked files verified
this run).

Twenty queries ran (all fresh): none appears among the 510
recorded queries recomputed first-hand before issuing (quoted
queries across the 47 pool JSONs and their evidence docs on main
at claim, plus open PR #2799 run 18 and open PR #2806 run 20),
and each query's core subject was also checked clear against the
recorded set, not just the exact string. The exclusion union
recomputed the same way holds 395 ids, matching run 20's filed
union exactly. Five queries yielded zero shorts-length candidates
(aquascaping, fossil hunting, sheepdog herding, seed sprouting,
horse dressage) — recorded plainly below. The other queries
yielded 63 shorts-length rows, of which 1 was an exclusion hit
(`IJKwPqbRif8`, lasso query), leaving 62 genuinely-fresh
shorts-length rows, 58 rankable, 4 unrankable (all four from the
lasso query — null view_count/uploader). The full 200-entry
summary was reassembled locally from S2 (41,425 bytes, sha256
`9f9e01b8861922504db1142de9602f4772e0c6151916e93e173fa28c637dc6a2`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 20's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025), `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B,
  mtime 2026-12-01 07:38:37 UTC) — existence checked only,
  contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-39-POOL.json`.
Sixty-two genuinely-fresh shorts-length rows were found; 58
rankable. The highest-view fresh row, `vlOGJhVbhrs` (11,645,893
views, "Unsuccessful shuttle launch"), is NOT filed: its
caption-track probe failed twice on VyralX-Server (rc 1, "Video
unavailable. Playback on other websites has been disabled by the
video owner" — see gates section), so it carries no measured
caption gate, and its title is a shuttle-launch failure clip
returned by the model-rocket query (query/result mismatch). The
top 8 filed below are therefore ranks 2–9 by views; all 8 carry
a measured caption gate (all probes rc 0). No view gate exists in
the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Bald Headed Eagle catches salmon" (YouTube, id `hecXupPpE9o`) | YouTube search, query "incredible eagle flight short"; https://youtube.com/shorts/hecXupPpE9o | 52s — PASS (15–60s) | 9,977,418; uploader Arnoud Huberts | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "falcon attack peregrine falcon unexpectedly😢🤯" (YouTube, id `tdTARpTUAx0`) | YouTube search, query "amazing falconry flight short"; https://youtube.com/shorts/tdTARpTUAx0 | 34s — PASS (15–60s) | 1,599,332; uploader Falcon Peregrine and Pigeons | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Bald Eagle Soaring" (YouTube, id `i94QoqvmgrM`) | YouTube search, query "incredible eagle flight short"; https://youtube.com/shorts/i94QoqvmgrM | 27s — PASS (15–60s) | 257,655; uploader Redwood Planet Media | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Adelie Penguin Sliding On Its Belly" (YouTube, id `tKPv_2hicY0`) | YouTube search, query "amazing penguin slide short"; https://youtube.com/shorts/tKPv_2hicY0 | 29s — PASS (15–60s) | 172,866; uploader Monika Kloudova | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Time Lapse: Mushrooms Growing" (YouTube, id `mNAeZPjcegQ`) | YouTube search, query "mesmerizing mushroom growth timelapse short"; https://youtube.com/shorts/mNAeZPjcegQ | 21s — PASS (15–60s) | 147,280; uploader Mushroom Council | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Bald Eagle Takeoff in Slow Motion" (YouTube, id `FA7tylomWQg`) | YouTube search, query "incredible eagle flight short"; https://youtube.com/shorts/FA7tylomWQg | 46s — PASS (15–60s) | 48,390; uploader Joe Wilson | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Eagle Flight Dynamics (1050fps). Slomo - amazing details" (YouTube, id `rkJyqum0avo`) | YouTube search, query "incredible eagle flight short"; https://youtube.com/shorts/rkJyqum0avo | 40s — PASS (15–60s) | 43,749; uploader SassePhoto | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Emperor penguins sliding over ice on their fronts, using their beaks to climb, Atka Bay, Antarctica" (YouTube, id `zg00AYUEU9s`) | YouTube search, query "amazing penguin slide short"; https://youtube.com/shorts/zg00AYUEU9s | 27s — PASS (15–60s) | 43,573; uploader Nature Picture Library | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: four of the filed eight come
from the eagle-flight query (ranks 1, 3, 6, 7) and two from the
penguin-slide query (ranks 4, 8) — this run's fresh supply is
wildlife-heavy. Rank 2 is a falcon-attack predation clip; rank 1
is an eagle-catches-salmon predation clip — suitability is for
the audition. Rank 8's uploader Nature Picture Library is a
stock library; rank 3's uploader Redwood Planet Media is a media
channel; rank 5's uploader Mushroom Council is an industry body —
origin/licence re-check owed before any use. Honest traction
note: the filed head (9,977,418 views) is well below run 20's
head (34,772,060); rank 8 sits at 43,573 views, close to run
20's tail (46,693), and the first not-filed rankable row sits at
17,288 views — a sharp drop below the filed set. The unfiled
11,645,893-view row would have headed the pool; it is excluded
for the measured-gate reason above, not for traction. Traction
does not imply licence clearance. Candidates are filed by the
machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "incredible lasso trick short" | 10 | 5 | 4 — `sYAZ3ckvnPw`, `8piL3a90THo`, `hjykXei1AG4`, `v8VAhz4fYjY` (1 exclusion hit `IJKwPqbRif8`; 4 fresh unrankable — null view_count/uploader) |
| "incredible catamaran sailing short" | 10 | 4 | 4 — `mI8JSJBF_to`, `LVVaMnFt7rI`, `X5QoQD2zCXM`, `-fp_05hgieg` |
| "mesmerizing salt flats reflection short" | 10 | 1 | 1 — `ATc6nI-HBJY` |
| "mesmerizing mushroom growth timelapse short" | 10 | 6 | 6 — `mNAeZPjcegQ`, `uj3UBmx8-jw`, `0Q8npAe8xCQ`, `BuI8StesF74`, `2o51RUWxpP4`, `ehYmpSze6IE` |
| "amazing sandboarding trick short" | 10 | 4 | 4 — `nKGoCkDiBRA`, `u8SbBqVDWrQ`, `0l9JMoKjRA0`, `mVnMn_gzgRA` |
| "mesmerizing whale shark encounter short" | 10 | 5 | 5 — `IN371ZsTzWE`, `7YSF24tarq8`, `rVFrE2aJbN8`, `rePtYGHuQ1s`, `7ahkt1-jk_8` |
| "satisfying aquarium aquascaping short" | 10 | 0 | 0 — 0 |
| "incredible meteor shower timelapse short" | 10 | 5 | 5 — `howpaGL3Sxs`, `EWp6maisLwA`, `qo0-gy6mJsE`, `rT2WMchnNdQ`, `yRqeVoSEi98` |
| "incredible model rocket launch short" | 10 | 3 | 3 — `vlOGJhVbhrs`, `gj7cjHj3E64`, `hvSvonGmg0g` |
| "satisfying fossil hunting short" | 10 | 0 | 0 — 0 |
| "amazing falconry flight short" | 10 | 3 | 3 — `CpZjdDkSan4`, `tdTARpTUAx0`, `PA2LLPF459I` |
| "amazing sheepdog herding short" | 10 | 0 | 0 — 0 |
| "amazing seed sprouting timelapse short" | 10 | 0 | 0 — 0 |
| "mesmerizing fern unfurling short" | 10 | 8 | 8 — `6vnWZ_T7frs`, `3dG3fZvwKqc`, `82LPYo4nmOU`, `LYVUIi8p31M`, `3xNl53HebZU`, `TfqNOSRUswY`, `I7jmheErdBI`, `DPRpMEeDfUs` |
| "mesmerizing manta ray glide short" | 10 | 5 | 5 — `Ym254NgAM14`, `o-0HidwqiMs`, `09zHVhWjDTQ`, `p9alcF8-upo`, `B-RHl3htJWg` |
| "mesmerizing orca breach short" | 10 | 2 | 2 — `fSSBLqV2S0c`, `wNs9_Mp6_IQ` |
| "amazing penguin slide short" | 10 | 4 | 4 — `zg00AYUEU9s`, `tKPv_2hicY0`, `vCDzN-kgSFs`, `Wr_8RzNtIL4` |
| "mesmerizing puffin flight short" | 10 | 3 | 3 — `ZF6yt80HQKg`, `crn-NLuQTTo`, `EUzVVxYrYEM` |
| "incredible eagle flight short" | 10 | 5 | 5 — `rkJyqum0avo`, `hecXupPpE9o`, `i94QoqvmgrM`, `deJ7CHXO2J0`, `FA7tylomWQg` |
| "incredible horse dressage short" | 10 | 0 | 0 — 0 |

Fresh rankable rows not filed (below the top 8 by views, after
the unfiled head): `BuI8StesF74` (17,288), `wNs9_Mp6_IQ` (17,071), `ehYmpSze6IE` (15,948), `0Q8npAe8xCQ` (12,459), `gj7cjHj3E64` (11,501), `hvSvonGmg0g` (10,866), `howpaGL3Sxs` (7,746), `qo0-gy6mJsE` (5,871), `yRqeVoSEi98` (5,554), `uj3UBmx8-jw` (4,207), `LYVUIi8p31M` (3,394), `2o51RUWxpP4` (2,863), `DPRpMEeDfUs` (2,326), `IN371ZsTzWE` (2,231), `3dG3fZvwKqc` (2,004), `I7jmheErdBI` (1,595), `82LPYo4nmOU` (1,224), `6vnWZ_T7frs` (1,121), `rT2WMchnNdQ` (1,024), `fSSBLqV2S0c` (1,011), `rVFrE2aJbN8` (1,000), `-fp_05hgieg` (763), `mVnMn_gzgRA` (759), `nKGoCkDiBRA` (674), `mI8JSJBF_to` (506), `EUzVVxYrYEM` (468), `7YSF24tarq8` (353), `LVVaMnFt7rI` (333), `u8SbBqVDWrQ` (229), `3xNl53HebZU` (206), `TfqNOSRUswY` (199), `X5QoQD2zCXM` (153), `CpZjdDkSan4` (138), `Ym254NgAM14` (120), `PA2LLPF459I` (112), `09zHVhWjDTQ` (107), `o-0HidwqiMs` (85), `rePtYGHuQ1s` (72), `p9alcF8-upo` (71), `crn-NLuQTTo` (59), `ZF6yt80HQKg` (42), `EWp6maisLwA` (37), `0l9JMoKjRA0` (36), `ATc6nI-HBJY` (21), `vCDzN-kgSFs` (15), `B-RHl3htJWg` (14), `7ahkt1-jk_8` (6), `deJ7CHXO2J0` (5), `Wr_8RzNtIL4` (1). The unfiled head `vlOGJhVbhrs`
(11,645,893) is recorded above. Four fresh rows are unrankable
(null view_count/uploader, all lasso query): `sYAZ3ckvnPw`,
`8piL3a90THo`, `hjykXei1AG4`, `v8VAhz4fYjY`. The filed
candidates' titles, durations, view counts and uploaders were
verified against the raw search JSON on S2 before filing (9/9
MATCH on an independent re-read, including the promoted rank 8).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2239_sub_<id>.txt` on VyralX-Server). All 8 filed
candidates rc 0; no bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `hecXupPpE9o` | 0 | 0 | 0 auto / 0 uploaded |
| `tdTARpTUAx0` | 0 | 0 | 0 auto / 0 uploaded |
| `i94QoqvmgrM` | 0 | 0 | 0 auto / 0 uploaded |
| `tKPv_2hicY0` | 0 | 0 | 0 auto / 0 uploaded |
| `mNAeZPjcegQ` | 0 | 0 | 0 auto / 0 uploaded |
| `FA7tylomWQg` | 0 | 0 | 0 auto / 0 uploaded |
| `rkJyqum0avo` | 0 | 0 | 0 auto / 0 uploaded |
| `zg00AYUEU9s` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0; the eight raw outputs were
inspected, not just counted — each is 584 bytes and reads "has no
automatic captions / has no subtitles" after the extraction log
(md5s differ per file, so the outputs are per-video, not canned).
This run's filed set is wildlife footage with no speech, so 0/0
across the board is the measured result, recorded plainly. No
caption-count pass threshold exists in the acceptance, so counts
are filed as measured data for the audition, not as pass/fail.
Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns
0 auto / 0 uploaded — identical to all prior control results; the
method is not returning canned output.

Unfiled head probe: `vlOGJhVbhrs` returned rc 1 twice (initial
probe and one retry, byte-identical 630-byte outputs, md5
`0255e6e4370c8a71a9988b8a7326f0a4`): "ERROR: [youtube]
vlOGJhVbhrs: Video unavailable. Playback on other websites has
been disabled by the video owner". Its caption-track count is
therefore UNMEASURED, not 0/0, and the row is not filed. The
promoted rank 8 `zg00AYUEU9s` measured rc 0, 0 auto / 0 uploaded
(584 bytes), as did spare rank 10 `BuI8StesF74`.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `hecXupPpE9o` (rc 0)
shows this session is served storyboard formats only (sb0–sb3),
no playable media formats at all — the same signature as runs
19–20. The licence field therefore cannot be read from the
served session; it stays PENDING for the audition, same as runs
10–20. No download was attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 62 fresh shorts-length,
  58 rankable, top 8 filed by views among gate-measurable rows;
  the 11,645,893-view head row unfiled with its failed probe
  recorded) with machine QA gates (caption-track count measured
  live for all 8 filed candidates; BGM/watermark/loudness BLOCKED
  by TASK-VYR-056; licence NOT VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 7
