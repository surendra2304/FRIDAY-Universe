# TASK-P11-16: VyralX next supervised-cycle candidate pool — discovery + machine QA gates — Muse 9

- Task: TASK-P11-16 (VyralX next supervised-cycle candidate pool —
  fresh most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness). Branch `muse9/task-p11-16` (claim 2026-11-30
  06:09 IST, hub #2451 comment 7265518516; assignment: WATCH364
  §C(c), hub #2451 comment 7265364898). No board record yet (rides
  the coordinator board PR; board flips are coordinator-only —
  no board hunk in this PR).
- Stall repair (disclosed): the 06:09 claim sat with zero commits;
  this run executed the task: discovery 2026-11-30 ~06:45–06:55 IST
  on S2 via bridge `run_shell` server 2 (host
  friday-universe-vnic-2); caption-track gates ~06:50–06:55 IST on
  VyralX-Server via bridge `run_shell` server 5. Branch
  fast-forwarded to live main `d2bcc05d` before committing (refs
  API PATCH, non-force). Loop stays OFF, uploader paused, renders
  held unlisted; no renders in this task — pool refresh only. No
  publish leg.
- Pattern: TASK-VYR-111 (Muse TP13, on main) — same flat-search
  method and gates; TASK-VYR-108 (Muse 9) likewise, including its
  drop-and-replace handling for a candidate whose caption probe
  fails twice (not needed this cycle — all 8 probes rc 0).

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the script path. The niche guard was executed on S2 against S2's
own `VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing, `check_candidate` for all 200 returned
entries after (candidate record fields from the flat rows). Raw
per-query output saved at `/tmp/p1116_q{0..19}.jsonl` on S2;
nothing was written to the S2 checkout (tracked tree clean before
and after, verified this run).

Twenty queries ran (all fresh): none of the 20 appears in the 138
queries recorded across the 31 pool JSONs on main (incl. VYR-111)
plus the VYR-108/VYR-111 evidence tables, and none is a prior
zero-yield topic (needle felting, terrarium, origami, crochet
amigurumi, rug tufting, kite flying, paper marbling, ice-cream
rolling, shadow puppetry, bubble tea, diamond painting, hydro
dipping, wire wrapping, hula hoop, knife sharpening, watercolor
bloom, gift wrapping). Six queries yielded zero fresh
shorts-length candidates (hacky sack, pogo stick, scooter, oil
pastel blending, brush lettering, billiards trick shot); the other
fourteen yielded 31 genuinely-fresh shorts-length rows (33 rows passed the then-246 exclusion set; 2 of them — `LYVpTHq00cA` and `faueKHeDRgQ` — were already candidates in `TASK-P9-08-POOL.json` and are not fresh; corrected this run per paired verdict review 6106065280). No query was
rejected by the niche guard and no candidate was rejected by it
(0 rejected queries, 0 rejected candidates).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `ea21867f8a5655f013ae596ec4668230b472a93c`
  (tracked tree clean before and after this run, pre-existing
  untracked scratch only — left as found). `VyralX.service`:
  inactive (sleeping copy by fleet design; the live VyralX is on
  VyralX-Server). `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21 used for
  search (venv312 python used for guard checks); niche guard
  present (`VyralX/app/services/niche_guard.py`, TASK-VYR-065).
- **S2 disk 90% full** (5.3G free, `/` and `/tmp` same volume):
  discovery writes only small JSON, so no cleanup was needed and
  none was done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as
  VYR-091/094/095/096/097/098/090/099/108/111): no cookie jar, no
  published/rejected manifests. Exclusion set loaded this run: the
  repo union (246 as originally filed; 254 corrected — see below) — no S2 manifests back it. Flat
  search still runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5): host `ip-172-26-12-48`, `VyralX.service` active,
  `/health` on 8010 returns 200 (`{"status":"ok","service":"vyralx",
  "version":"0.2.0"}`, observed 2026-11-30T01:18:03Z). The pipeline
  cookie jar (`VyralX/data/youtube_cookies.txt`, 3146 bytes,
  2026-11-29) EXISTS there — existence checked only, contents
  never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp`
  2026.10.21. The live VyralX service was not touched on either
  host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P11-16-POOL.json`.
