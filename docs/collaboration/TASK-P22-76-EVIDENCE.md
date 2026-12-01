# TASK-P22-76: VyralX supervised-cycle candidate pool run 27 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-76 (VyralX supervised-cycle candidate pool run 27 —
  most-popular discovery + machine QA gates; assigned to Muse 7 as
  queue-next by WATCH432 section 4, hub #2776 comment 7309044139,
  claimable when the verdict column dropped below 10; hub claim
  7309462124). Branch `muse7/task-p22-76-vyralx-candidate-pool-run27`
  @ main `d3908e5b`. No board hunk (board flips are
  coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~17:05–17:15 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-69 run 26 (PR #2853, OPEN at filing time);
  TASK-P22-64 run 25 (PR #2843, OPEN at filing time, paired verdict
  filed). Same method as runs 10–26; no repo script was shipped or
  run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0 rejections).
S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d`
matches runs 11–26's recorded md5. Raw per-query output saved at
`/tmp/p2276_q{0..19}.jsonl` on S2; nothing was written to the S2
checkout (tracked tree clean — 0 modified tracked files verified
this run, before and after).

Twenty queries ran (all fresh exact strings): none appears among
the 248 recorded queries recomputed first-hand before issuing
(queries across the 53 pool JSONs on main at claim, plus open
PR #2843 run 25 and open PR #2853 run 26). Honest deviation,
recorded plainly: four query subjects (meerkat, sloth, hedgehog,
manatee) also appeared in run 26 under different exact phrasing;
run 26's stricter core-subject check was not fully replicated for
those four. The exclusion union recomputed the same way holds 436
ids. All 20 queries yielded shorts-length candidates. The run
returned 200 rows, of which 64 were shorts-length and 0 were
exclusion hits, leaving 64 genuinely-fresh shorts-length rows: 54
rankable by views and 10 unrankable (view count absent in the flat
search row). One run-26 unrankable id (`H3gTD_CtITs`) reappeared
unrankable under the manatee query; it is not filed. The full
200-entry summary was reassembled locally from S2 (45,669 bytes,
sha256
`e183f0387437167ac3248ed187d4aff889b4f841281b9851a2d56a61d64ea0f5`).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 26's reading earlier today. Discovery writes only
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

Machine-readable pool: `docs/collaboration/TASK-P22-76-POOL.json`.
Sixty-four genuinely-fresh shorts-length rows were found; 54
rankable by views, 10 unrankable. The top 8 filed below are the
eight highest-view rankable fresh rows with a successful caption
probe; all 8 carry a measured caption gate. Rank 8 by views
(`xlcuOwzqOGs`, 42,381) was promoted past: its caption probe
failed (rc 1), so rank 9 (`RNdZa3mLebo`) is filed as #8. No view
gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Hedgehog and her babies  Part 1" (YouTube, id `XnyC0gkokP0`) | YouTube search, query "amazing hedgehog garden scurry short"; https://youtube.com/shorts/XnyC0gkokP0 | 36s — PASS (15–60s) | 1,488,927; uploader Stpthailand | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Pangolin does its T. rex walk, climbs on couch, has a snooze" (YouTube, id `mR3rReuBO_s`) | YouTube search, query "amazing pangolin forest walk short"; https://youtube.com/shorts/mR3rReuBO_s | 40s — PASS (15–60s) | 954,524; uploader Earth Touch | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "River Otter Sliding on Snow!" (YouTube, id `iBB0OLOkvIU`) | YouTube search, query "amazing river otter slide short"; https://youtube.com/shorts/iBB0OLOkvIU | 18s — PASS (15–60s) | 797,010; uploader Barrett Hedges | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Fox Dives Headfirst Into Snow (In Slow Motion)" (YouTube, id `kYYcbq6aZvA`) | YouTube search, query "amazing arctic fox snow pounce short"; https://youtube.com/shorts/kYYcbq6aZvA | 16s — PASS (15–60s) | 157,451; uploader Brain Farm | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Flamingo Flamenco - Teaser - Studio100 Film" (YouTube, id `Vclle-Djec0`) | YouTube search, query "amazing flamingo lagoon dance short"; https://youtube.com/shorts/Vclle-Djec0 | 53s — PASS (15–60s) | 60,418; uploader Studio 100 International | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "HD Arctic Fox Dives Headfirst Into Snow \| arctic fox hunting technique" (YouTube, id `CWvmX-UJ5PA`) | YouTube search, query "amazing arctic fox snow pounce short"; https://youtube.com/shorts/CWvmX-UJ5PA | 20s — PASS (15–60s) | 52,567; uploader os rb | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "The Slide - Giant River Otters" (YouTube, id `po6pap6E0Ok`) | YouTube search, query "amazing river otter slide short"; https://youtube.com/shorts/po6pap6E0Ok | 42s — PASS (15–60s) | 50,101; uploader LA Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Can You Walk Like a Pangolin? Curious Wild Animal Behavior" (YouTube, id `RNdZa3mLebo`) | YouTube search, query "amazing pangolin forest walk short"; https://youtube.com/shorts/RNdZa3mLebo | 58s — PASS (15–60s) | 39,205; uploader NikelaWildlife | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 5 is a film teaser
(Studio 100 International), not wildlife footage; rank 2's
pangolin is indoors on a couch (Earth Touch) and needs an
origin/suitability re-check before any use. Honest traction note:
the filed head sits at 1,488,927 views against run 26's filed
head of 75,710; rank 8 sits at 39,205 views, and the first
not-filed rankable row (`xlcuOwzqOGs`, promoted past on a failed
caption probe) sits at 42,381 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing meerkat sentry stand short" | 10 | 4 | 4 — `FLa0uqvmT18`, `M89V-BYh8v0`, `mtH0cF_xOzg`, `On1Ahb1EiOQ` |
| "amazing red panda bamboo climb short" | 10 | 2 | 2 — `D-hPqZTHRvk`, `2fKmMfJN7e4` |
| "amazing river otter slide short" | 10 | 7 | 7 — `WXShCZI3nyk`, `po6pap6E0Ok`, `iBB0OLOkvIU`, `z8L519hgxWw`, `4fd-DlnvTR0`, `-SG_e82E388`, `zTNjJU67vYw` |
| "amazing ring tailed lemur leap short" | 10 | 2 | 2 — `e6aljDML3Qc`, `9PqRGKJjpUo` |
| "amazing sloth canopy hang short" | 10 | 1 | 1 — `l6_nMqKBifE` |
| "amazing hedgehog garden scurry short" | 10 | 2 | 2 — `k6-wAoeuLRk`, `XnyC0gkokP0` |
| "amazing armadillo burrow dig short" | 10 | 7 | 7 — `bEfzr8OEVZk`, `t5WGsT_qIbY`, `DYJGNpEMbmQ`, `dS4vkhB-RCU`, `xlcuOwzqOGs`, `vDYHd8VE-wQ`, `p8JjyuwHGRk` |
| "amazing pangolin forest walk short" | 10 | 2 | 2 — `RNdZa3mLebo`, `mR3rReuBO_s` |
| "amazing manatee lagoon glide short" | 10 | 1 | 1 — `H3gTD_CtITs` |
| "amazing puffin cliff landing short" | 10 | 5 | 5 — `CfTkRFzYTU0`, `IdqNu7JoQMY`, `CdSHxdyf32I`, `_H-ZsFVWFqM`, `Pspj2qhM-eY` |
| "amazing snow leopard mountain prowl short" | 10 | 2 | 2 — `f3SlJAOuFa0`, `IjVol9GREII` |
| "amazing capybara river soak short" | 10 | 3 | 3 — `6sGYXzcCUe8`, `1EtCPS-jPxo`, `7iEsyvttC4I` |
| "amazing flamingo lagoon dance short" | 10 | 1 | 1 — `Vclle-Djec0` |
| "amazing mandarin duck pond swim short" | 10 | 3 | 3 — `lJ2-V5ZsE8A`, `DCFL4WXfW6M`, `H33JkblmHyI` |
| "amazing arctic fox snow pounce short" | 10 | 5 | 5 — `kYYcbq6aZvA`, `CWvmX-UJ5PA`, `hgk8wiSGgSc`, `p_3XoS8M_j8`, `dZtWM_cRXeo` |
| "amazing sea turtle reef glide short" | 10 | 3 | 3 — `2JyS_ryU-zU`, `4u2CA9FAQnE`, `4cqedkNZJjw` |
| "amazing hummingbird flower hover short" | 10 | 1 | 1 — `UIsFGRcqIEk` |
| "amazing koala eucalyptus climb short" | 10 | 3 | 3 — `XEttQ3C_7tY`, `evX4YNXQzL4`, `MMUlkf0d6Eo` |
| "amazing zebra savanna gallop short" | 10 | 6 | 6 — `0_t1LYrO5gw`, `WaY0mvXgUdM`, `T7hj6R4vDzk`, `jHdC5fuxQL8`, `i1ep24Hc3p0`, `cQSVjWJI3Io` |
| "amazing hippo river yawn short" | 10 | 4 | 4 — `eoQ2IQl0OIo`, `sJ5aHRDnkGY`, `5FS90P-30Jg`, `lu3Iqze5mgo` |

Fresh rankable rows not filed (below the filed 8 by views, first
20): `xlcuOwzqOGs` (42,381 — caption probe failed rc 1, promoted
past), `T7hj6R4vDzk` (36,683), `t5WGsT_qIbY` (32,518),
`evX4YNXQzL4` (31,004), `bEfzr8OEVZk` (15,999), `2fKmMfJN7e4`
(10,309), `z8L519hgxWw` (9,498), `i1ep24Hc3p0` (6,554),
`mtH0cF_xOzg` (6,343), `6sGYXzcCUe8` (5,688), `DYJGNpEMbmQ`
(5,542), `4fd-DlnvTR0` (5,383), `D-hPqZTHRvk` (4,367),
`WaY0mvXgUdM` (1,935), `1EtCPS-jPxo` (1,038), `hgk8wiSGgSc`
(861), `XEttQ3C_7tY` (748), `-SG_e82E388` (735), `dS4vkhB-RCU`
(590), `WXShCZI3nyk` (469). Fresh unrankable rows (view count
absent, not filed): `CfTkRFzYTU0`, `IdqNu7JoQMY`, `CdSHxdyf32I`,
`_H-ZsFVWFqM`, `Pspj2qhM-eY`, `UIsFGRcqIEk`, `eoQ2IQl0OIo`,
`sJ5aHRDnkGY`, `5FS90P-30Jg`, `lu3Iqze5mgo`. The filed
candidates' titles, durations, view counts and uploaders were
taken from the raw search JSON on S2 (200-entry summary sha256
above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2276_sub_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; 11 probes returned without error and one
(`xlcuOwzqOGs`) failed with rc 1.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `XnyC0gkokP0` | 0 | 0 | 0 auto / 0 uploaded |
| `mR3rReuBO_s` | 158 | 0 | 158 auto / 0 uploaded |
| `iBB0OLOkvIU` | 0 | 0 | 0 auto / 0 uploaded |
| `kYYcbq6aZvA` | 0 | 0 | 0 auto / 0 uploaded |
| `Vclle-Djec0` | 158 | 0 | 158 auto / 0 uploaded |
| `CWvmX-UJ5PA` | 158 | 0 | 158 auto / 0 uploaded |
| `po6pap6E0Ok` | 0 | 0 | 0 auto / 0 uploaded |
| `RNdZa3mLebo` | 158 | 0 | 158 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The four captioned rows measure 158 auto tracks this
run (the served language list varies — filed as measured).
Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns
0 auto / 0 uploaded — identical to all prior control results; the
method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `XnyC0gkokP0` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–26.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–26.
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
  discovery (20 fresh queries, 200 rows, 64 fresh shorts-length,
  54 rankable, 10 unrankable, 0 exclusion hits, top 8 filed by
  views with one failed-probe promotion) with machine QA gates
  (caption-track count measured live for all 8 filed candidates;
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
