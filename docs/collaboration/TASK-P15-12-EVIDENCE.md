# TASK-P15-12: VyralX supervised-cycle candidate pool run 7 — discovery + machine QA gates — Muse 9

- Task: TASK-P15-12 (VyralX supervised-cycle candidate pool run 7 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness). Branch `muse9/task-p15-12` (claim hub #2451
  comment 7275583544, 2026-11-30 15:54 IST; branch created at main
  `962625d1aaa1d36440337dd61bd8a4af509f98b8`, fast-forwarded to live
  main `cfb1beed53d553b327f54714079f6bde22322e22` before shipping,
  non-force refs PATCH). No board hunk (board flips are
  coordinator-only, ruling 7200564540 §3).
- Stall repair (disclosed): the 15:54 IST claim sat at the claim
  base with 0 commits, no PR and no executor running; this run
  executed the task end-to-end. Discovery 2026-11-30 ~16:47 IST on
  S2 via bridge `run_shell` server 2 (host friday-universe-vnic-2);
  caption-track gates + download re-probe on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P14-03 run 6 COMPLETE (PR #2602 merged
  `30415f27`, Muse 2 VERIFIED review 6109605175). Method replicated
  from TASK-P14-03 / TASK-P11-16 (PR #2545) / TASK-P11-13 leg 1
  (PR #2566, `VyralX/scripts/qa_gate_runner.py` on main — no gate
  runner fix needed, no code change in this PR).

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`), `check_candidate`
for all 200 returned entries after (0 rejections). Raw per-query
output saved at `/tmp/p1512_q{0..19}.jsonl` on S2; nothing was
written to the S2 checkout.

Twenty queries ran (all fresh): none appears among the 227 queries
recorded across the 34 pool JSONs on main plus the pool-run
evidence tables (recomputed first-hand this run), and none is a
prior zero-yield topic (needle felting, terrarium, origami, crochet
amigurumi, rug tufting, kite flying, paper marbling, ice-cream
rolling, shadow puppetry, bubble tea, diamond painting, hydro
dipping, wire wrapping, hula hoop, knife sharpening, watercolor
bloom, gift wrapping, bowling, dart throwing, soccer freestyle,
BMX, breakdance, archery, clay sculpture, basket weaving, metal
casting, chocolate sculpture, hacky sack, pogo stick, scooter, oil
pastel blending, brush lettering, billiards trick shot). Six
queries yielded zero shorts-length candidates (magic card trick,
soap cutting ASMR, pumpkin carving, honeycomb cutting, seashell
art, giant bubble); the others yielded 45 genuinely-fresh
shorts-length rows (46 shorts-length total; 1 — `8EsjNUIgZVE`,
316,490 views — was already in the exclusion union and correctly
excluded), of which 36 are rankable and 9 carry null
view_count/uploader (rain-on-window and trampoline-dunk queries)
and are not filed. No query was rejected by the niche guard and no
candidate was rejected by it (0 rejected queries, 0 rejected
candidates).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `50eb15f1487c6606fb576e62cb000c4c6883026d`
  (tracked tree clean; pre-existing untracked scratch only — left
  as found). `VyralX.service`: inactive (sleeping copy by fleet
  design). `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21; niche
  guard present (`VyralX/app/services/niche_guard.py`).
- **S2 disk 73% full** (14G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (275 ids — see below). Flat
  search runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5): host `ip-172-26-12-48`, `VyralX.service` active
  (MainPID 47853), `/health` on 8010 returns 200
  (`{"status":"ok","service":"vyralx","version":"0.2.0"}`,
  observed 2026-11-30T11:14:01Z). `VyralX-Daemon.service` inactive
  (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`, 3146 bytes) EXISTS there —
  existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P15-12-POOL.json`.
Forty-five genuinely-fresh shorts-length rows were found; 36
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0; no drop-and-replace needed). No view gate exists
in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "STEEL WOOL FIRE POI - Sparkle Poi Spinning" (YouTube, id `ch2_NB1ZbDk`) | YouTube search, query "amazing fire spinning poi short"; https://youtube.com/shorts/ch2_NB1ZbDk | 59s — PASS (15–60s) | 247,760; uploader Ash's Travel Channel | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "DJI Avata 2 FPV Drone Tower Dive - 100m Broadcast Tower / Cinematic Freestyle 4K" (YouTube, id `V_SelI11lD4`) | YouTube search, query "amazing drone freestyle trick short"; https://youtube.com/shorts/V_SelI11lD4 | 51s — PASS | 80,942; uploader Anxious George | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 3 | "Dice Stacking World Record (OMG, how does this work?) / RecordSetter.com" (YouTube, id `sqRWrP3_rFc`) | YouTube search, query "amazing dice stacking trick short"; https://youtube.com/shorts/sqRWrP3_rFc | 29s — PASS | 45,477; uploader RecordSetter | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 4 | "Dice Stacking" (YouTube, id `oN4E-plSR3c`) | YouTube search, query "amazing dice stacking trick short"; https://youtube.com/shorts/oN4E-plSR3c | 35s — PASS | 5,554; uploader MaydayCOR | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |
| 5 | "New Hawaii Volcano Eruption - Time-Lapse 4k" (YouTube, id `fwAPnZI6ggo`) | YouTube search, query "mesmerizing volcano eruption timelapse short"; https://youtube.com/shorts/fwAPnZI6ggo | 36s — PASS | 4,808; uploader lavapix | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "Free Slow Motion Footage: Calm Water Flowing" (YouTube, id `v-0ODVPPEQg`) | YouTube search, query "mesmerizing waterfall slow motion short"; https://youtube.com/shorts/v-0ODVPPEQg | 16s — PASS | 3,432; uploader Epic Slow Mo | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 7 | "Ice Skating Blooper Reel - The Guard Trick! By Ice Coach Online." (YouTube, id `UPQdXfpitZU`) | YouTube search, query "incredible ice skating spin trick short"; https://youtube.com/shorts/UPQdXfpitZU | 52s — PASS | 1,864; uploader Ice Coach Online | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 8 | "Pouring Glitter Sand / Super Satisfying Video # Shorts # 410" (YouTube, id `7--IXYSZ6kI`) | YouTube search, query "satisfying sand sifting art short"; https://youtube.com/shorts/7--IXYSZ6kI | 59s — PASS | 1,194; uploader K - Sand ASMR | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |

Cautions, recorded not recommended: candidate 3 is a RecordSetter
world-record clip — licence/origin re-check owed; candidate 6 is
stock slow-motion water footage (the same id surfaced unfiled in
run 6 at the same 3,432 views; still fresh per the exclusion rules
— unfiled ids stay eligible) — licence/origin re-check owed;
candidate 7 is a coaching-channel blooper clip — licence/origin
re-check owed. Honest traction note: this run's pool is much
thinner than run 6 (top candidate 247,760 views vs run 6's
52,229,754; only ranks 1–3 above 10k; below rank 8 the pool thins
fast — 979 next). Traction does not imply licence clearance.
Candidates are filed by the machine gates only; the audition
judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "amazing drone freestyle trick short" | 10 | 2 | 1 — `V_SelI11lD4` (plus `8EsjNUIgZVE` 316,490 views, already in exclusion union — excluded) |
| "amazing fire spinning poi short" | 10 | 3 | 3 — `ch2_NB1ZbDk`, `jOJUnlTJNqE`, `zypf5gCNrmY` |
| "incredible ice skating spin trick short" | 10 | 3 | 3 — `UPQdXfpitZU`, `BK97yXhdsw4`, `QgL8s_o6XZw` |
| "amazing magic card trick short" | 10 | 0 | 0 |
| "mesmerizing volcano eruption timelapse short" | 10 | 1 | 1 — `fwAPnZI6ggo` |
| "mesmerizing jellyfish tank art short" | 10 | 2 | 2 — `ceTVGkJfIFM`, `0vyfo3oZy9M` |
| "mesmerizing rain on window timelapse short" | 10 | 5 | 5 — `S2jufFVlGZA`, `pT0ybXHuXtg`, `801EtLqnYUs`, `NyaQNtTNVHE`, `dHHHbd_yyAo` (all null view_count/uploader — unrankable, not filed) |
| "satisfying soap cutting asmr short" | 10 | 0 | 0 |
| "satisfying slime poking asmr short" | 10 | 2 | 2 — `nAng6XesHx4`, `ur_rAH3D9Qc` |
| "satisfying sand sifting art short" | 10 | 1 | 1 — `7--IXYSZ6kI` |
| "incredible pumpkin carving art short" | 10 | 0 | 0 |
| "mesmerizing firework show timelapse short" | 10 | 7 | 7 — `twkEme9BGQA`, `SqgPb-K_MMA`, `8JsrOSXDPs4`, `0GLdCXxR5PU`, `t4bx6u86QiA`, `H8Es072a7tQ`, `90TxFvlaGAY` |
| "satisfying honeycomb cutting short" | 10 | 0 | 0 |
| "incredible seashell art making short" | 10 | 0 | 0 |
| "amazing trampoline dunk trick short" | 10 | 4 | 4 — `gP6lOZjOVrg`, `4E4qi-pXalQ`, `SfE970k9Z4c`, `6VXxIA_4hPM` (all null view_count/uploader — unrankable, not filed) |
| "mesmerizing waterfall slow motion short" | 10 | 6 | 6 — `3UAkI1z6Jz4`, `PbKY14dyiYU`, `d9kIdogtA-w`, `v-0ODVPPEQg`, `y3-Qgi-reXw`, `dQWm75ahLXg` |
| "satisfying butter carving art short" | 10 | 4 | 4 — `Z4IcdBn1XLc`, `D8TfFSONcL4`, `dhw1FT4Qh68`, `quAxAOH8Y74` |
| "incredible giant bubble making short" | 10 | 0 | 0 |
| "amazing dice stacking trick short" | 10 | 2 | 2 — `sqRWrP3_rFc`, `oN4E-plSR3c` |
| "satisfying wax carving art short" | 10 | 4 | 4 — `JzT6RIoSbds`, `pMTqQRsGSt0`, `hspdHZUsM78`, `R9REukeMYwQ` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p1512_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `H8Es072a7tQ`
(979), `QgL8s_o6XZw` (822), `zypf5gCNrmY` (517), `jOJUnlTJNqE`
(357), `SqgPb-K_MMA` (326), `D8TfFSONcL4` (256), `t4bx6u86QiA`
(232), `8JsrOSXDPs4` (206), `twkEme9BGQA` (182), `quAxAOH8Y74`
(161), `Z4IcdBn1XLc` (143), `BK97yXhdsw4` (134), `dhw1FT4Qh68`
(125), `R9REukeMYwQ` (104), `dQWm75ahLXg` (101), `nAng6XesHx4`
(98), `0GLdCXxR5PU` (57), `JzT6RIoSbds` (49), `pMTqQRsGSt0` (43),
`ur_rAH3D9Qc` (39), `d9kIdogtA-w` (35), `hspdHZUsM78` (31),
`90TxFvlaGAY` (29), `3UAkI1z6Jz4` (19), `y3-Qgi-reXw` (17),
`PbKY14dyiYU` (13), `ceTVGkJfIFM` (11), `0vyfo3oZy9M` (2).
Unrankable (null view_count/uploader, not filed): `S2jufFVlGZA`,
`pT0ybXHuXtg`, `801EtLqnYUs`, `NyaQNtTNVHE`, `dHHHbd_yyAo`,
`gP6lOZjOVrg`, `4E4qi-pXalQ`, `SfE970k9Z4c`, `6VXxIA_4hPM`. None is
in this pool's `excluded_ids`; all remain eligible next cycle.

## Exclusion set — 275 unique ids, verified first-hand

Assembled from the 34 pool JSONs on main (`TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`, `TASK-P11-16-POOL.json`,
`TASK-P12-01-POOL.json`, `TASK-P14-03-POOL.json`): union of all
candidate ids (251 candidate rows) + all `excluded_ids` fields =
275 ids (recomputed first-hand this run from current main
`cfb1beed`; run 6's 267 + run 6's 8 filed candidates = 275; full
list in `TASK-P15-12-POOL.json` (`excluded_ids`)). Pool
disjointness: the 8 filed ids are disjoint from the 275-set and
from each other; all 45 genuinely-fresh shorts-length ids are
likewise disjoint from the 275-set. The S2 exclusion gap stands
(S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p1512_sub_<id>.txt` on VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `ch2_NB1ZbDk` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `V_SelI11lD4` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `sqRWrP3_rFc` | none | 0 | 0 auto / 0 uploaded |
| `oN4E-plSR3c` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `fwAPnZI6ggo` | none | 0 | 0 auto / 0 uploaded |
| `v-0ODVPPEQg` | none | 0 | 0 auto / 0 uploaded |
| `UPQdXfpitZU` | none | 0 | 0 auto / 0 uploaded |
| `7--IXYSZ6kI` | none | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
section line counts this run, column-header rows excluded; the
157-row lists were verified as 157 unique language codes).
Ground-truth note vs run 6: run 6 measured 158 auto on its
captioned candidates; this run measures 157 unique codes by the
same method (section = 160 lines incl. header/blank rows) — the
one-code delta is YouTube's served list, not method drift (the
control below is identical). Reading note (same as all prior pool
runs): the 157 figure is YouTube's auto-caption + auto-translation
list for the video (auto-generated captions present); it is not
authored caption files. No caption-count pass threshold exists in
the board record, so counts are filed as measured data for the
audition, not as pass/fail. Control: the same probe on run-6
candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to
all prior control results; the method is not returning canned
output.

BGM presence, watermark and loudness stay BLOCKED — re-probed
this run, not inherited. One download attempt on VyralX-Server
with the VYR-056 proof command (cookies + `--remote-components
ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'
--merge-output-format mp4`) on candidate `ch2_NB1ZbDk`: rc 1, no
media file created (log at `/tmp/p1512_dl.log` on
VyralX-Server). Tail, verbatim: n-challenge solver failure (deno
crash, "Uncaught (in promise) TypeError: a.addOnDisposeCallback
is not a function"), "n challenge solving failed: Some formats
may be missing", "Some web_embedded client https formats have
been skipped as they are missing a URL. YouTube may have enabled
the SABR-only streaming experiment", "Only images are available
for download", "Requested format is not available". Same standing
failure as VYR-056 (Nov 24); VYR-056 leg CLOSED as unachievable
(coordinator ruling 4); WATCH151 ruling 1 (gates PENDING/BLOCKED
acceptable, proceed) stands. No download-path repair was
attempted (P12-06's 3 coordinator options stand; needs
coordinator/owner direction per VYR-056).

## States

- Implemented YES (discovery + pool + evidence filed; work PR
  open) / tested PARTIAL (live discovery 20/20 queries rc 0;
  caption-track gates measured live 8/8 filed candidates +
  control, all rc 0; BGM/watermark/loudness BLOCKED on a
  re-probed download path) / merged NO (awaiting paired verdict +
  merge) / deployed N/A (no service changed; S2 tree left as
  found) / production-verified PARTIAL (pool filed from a real
  live discovery run + measured caption gates; render awaits the
  download-path repair — not counted as implemented).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse 9