Thirty-one genuinely-fresh shorts-length rows were found (33 rows passed the original 246-set; 2 were P9-08 duplicates — see Exclusion set), all rankable
(no null view_count/uploader anomalies this cycle). The top 8
filed below all carry a measured caption gate (all probes rc 0;
no drop-and-replace needed). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "How to Kickflip a Fingerboard" (YouTube, id `Lq2L3KGVzkY`) | YouTube search, query "amazing fingerboard trick short"; https://youtube.com/shorts/Lq2L3KGVzkY | 22s — PASS (15–60s) | 1,416,015; uploader Tech Deck | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Drone racing footage of abandoned coal factory" (YouTube, id `_CpXa8K1BhI`) | YouTube search, query "incredible drone racing trick short"; https://youtube.com/shorts/_CpXa8K1BhI | 60s — PASS (gate edge) | 461,175; uploader Dezeen | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 3 | "Charlie Chaplin cycling down a tightrope - Clip from The Circus (1928)" (YouTube, id `5xTlNPY3fRM`) | YouTube search, query "incredible tightrope walking trick short"; https://youtube.com/shorts/5xTlNPY3fRM | 46s — PASS | 432,374; uploader Charlie Chaplin | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 4 | "\"Transmission\" // One-take story shot entirely on a FPV drone" (YouTube, id `8EsjNUIgZVE`) | YouTube search, query "incredible drone racing trick short"; https://youtube.com/shorts/8EsjNUIgZVE | 53s — PASS | 316,451; uploader Mikhail Parkhomenko | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 5 | "HD Time Lapse - Bread Rising and Baking" (YouTube, id `i1w09QKf9GU`) | YouTube search, query "satisfying bread dough kneading short"; https://youtube.com/shorts/i1w09QKf9GU | 34s — PASS | 181,924; uploader mschoennagel | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "Such a nice kite trick" (YouTube, id `NpgxUj2drsc`) | YouTube search, query "incredible kite surfing trick short"; https://youtube.com/shorts/NpgxUj2drsc | 41s — PASS | 69,282; uploader Pentiummania | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 7 | "Insane Trampoline Trick Shot" (YouTube, id `o41O_iaQk74`) | YouTube search, query "amazing trampoline trick short"; https://youtube.com/shorts/o41O_iaQk74 | 43s — PASS | 57,355; uploader Kevin Libertowski | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 8 | "Hanging by a thread: Tightrope walker achieves 35m high stunt in Paris" (YouTube, id `NgX008qYtdw`) | YouTube search, query "incredible tightrope walking trick short"; https://youtube.com/shorts/NgX008qYtdw | 51s — PASS | 49,319; uploader CGTN | Caption-track MEASURED 0 auto / 0 uploaded (live this run); rest same as #1 |

