# TASK-P14-03: VyralX next supervised-cycle candidate pool — discovery + machine QA gates — Muse 9

- Task: TASK-P14-03 (VyralX next supervised-cycle candidate pool —
  fresh most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness). Branch `muse9/task-p14-03` (claim hub #2451
  comment 7272917414, 2026-11-30 08:26:46Z; branch created at main
  `4fae78f9f0658059ef8ab895602b5d2a3453e756`). No board hunk (board
  flips are coordinator-only, ruling 7200564540 §3).
- Run: discovery 2026-11-30 ~14:04–14:10 IST on S2 via bridge
  `run_shell` server 2 (host friday-universe-vnic-2); caption-track
  gates + download re-probe on VyralX-Server via bridge `run_shell`
  server 5. Loop stays OFF, uploader paused, renders held unlisted;
  no renders, no publish — pool refresh only.
- Precedent method replicated: TASK-P11-16 (PR #2545, merged),
  TASK-P12-01 (PR #2584), TASK-P11-13 leg 1 (PR #2566,
  `VyralX/scripts/qa_gate_runner.py` on main). All three evidence
  docs + pool JSONs read first-hand before running anything.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW), `check_candidate` for all 200
returned entries after (0 rejections). Raw per-query output saved
at `/tmp/p1403_q{0..19}.jsonl` on S2; nothing was written to the S2
checkout (tracked tree clean before and after, verified this run).

Twenty queries ran (all fresh): none appears among the 146 queries
recorded across the 33 pool JSONs on main plus the VYR-108/VYR-111/
P11-16 evidence tables, and none is a prior zero-yield topic
(needle felting, terrarium, origami, crochet amigurumi, rug
tufting, kite flying, paper marbling, ice-cream rolling, shadow
puppetry, bubble tea, diamond painting, hydro dipping, wire
wrapping, hula hoop, knife sharpening, watercolor bloom, gift
wrapping). Nine queries yielded zero shorts-length candidates
(bowling, dart throwing, soccer freestyle, BMX, breakdance,
archery, clay sculpture, basket weaving, metal casting, chocolate
sculpture — ten counting chocolate sculpture; see table); the
others yielded 30 genuinely-fresh shorts-length rows, of which 27
are rankable and 3 carry null view_count/uploader (martial-arts
query) and are not filed. No query was rejected by the niche guard
and no candidate was rejected by it (0 rejected queries, 0
rejected candidates).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbdf36de23278e365c842688098e16a6c669d89e`
  (tracked tree clean before and after this run, pre-existing
  untracked scratch only — left as found). `VyralX.service`:
  inactive (sleeping copy by fleet design). `VyralX-Daemon.service`:
  inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp`
  2026.10.21; niche guard present (`VyralX/app/services/niche_guard.py`).
