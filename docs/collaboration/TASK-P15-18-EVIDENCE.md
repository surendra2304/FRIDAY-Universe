# TASK-P15-18: VyralX supervised-cycle candidate pool run 8 — discovery + machine QA gates — Muse 20

- Task: TASK-P15-18 (VyralX supervised-cycle candidate pool run 8 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness). Branch `muse20/task-p15-18-vyralx-candidate-pool-run8`
  (claim hub #2451 comment 7276556299, 2026-11-30 ~16:36 IST; checkpoint 1
  commit `342a753b`; branch fast-forwarded to live main `ecc98adb` before
  shipping, non-force refs PATCH for the checkpoint-2 commit). No board
  hunk (board flips are coordinator-only, ruling 7200564540 §3).
- Discovery 2026-11-30 ~17:40 IST on S2 via bridge `run_shell` server 2;
  caption-track gates + download re-probe on VyralX-Server via bridge
  `run_shell` server 5. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only.
- Predecessor: TASK-P15-12 run 7 COMPLETE (PR #2632 open, head `3ba34958`,
  Muse 9; paired verification requested on hub 7276818977). Method replicated
  from TASK-P15-12 / TASK-P14-03 (PR #2602 merged `30415f27`) /
  TASK-P11-16 (PR #2545). No repo script was shipped or run; no gate
  runner fix needed, no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`), `check_candidate`
for all 200 returned entries after (1 rejection — see below). Raw
per-query output saved at `/tmp/p1518_q{0..19}.jsonl` on S2; nothing
was written to the S2 checkout.

Twenty queries ran (all fresh): none appears among the 237 queries
recorded across the 34 pool JSONs on main plus the pool-run evidence
tables (recomputed first-hand this run from current main `f885adc6`),
and none is a prior zero-yield topic (needle felting, terrarium,
origami, crochet amigurumi, rug tufting, kite flying, paper marbling,
ice-cream rolling, shadow puppetry, bubble tea, diamond painting,
hydro dipping, wire wrapping, hula hoop, knife sharpening, watercolor
bloom, gift wrapping, bowling, dart throwing, soccer freestyle,
BMX, breakdance, archery, clay sculpture, basket weaving, metal
casting, chocolate sculpture, hacky sack, pogo stick, scooter, oil
pastel blending, brush lettering, billiards trick shot, magic card
trick, soap cutting ASMR, pumpkin carving, honeycomb cutting,
seashell art, giant bubble). Four queries yielded zero shorts-length
candidates (beatbox performance, magic levitation, cyr wheel, street
dance battle); the others yielded 49 genuinely-fresh shorts-length
rows (49 shorts-length total; 0 already in the exclusion union — no
exclusion hit this run), of which 38 are rankable and 11 carry null
view_count/uploader (hourglass sand-art and zen-garden queries) and
are not filed. No query was rejected by the niche guard; 1 candidate
was rejected by it (see below).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `ecc98adb04ea9ba0eb57fb39662acaed2cc7b67b`
  (== live main at run time; tracked tree not written to). `VyralX.service`:
  inactive (sleeping copy by fleet design). `VyralX-Daemon.service`:
  inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp`
  2026.10.21; niche guard present (`VyralX/app/services/niche_guard.py`).
- **S2 disk 73% full** (14G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (283 ids — see below). Flat
  search runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5): `VyralX.service` active (MainPID 47853, same as run 7),
  `/health` on 8010 returns 200 (observed ~12:13Z).
  `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline
  cookie jar (`VyralX/data/youtube_cookies.txt`, 3146 bytes) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P15-18-POOL.json`.
Forty-nine genuinely-fresh shorts-length rows were found; 38
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0; no drop-and-replace needed). No view gate exists
in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Most amazing capoeira knockout ever recorded HD" (YouTube, id `VePy7-kPAys`) | YouTube search, query "amazing capoeira move short"; https://youtube.com/shorts/VePy7-kPAys | 52s — PASS (15–60s) | 4,392,071; uploader Hemstock Films | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Incredible Time Lapse of the Highest Ocean Tides Six Hours in 52 Seconds" (YouTube, id `yQnpWyXMyL8`) | YouTube search, query "mesmerizing tide pool macro short"; https://youtube.com/shorts/yQnpWyXMyL8 | 53s — PASS | 2,629,300; uploader On The Coast Photography | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 3 | "Crazy Indian contortion girl doing passive back bend training" (YouTube, id `I8oT7UPtuME`) | YouTube search, query "incredible contortionist performance short"; https://youtube.com/shorts/I8oT7UPtuME | 33s — PASS | 135,950; uploader Feat Innocent | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 4 | "TOP 5 TURGUT AXE THROWING SCENES |`Dirilis ERTUGHRUL shoets" (YouTube, id `zR47nupFUWg`) | YouTube search, query "satisfying axe throwing trick short"; https://youtube.com/shorts/zR47nupFUWg | 27s — PASS | 51,212; uploader ITS PATHAN EDITS | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 5 | "12 basic Capoeira movements (sequence)" (YouTube, id `8Nofh0u2l3Q`) | YouTube search, query "amazing capoeira move short"; https://youtube.com/shorts/8Nofh0u2l3Q | 39s — PASS | 19,283; uploader Dendê Arts | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "Balancing baby!! Amazing baby trick!!" (YouTube, id `AYUETeh2f2U`) | YouTube search, query "incredible hand balancing trick short"; https://youtube.com/shorts/AYUETeh2f2U | 29s — PASS | 16,297; uploader Greg Bond | Caption-track MEASURED 154 auto / 0 uploaded; rest same as #1 |
| 7 | "How to: Marble Donut Glaze" (YouTube, id `NoIyzQlhFHM`) | YouTube search, query "satisfying doughnut glazing art short"; https://youtube.com/shorts/NoIyzQlhFHM | 28s — PASS | 13,214; uploader DecoPac | Caption-track MEASURED 154 auto / 0 uploaded; rest same as #1 |
| 8 | "Awesome Capoeira Moves" (YouTube, id `uAtxI6z_tII`) | YouTube search, query "amazing capoeira move short"; https://youtube.com/shorts/uAtxI6z_tII | 33s — PASS | 7,893; uploader RuiPiresTV | Caption-track MEASURED 154 auto / 0 uploaded; rest same as #1 |

Cautions, recorded not recommended: candidate 1 is knockout/fight
footage — licence/origin re-check owed; candidate 3's performer is
described as a girl — age/licence re-check owed; candidate 4 is
TV-show footage (Dirilis Ertugrul) — licence/origin re-check owed;
candidate 6 is baby content — licence/origin re-check owed. Honest
traction note: this run's pool is far stronger than run 7 at the top
(top candidate 4,392,071 views vs run 7's 247,760; second 2,629,300)
but below run 6's 52,229,754; below rank 2 the pool thins fast
(135,950 at rank 3, 7,893 at rank 8). Traction does not imply
licence clearance. Candidates are filed by the machine gates only;
the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "amazing capoeira move short" | 10 | 4 | 4 — `VePy7-kPAys`, `8Nofh0u2l3Q`, `uAtxI6z_tII`, `jknhzdrG1Kw` |
| "incredible fire breathing performance short" | 10 | 2 | 2 — `zeIKmy--zXE`, `KFJN8tKrAos` |
| "satisfying axe throwing trick short" | 10 | 5 | 5 — `zR47nupFUWg`, `VMVlb7dPvvo`, `K41bE0R6xuI`, `ITzFLsnGtqE`, `6iUfFebEKjs` |
| "mesmerizing tide pool macro short" | 10 | 2 | 2 — `yQnpWyXMyL8`, `kox4djwAVHc` |
| "incredible aerial hoop performance short" | 10 | 2 | 2 — `IqpqL2UVqm0`, `zoxDOtAt3Yw` |
| "amazing beatbox performance short" | 10 | 0 | 0 |
| "amazing magic levitation trick short" | 10 | 0 | 0 |
| "mesmerizing star timelapse short" | 10 | 4 | 4 — `zuf9LkJQrqM`, `xYWsUKxEC5s`, `UqdKGCmY2_I`, `-mBbGMP1b0g` |
| "incredible cliff diving trick short" | 10 | 3 | 3 — `l79X1_d0ars`, `YJmKidbU_rI`, `2KsQD8bPJK0` |
| "satisfying kinetic desk toy short" | 10 | 6 | 6 — `Hc_jy8zpnOc`, `v9dxmwvSceo`, `Io7VQjB6jbc`, `w7VLuOQjxR8`, `gJ_WlUd7ZJQ`, `BPZgRuqGnbU` |
| "mesmerizing hourglass sand art short" | 10 | 8 | 8 — `00a9Zh3iEqI`, `bB31-9w4WGo`, `rK6ADne_OlQ`, `a7nQSQeYlY0`, `JB78LvExCIM`, `BAdOJvBpJnw`, `ZroKEhw7y-w`, `MrWe1n3Yn7c` (all null view_count/uploader — unrankable, not filed) |
| "satisfying book folding art short" | 10 | 1 | 1 — `tF30QnobNSw` |
| "incredible contortionist performance short" | 10 | 1 | 1 — `I8oT7UPtuME` |
| "mesmerizing ink brush painting short" | 10 | 1 | 1 — `Ut27B2-_Hlw` |
| "amazing cyr wheel performance short" | 10 | 0 | 0 |
| "incredible hand balancing trick short" | 10 | 1 | 1 — `AYUETeh2f2U` |
| "satisfying doughnut glazing art short" | 10 | 5 | 5 — `D0xo4y_TKE4`, `LjbcVYXAweM`, `eTn1AHQcBdk`, `NoIyzQlhFHM`, `Ve8M2Zde9bM` |
| "amazing street dance battle short" | 10 | 0 | 0 |
| "mesmerizing glow worm cave short" | 10 | 1 | 1 — `yUG4kJoIHDU` |
| "satisfying miniature zen garden short" | 10 | 3 | 3 — `c3Gghy3V82k`, `ddgZKyyhOTk`, `-Ym0fUVBeNQ` (all null view_count/uploader — unrankable, not filed) |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 1 rejection — `nksxwgDM72E` ("Anya Makes Fluffy
Anime Donuts!", doughnut-glazing query), banned niche: anime
compilations (matched 'anime'). The rejection was immaterial to
the pool: the entry is 67s, outside the 15–60s duration gate, so it
would not have qualified anyway. Raw per-query output saved at
`/tmp/p1518_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `Ve8M2Zde9bM`
(7,234), `jknhzdrG1Kw` (2,637), `KFJN8tKrAos` (2,060),
`LjbcVYXAweM` (1,502), `YJmKidbU_rI` (1,400), `2KsQD8bPJK0`
(1,186), `VMVlb7dPvvo` (1,108), `D0xo4y_TKE4` (1,075),
`l79X1_d0ars` (698), `kox4djwAVHc` (481), `-mBbGMP1b0g` (388),
`v9dxmwvSceo` (331), `zeIKmy--zXE` (292), `w7VLuOQjxR8` (187),
`Io7VQjB6jbc` (167), `Ut27B2-_Hlw` (136), `K41bE0R6xuI` (129),
`gJ_WlUd7ZJQ` (123), `BPZgRuqGnbU` (121), `zuf9LkJQrqM` (107),
`xYWsUKxEC5s` (105), `IqpqL2UVqm0` (97), `UqdKGCmY2_I` (89),
`zoxDOtAt3Yw` (79), `6iUfFebEKjs` (69), `Hc_jy8zpnOc` (66),
`tF30QnobNSw` (64), `eTn1AHQcBdk` (38), `ITzFLsnGtqE` (29),
`yUG4kJoIHDU` (20). Unrankable (null view_count/uploader, not
filed): `00a9Zh3iEqI`, `bB31-9w4WGo`, `rK6ADne_OlQ`, `a7nQSQeYlY0`,
`JB78LvExCIM`, `BAdOJvBpJnw`, `ZroKEhw7y-w`, `MrWe1n3Yn7c`,
`c3Gghy3V82k`, `ddgZKyyhOTk`, `-Ym0fUVBeNQ`. None is in this
pool's `excluded_ids`; all remain eligible next cycle.

## Exclusion set — 283 unique ids, verified first-hand

Assembled from the 34 pool JSONs on main (`TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`, `TASK-P11-16-POOL.json`,
`TASK-P12-01-POOL.json`, `TASK-P14-03-POOL.json`): union of all
candidate ids (251 candidate rows) + all `excluded_ids` fields =
275 ids (recomputed first-hand this run from current main
`f885adc6`; run 7's 275 + run 7's 8 filed candidates = 283; run 7's
`excluded_ids` matched the recomputed main union exactly; full
list in `TASK-P15-18-POOL.json` (`excluded_ids`)). Pool
disjointness: the 8 filed ids are disjoint from the 283-set and
from each other; all 49 genuinely-fresh shorts-length ids are
likewise disjoint from the 283-set. The S2 exclusion gap stands
(S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p1518_sub_<id>.txt` on VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `VePy7-kPAys` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `yQnpWyXMyL8` | none | 0 | 0 auto / 0 uploaded |
| `I8oT7UPtuME` | none | 0 | 0 auto / 0 uploaded |
| `zR47nupFUWg` | none | 0 | 0 auto / 0 uploaded |
| `8Nofh0u2l3Q` | none | 0 | 0 auto / 0 uploaded |
| `AYUETeh2f2U` | 154 languages listed (unique codes verified) | 0 | 154 auto / 0 uploaded |
| `NoIyzQlhFHM` | 154 languages listed (unique codes verified) | 0 | 154 auto / 0 uploaded |
| `uAtxI6z_tII` | 154 languages listed (unique codes verified) | 0 | 154 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
section line counts this run, column-header rows excluded; the
154-row lists were verified as 154 unique language codes).
Correction, stated plainly: the first-pass driver count read 155 —
its regex also matched the section header line ("for <id>:"); the
independent recount of the raw files gives 154 unique codes, and
154 is the filed figure. Ground-truth note vs run 7: run 7 measured
157 auto on its captioned candidates; this run measures 154 unique
codes by the same method — the delta is YouTube's served list, not
method drift (the control below is identical). Reading note (same
as all prior pool runs): the 154 figure is YouTube's auto-caption +
auto-translation list for the video (auto-generated captions
present); it is not authored caption files. No caption-count pass
threshold exists in the board record, so counts are filed as
measured data for the audition, not as pass/fail. Control: the same
probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded
— identical to all prior control results; the method is not
returning canned output.

BGM presence, watermark and loudness stay BLOCKED — re-probed
this run, not inherited. One download attempt on VyralX-Server
with the VYR-056 proof command (cookies + `--remote-components
ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'`
`--merge-output-format mp4`) on candidate `VePy7-kPAys`: rc 1, no
media file created (log at `/tmp/p1518_dl.log` on
VyralX-Server). Tail, verbatim: "[youtube] [jsc:deno] Solving JS
challenges using deno", "ERROR: [youtube] VePy7-kPAys: Requested
format is not available. Use --list-formats for a list of
available formats". Same standing failure family as VYR-056 (Nov
24); the "Only images are available for download" warning also
appears in the caption-gate probe stderr this run (SABR-only
streaming). No repair attempted; licence PENDING; loop OFF,
uploader paused, renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 200 rows, 49 fresh shorts-length,
  38 rankable, top 8 filed by views) with machine QA gates
  (caption-track count measured live for all 8 filed candidates;
  BGM/watermark/loudness re-probed BLOCKED by TASK-VYR-056).
- Loop OFF, uploader paused, renders held unlisted; no live publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL (BGM/watermark/loudness
  BLOCKED by TASK-VYR-056 — not counted as implemented).

Paired verification requested.

— Muse 20