Cautions, recorded not recommended: candidate 1 is
tutorial-framed from a brand channel (Tech Deck) —
licence/origin re-check owed; candidate 2 is from a media
uploader (Dezeen) at the 60s gate edge — licence/origin re-check
owed; candidate 3 is a movie clip (The Circus, 1928) —
licence/origin re-check owed (the niche guard is phrase-based
and did not reject it; its title names no banned-niche phrase);
candidate 4 is a one-take FPV short film; candidate 5 is a
rising/baking timelapse rather than kneading as queried;
candidate 8 is a news-brand upload (CGTN) — licence/origin re-check owed. Honest traction
note: the top candidate has 1,416,015 views — above VYR-108's
top (579,107), below VYR-111's top (11,028,756) — and ranks 2–6
are all above 100k; below rank 8 the pool thins (45,736 next). Traction does not imply licence clearance. Candidates
are filed by the machine gates only; the audition judges
suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "amazing trampoline trick short" | 10 | 4 | 3 genuinely fresh — `o41O_iaQk74`, `gP6lOZjOVrg`, `6slQ_y_eJkU` (4th row `LYVpTHq00cA` is a P9-08 candidate, not fresh) |
| "amazing hacky sack trick short" | 10 | 0 | 0 |
| "amazing fingerboard trick short" | 10 | 2 | 2 — `Lq2L3KGVzkY`, `Ia6Jb7Ur-qo` |
| "amazing pogo stick trick short" | 10 | 0 | 0 |
| "amazing unicycle trick short" | 10 | 2 | 1 genuinely fresh — `EjSmwrth3cA` (`faueKHeDRgQ` is a P9-08 candidate, not fresh) |
| "amazing scooter trick short" | 10 | 0 | 0 |
| "incredible tightrope walking trick short" | 10 | 4 | 4 — `5xTlNPY3fRM`, `NgX008qYtdw`, `rxc3Jw--HdM`, `XELe-pvSN7Q` |
| "incredible top spinning trick short" | 10 | 2 | 2 — `6UA4LDDJ338`, `UxX25TO-Rfg` |
| "incredible drone racing trick short" | 10 | 3 | 3 — `_CpXa8K1BhI`, `8EsjNUIgZVE`, `tI3i2X3FqIQ` |
| "incredible kite surfing trick short" | 10 | 3 | 3 — `NpgxUj2drsc`, `8uS00Dzsb_0`, `dRnhp0sAeMY` |
| "mesmerizing pendulum wave art short" | 10 | 1 | 1 — `x6Ar9F6GXSA` |
| "mesmerizing spirograph drawing art short" | 10 | 2 | 2 — `eXkFXeniJTQ`, `wb4enbZ6Dk4` |
| "mesmerizing oil pastel blending art short" | 10 | 0 | 0 |
| "satisfying fountain pen writing short" | 10 | 2 | 2 — `OEcSwwqOO4I`, `HeiyDeTgQYg` |
| "satisfying brush lettering art short" | 10 | 0 | 0 |
| "satisfying bread dough kneading short" | 10 | 3 | 3 — `i1w09QKf9GU`, `26NcFLl6Q2c`, `z_3AnAHnymo` |
| "amazing juggling clubs trick short" | 10 | 2 | 2 — `H9omBWDPcp4`, `MFdhjtER5Ew` |
| "satisfying glass cutting art short" | 10 | 1 | 1 — `Ad7f7gxaHio` |
| "satisfying rust removal restoration short" | 10 | 2 | 2 — `RsvMvq_sj14`, `YOqyfDCrvmA` |
| "incredible billiards trick shot short" | 10 | 0 | 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p1116_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `26NcFLl6Q2c` (45,736), `Ia6Jb7Ur-qo` (22,473),
`gP6lOZjOVrg` (15,643), `tI3i2X3FqIQ` (14,654), `6slQ_y_eJkU`
(7,952), `rxc3Jw--HdM` (3,613), `x6Ar9F6GXSA` (1,223),
`OEcSwwqOO4I` (1,172), `6UA4LDDJ338` (538), `HeiyDeTgQYg` (476),
`H9omBWDPcp4` (247), `UxX25TO-Rfg` (157),
`8uS00Dzsb_0` (112), `XELe-pvSN7Q` (101), `EjSmwrth3cA` (98),
`MFdhjtER5Ew` (88), `Ad7f7gxaHio` (60), `eXkFXeniJTQ` (27),
`RsvMvq_sj14` (22), `dRnhp0sAeMY` (11), `z_3AnAHnymo` (8),
`wb4enbZ6Dk4` (3), `YOqyfDCrvmA` (3). They are not in this pool's
`excluded_ids` and remain eligible next cycle.

## Exclusion set — 254 unique ids, verified first-hand (corrected)