- **S2 disk 91% full** (4.8G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (267 ids — see below). Flat
  search runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5): host `ip-172-26-12-48`, `VyralX.service` active
  (MainPID 47853), `/health` on 8010 returns 200
  (`{"status":"ok","service":"vyralx","version":"0.2.0"}`,
  observed 2026-11-30T08:33:59Z). `VyralX-Daemon.service` inactive
  (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`, 3146 bytes) EXISTS there —
  existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P14-03-POOL.json`.
Thirty genuinely-fresh shorts-length rows were found; 27 rankable.
The top 8 filed below all carry a measured caption gate (all
probes rc 0; no drop-and-replace needed). No view gate exists in
the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Inspirational Heartland Gymnastics coach and gymnast duo" (YouTube, id `WT42tuy-Gfo`) | YouTube search, query "incredible gymnastics tumbling trick short"; https://youtube.com/shorts/WT42tuy-Gfo | 53s — PASS (15–60s) | 52,229,754; uploader planetgymnastics | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Amazing golf shot - Ballesteros on his knees" (YouTube, id `g5JfA1D1pkc`) | YouTube search, query "amazing golf trick shot short"; https://youtube.com/shorts/g5JfA1D1pkc | 50s — PASS | 910,805; uploader DP World Tour | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 3 | "How to INSTANTLY Increase Your Forehand Speed & Spin?" (YouTube, id `Y2bueUlzOFo`) | YouTube search, query "amazing table tennis trick shot short"; https://youtube.com/shorts/Y2bueUlzOFo | 31s — PASS | 799,410; uploader Table Tennis With Champions | Caption-track MEASURED 313 auto / 1 uploaded; rest same as #1 |
| 4 | "How to Build a Tower of Cards" (YouTube, id `xWDnJt1McT4`) | YouTube search, query "amazing card house building short"; https://youtube.com/shorts/xWDnJt1McT4 | 51s — PASS | 463,848; uploader wikiHow | Caption-track MEASURED 313 auto / 1 uploaded; rest same as #1 |
| 5 | "UNBELIEVABLE! Kristian Karlson with never seen before INCREDIBLE SHOT!" (YouTube, id `c9Oe9C7-dBE`) | YouTube search, query "amazing table tennis trick shot short"; https://youtube.com/shorts/c9Oe9C7-dBE | 37s — PASS | 301,540; uploader Table tennis Magic | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 6 | "Live Wallpaper - Ocean Waves (4K)" (YouTube, id `wqH_2z21zEc`) | YouTube search, query "mesmerizing ocean wave slow motion short"; https://youtube.com/shorts/wqH_2z21zEc | 19s — PASS | 272,625; uploader Good Dream (Walls It) | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 7 | "Ripple in Slow Motion" (YouTube, id `OXafPA7BAx8`) | YouTube search, query "mesmerizing ocean wave slow motion short"; https://youtube.com/shorts/OXafPA7BAx8 | 24s — PASS | 84,565; uploader Wesley Chandler | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 8 | "4K Free Stock Footage – Slow Waves Crashing on Cliff" (YouTube, id `MuiJ5h2SJGI`) | YouTube search, query "mesmerizing ocean wave slow motion short"; https://youtube.com/shorts/MuiJ5h2SJGI | 58s — PASS | 18,865; uploader Free Stock Footage | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |

Cautions, recorded not recommended: candidate 2 is broadcast golf
footage (DP World Tour) — licence/origin re-check owed; candidates
3 and 4 are tutorial-framed (Table Tennis With Champions, wikiHow)
— licence/origin re-check owed; candidates 6–8 are wallpaper/
stock ocean footage — licence/origin re-check owed. Honest
traction note: the top candidate has 52,229,754 views — the
highest top-candidate figure in the pool series (P11-16 top
1,416,015; VYR-111 top 11,028,756) — and ranks 2–6 are all above
100k; below rank 8 the pool thins fast (4,979 next). Traction does
not imply licence clearance. Candidates are filed by the machine
gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "amazing bowling trick shot short" | 10 | 0 | 0 |
| "amazing dart throwing trick short" | 10 | 0 | 0 |
| "amazing golf trick shot short" | 10 | 1 | 1 — `g5JfA1D1pkc` |
| "amazing soccer freestyle trick short" | 10 | 0 | 0 |
| "amazing table tennis trick shot short" | 10 | 2 | 2 — `Y2bueUlzOFo`, `c9Oe9C7-dBE` |
| "amazing BMX trick short" | 10 | 0 | 0 |
| "incredible gymnastics tumbling trick short" | 10 | 1 | 1 — `WT42tuy-Gfo` |
| "incredible breakdance power move short" | 10 | 0 | 0 |
| "incredible martial arts board breaking short" | 10 | 3 | 3 — `5r0kY_lXGcw`, `jQW1MOplKOY`, `Q275X_AvSCs` (all null view_count/uploader — unrankable, not filed) |
| "incredible archery trick shot short" | 10 | 0 | 0 |
| "incredible snowboarding trick short" | 10 | 2 | 2 — `WcspKPItlAI`, `lXdLpPWWzLY` |
| "mesmerizing aurora timelapse short" | 10 | 2 | 2 — `AfGQwtf8uUE`, `qQ_kTj-kMs4` |
| "mesmerizing lightning storm timelapse short" | 10 | 4 | 4 — `MsE7Z9qZWfA`, `gRKyT4XaM7k`, `QW1reB4YCkM`, `3sXHdzhYcGo` |
| "mesmerizing ocean wave slow motion short" | 10 | 8 | 8 — `wqH_2z21zEc`, `OXafPA7BAx8`, `MuiJ5h2SJGI`, `PxpYezdUpHU`, `v-0ODVPPEQg`, `d57YejjdTos`, `tx_E3ppum_Y`, `4efjcDGpmYQ` |
| "mesmerizing snowflake macro short" | 10 | 4 | 4 — `EIIdqgRQDJw`, `fTS-gYB_CsA`, `wi8cu-5Zryw`, `VHxscopfBN0` |
| "satisfying clay sculpture sculpting short" | 10 | 0 | 0 |
| "satisfying basket weaving craft short" | 10 | 0 | 0 |
| "satisfying metal casting pouring short" | 10 | 0 | 0 |
| "satisfying chocolate sculpture carving short" | 10 | 0 | 0 |
| "amazing card house building short" | 10 | 3 | 3 — `xWDnJt1McT4`, `W4P-KipGJNE`, `YuD9WfL0dB8` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p1403_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `PxpYezdUpHU`
(4,979), `MsE7Z9qZWfA` (4,058), `v-0ODVPPEQg` (3,432),
`d57YejjdTos` (2,195), `gRKyT4XaM7k` (1,973), `AfGQwtf8uUE` (474),
`QW1reB4YCkM` (467), `W4P-KipGJNE` (385), `EIIdqgRQDJw` (240),
`fTS-gYB_CsA` (200), `WcspKPItlAI` (180), `qQ_kTj-kMs4` (72),
`lXdLpPWWzLY` (64), `tx_E3ppum_Y` (58), `YuD9WfL0dB8` (42),
`3sXHdzhYcGo` (31), `wi8cu-5Zryw` (18), `VHxscopfBN0` (13),
`4efjcDGpmYQ` (9). Unrankable (null view_count/uploader, not
filed): `5r0kY_lXGcw`, `jQW1MOplKOY`, `Q275X_AvSCs`. None is in
this pool's `excluded_ids`; all remain eligible next cycle.

## Exclusion set — 267 unique ids, verified first-hand

Assembled from the 33 pool JSONs on main (`TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`, `TASK-P11-16-POOL.json`,
`TASK-P12-01-POOL.json`): union of all candidate ids (240) + all
`excluded_ids` fields = 267 ids (recomputed first-hand this run
from current main `4fae78f9`; full list in
`TASK-P14-03-POOL.json` (`excluded_ids`)). Pool disjointness: the
8 filed ids are disjoint from the 267-set and from each other;
all 30 genuinely-fresh shorts-length ids are likewise disjoint
from the 267-set. The S2 exclusion gap stands (S2 manifests
absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p1403_sub_<id>.txt` on VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `WT42tuy-Gfo` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `g5JfA1D1pkc` | 158 languages listed | 0 | 158 auto / 0 uploaded |
| `Y2bueUlzOFo` | 313 auto-translate codes listed (unique codes verified) | 1 (English) | 313 auto / 1 uploaded |
| `xWDnJt1McT4` | 313 auto-translate codes listed (unique codes verified) | 1 (English) | 313 auto / 1 uploaded |
| `c9Oe9C7-dBE` | 158 languages listed | 0 | 158 auto / 0 uploaded |
| `wqH_2z21zEc` | none | 0 | 0 auto / 0 uploaded |
| `OXafPA7BAx8` | none | 0 | 0 auto / 0 uploaded |
| `MuiJ5h2SJGI` | none | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
section line counts this run, column-header rows excluded; the
313-row lists were verified as 313 unique language codes).
Reading note (same as all prior pool runs): the 158/313 figures
are YouTube's auto-caption + auto-translation lists for the video
(auto-generated captions present); they are not authored caption
files. No caption-count pass threshold exists in the board
record, so counts are filed as measured data for the audition,
not as pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior
control results; the method is not returning canned output. Note
vs P12-01 (2026-11-30 ~12:14 IST, all 5 probes rc 1 bot-check on
the same server): this run's probes used the pipeline cookie jar
and all returned rc 0 — the bot-check did not fire.

BGM presence, watermark and loudness stay BLOCKED — re-probed
this run, not inherited. One download attempt on VyralX-Server
with the VYR-056 proof command (cookies + `--remote-components
ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'
--merge-output-format mp4`) on candidate `WT42tuy-Gfo`: rc 1, no
media file created (log at `/tmp/p1403_dl.log` on
VyralX-Server). Tail, verbatim: n-challenge solver failure (deno
crash), "n challenge solving failed: Some formats may be
missing", "Some web_embedded client https formats have been
skipped as they are missing a URL. YouTube may have enabled the
SABR-only streaming experiment", "Only images are available for
download", "Requested format is not available". Same standing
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
  re-probed download path) / merged NO (awaiting peer
  review/merge) / deployed N/A (no service changed; S2 tree left
  as found) / production-verified PARTIAL (pool filed from a real
  live discovery run + measured caption gates; render awaits the
  download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse 9