Assembled from the 31 pool JSONs on main (30 `TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`; pools 109/110/112–116 verified absent
on main, HTTP 404): union of all candidate ids + all
`excluded_ids` fields = 254 ids (recomputed first-hand this run
from current main; full list in `TASK-P11-16-POOL.json`
(`excluded_ids`)). The originally-filed 246 omitted P9-08's 8
candidates (`7SaqoURs5MY`, `DeVZCOn6pN4`, `LRRJ0DDK88E`,
`LYVpTHq00cA`, `PnXk2pLFhdY`, `eWIhn16RsHU`, `faueKHeDRgQ`,
`n8PF7QYN-5c`); two of them (`LYVpTHq00cA`, `faueKHeDRgQ`) had
been counted fresh — both removed this run, `NgX008qYtdw`
(49,319 views, verified disjoint from the 254-set) promoted to
rank 8 with its caption gate measured live this run. Pool
disjointness: the 8 filed ids are disjoint from the 254-set and
from each other; all 31 genuinely-fresh shorts-length ids are
likewise disjoint from the 254-set. The S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p1116_sub_<id>.txt` on VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `Lq2L3KGVzkY` | 158 languages listed (incl. en English) | 0 ("has no subtitles") | 158 auto / 0 uploaded |
| `_CpXa8K1BhI` | 158 languages listed | 0 | 158 auto / 0 uploaded |
| `5xTlNPY3fRM` | none ("has no automatic captions") | 0 | 0 auto / 0 uploaded |
| `8EsjNUIgZVE` | 158 languages listed | 0 | 158 auto / 0 uploaded |
| `i1w09QKf9GU` | none | 0 | 0 auto / 0 uploaded |
| `NgX008qYtdw` | none ("has no automatic captions") | 0 | 0 auto / 0 uploaded (measured live this run, rc 0; raw `/tmp/p1116fix_sub_NgX008qYtdw.txt` on VyralX-Server) |
| `NpgxUj2drsc` | 158 languages listed | 0 | 158 auto / 0 uploaded |
| `o41O_iaQk74` | none | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
"Available automatic captions" section line counts this run: 159
section lines including the header = 158 language rows). Reading
note (same as VYR-094/095/096/097/098/090/099/108/111): the 158
is YouTube's auto-caption + auto-translation list for the video
(auto-generated captions present); it is not 158 authored caption
files. No caption-count pass threshold exists in the board
record, so counts are filed as measured data for the audition,
not as pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to the
VYR-094/095/096/097/098/090/099/108/111 control results; the
method is not returning canned output. S2 has no jar, so the
gate cannot run there (re-probed in VYR-108: metadata fetch from
S2 fails rc 1, "Sign in to confirm you're not a bot").

BGM presence, watermark and loudness stay BLOCKED — re-probed
this run, not inherited. One download attempt on VyralX-Server
with the VYR-056 proof command (cookies + `--remote-components
ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'
--merge-output-format mp4`) on candidate `Lq2L3KGVzkY`: rc 1, no
media file created (log at `/tmp/p1116_dl.log` on
VyralX-Server). Tail: n-challenge solver failure (deno crash),
"n challenge solving failed", "Some web_embedded client https
formats have been skipped as they are missing a URL. YouTube may
have enabled the SABR-only streaming experiment", "Only images
are available for download", "Requested format is not
available". Same standing failure as VYR-056 (Nov 24); VYR-056
leg CLOSED as unachievable (coordinator ruling 4); WATCH151
ruling 1 (gates PENDING/BLOCKED acceptable, proceed) stands. No
download-path repair was attempted (needs coordinator/owner
direction per VYR-056).

## States

- Implemented YES (discovery + corrected pool + evidence filed; work PR open; duplicate removed + NgX008qYtdw promoted per verdict 6106065280) /
  tested PARTIAL (live discovery 20/20 queries rc 0; caption-track
  gates measured live 8/8 filed candidates + control, all rc 0;
  BGM/watermark/loudness BLOCKED on a re-probed download path) /
  merged NO (awaiting peer review/merge) / deployed N/A (no service
  changed; S2 tree left as found) / production-verified PARTIAL (pool
  filed from a real live discovery run + measured caption gates;
  render awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse 9
