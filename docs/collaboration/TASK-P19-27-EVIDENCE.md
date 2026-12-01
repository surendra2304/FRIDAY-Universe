# TASK-P19-27: VyralX supervised-cycle candidate pool run 11 — discovery + machine QA gates — Muse 2

- Task: TASK-P19-27 (VyralX supervised-cycle candidate pool run 11 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness; follow-up of TASK-P19-19 run 10). Branch
  `muse2/task-p19-27-vyralx-candidate-pool-run11` (branch from main
  `c8be6086`). No board hunk (board flips are coordinator-only,
  ruling 7200564540 §3). No PR opened by this leg; no hub post by
  this leg.
- Discovery 2026-12-01 ~05:05–05:17 IST on S2 via bridge `run_shell`
  server 2; caption-track gates on VyralX-Server via bridge
  `run_shell` server 5. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only.
- Predecessor: TASK-P19-19 run 10 COMPLETE (PR #2692 MERGED);
  TASK-P15-18 run 8 method. No repo script was shipped or run; no gate
  runner fix needed, no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`), `check_candidate`
for all 200 returned entries after (0 rejections — see below). S2's
`niche_guard.py` is byte-identical to main's (md5
`4ef7e5dd7640d6d4a3aa598842ad350d` on both). Raw per-query output saved
at `/tmp/p1927_q{0..19}.jsonl` on S2; nothing was written to the S2
checkout.

Twenty queries ran (all fresh): none appears among the 219 queries /
topics recorded across the 39 pool JSONs on main plus the run-9 and
run-10 evidence tables and the standing zero-yield topic list
(recomputed first-hand this run from current main `510d3c8c`; see
freshness caveat below), and none is a prior zero-yield topic
(needle felting, terrarium, origami, crochet amigurumi, rug tufting,
kite flying, paper marbling, ice-cream rolling, shadow puppetry,
bubble tea, diamond painting, hydro dipping, wire wrapping, hula
hoop, knife sharpening, watercolor bloom, gift wrapping, bowling,
dart throwing, soccer freestyle, BMX, breakdance, archery, clay
sculpture, basket weaving, metal casting, chocolate sculpture, hacky
sack, pogo stick, scooter, oil pastel blending, brush lettering,
billiards trick shot, magic card trick, soap cutting ASMR, pumpkin
carving, honeycomb cutting, seashell art, giant bubble; plus run 8's
zero-yield queries beatbox performance, magic levitation, cyr wheel,
street dance battle; plus run 9's zero-yield queries wingsuit flying,
freediving deep blue, rhythmic gymnastics ribbon, freestyle
motocross). Five queries yielded zero shorts-length candidates
(wood carving, glass blowing, unicycle trick, stone carving, yoyo
trick); the others yielded 47 genuinely-fresh shorts-length rows
(51 shorts-length total; 4 exclusion hits — see below), all 47
rankable (zero null view_count/uploader this run). No query was
rejected by the niche guard; no candidate was rejected by it either
(0 rejections over 200 entries).

Freshness caveat, stated plainly: the prior-query set checked here
(219 entries: pool-JSON `query` fields + run-9/run-10 evidence-table
queries + the standing zero-yield topic list) is narrower than run
10's 317-entry set, which also extracted queries from older pool-run
evidence tables; a query used only in an older evidence table and
nowhere else could have been missed. The 20 topics chosen are
distinct from every prior pool-run topic on record; the residual
risk is a repeated query string, not a repeated candidate — every
filed id was still checked against the full 315-id exclusion union.
Run 9's evidence IS on main this run (PR #2697 merged), so unlike run
10 there is no unpublished-predecessor gap.

Bridge note: no dropped streams this run; every bridge call returned
cleanly on first attempt except one `split` retry artifact on the
summary fetch (a chunk-boundary line was re-fetched, not lost — the
full 33,704-byte summary was reassembled and re-parsed locally,
20 queries / 47 ranked, matching the on-server totals).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `8838f89ce8fc367b2daaa2f78064d9b5be1f2731`
  at run start (branch main; niche guard md5 matches main).
  `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive
  (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp`
  2026.10.21; niche guard present
  (`VyralX/app/services/niche_guard.py`, md5 matches main).
- **S2 disk 82% full** (9.0G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (315 ids — see below). Flat
  search runs rc 0 without the cookie jar.
- **S2 HEAD moved during the run** (fleet activity, not this leg):
  post-run re-check reads `483a637145f58801fd8b8a8ab92bff4f05ff34e2`
  — merge of PR #2689 (TASK-P19-22, Muse 7, Memora 401 repair),
  first parent `510d3c8c` (the main this run read). The merge adds
  no pool JSON and no candidate ids (4 files: CI workflow, dispatch
  bus, one test, TASK-P19-22-EVIDENCE.md — verified first-hand via
  the compare API), so the 315-id union is unchanged at current
  main. Nothing was written to the S2 checkout by this leg (only
  `/tmp/p1927_*` files). Tracked tree clean — only pre-existing
  untracked CI venv dirs.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before and after): `VyralX.service` active (MainPID
  47853, same as runs 7/8/10), `/health` on 8010 returns 200.
  `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline
  cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there —
  existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P19-27-POOL.json`.
Forty-seven genuinely-fresh shorts-length rows were found; all 47
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0; no bot-check this run — see gates section). No
view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "EPIC LAVA pahoehoe covering a'a" (YouTube, id `ACRHp0lKcog`) | YouTube search, query "mesmerizing lava flow timelapse short"; https://youtube.com/shorts/ACRHp0lKcog | 24s — PASS (15–60s) | 2,987,160; uploader Epic Lava | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Stunning Milky Way time-lapse photobombed by Aurora Borealis" (YouTube, id `H5IRLp8q2pM`) | YouTube search, query "mesmerizing aurora borealis timelapse short"; https://youtube.com/shorts/H5IRLp8q2pM | 24s — PASS (15–60s) | 360,738; uploader SWNS | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Sand, Wind and Camel" (YouTube, id `w7sm-Q3JDHk`) | YouTube search, query "mesmerizing desert dune timelapse short"; https://youtube.com/shorts/w7sm-Q3JDHk | 16s — PASS (15–60s) | 126,928; uploader HD footage | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Aurora Borealis Timelapse in 4K - Lofoten | Northern Lights in Norway" (YouTube, id `c5rWB_fS5ao`) | YouTube search, query "mesmerizing aurora borealis timelapse short"; https://youtube.com/shorts/c5rWB_fS5ao | 31s — PASS (15–60s) | 124,219; uploader Dennis Schmelz | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Sand Dunes & Wind" (YouTube, id `OKkRF2sdXb8`) | YouTube search, query "mesmerizing desert dune timelapse short"; https://youtube.com/shorts/OKkRF2sdXb8 | 33s — PASS (15–60s) | 83,272; uploader Guthrie Nutter | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Authentic Flamenco: A traditional Spanish show | Fever" (YouTube, id `pv1ta8BBsfg`) | YouTube search, query "incredible flamenco dancing short"; https://youtube.com/shorts/pv1ta8BBsfg | 23s — PASS (15–60s) | 62,841; uploader Fever | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Hawaii Lava Timelapse 4K" (YouTube, id `8E_8rnCH8h8`) | YouTube search, query "mesmerizing lava flow timelapse short"; https://youtube.com/shorts/8E_8rnCH8h8 | 22s — PASS (15–60s) | 58,850; uploader Sean Goebel | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "🤸‍♀️Flying Angels…Trapeze #show #amazing #shorts" (YouTube, id `Ydu30uGOZ4g`) | YouTube search, query "incredible trapeze performance short"; https://youtube.com/shorts/Ydu30uGOZ4g | 29s — PASS (15–60s) | 32,421; uploader cu kidz | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1 is lava nature
footage — licence/origin re-check owed; candidate 2 is a news-agency
clip (SWNS) — licence/origin re-check owed; candidate 3 is
stock-style footage ('HD footage') — licence/origin re-check owed;
candidate 5 is nature footage — licence/origin re-check owed;
candidate 6 is a commercial show promo (Fever) — licence/origin
re-check owed; candidate 8 shows children performing trapeze —
content note for QA. Honest traction note: this run's top candidate
is the strongest since run 8 (2,987,160 views vs run 8's 4,392,071
and run 10's 401,219); below rank 2 the pool thins fast (126,928 at
rank 3, 32,421 at rank 8). Traction does not imply licence
clearance. Candidates are filed by the machine gates only; the
audition judges suitability. Note: two filed candidates
(`w7sm-Q3JDHk`, `OKkRF2sdXb8`) were run-9 unrankable rows (null views
then) that run 9 explicitly left eligible for the next cycle — they
are fresh here by the standing rule, not re-filings.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| "amazing poi spinning performance short" | 10 | 1 | 0 —  (`ch2_NB1ZbDk` in exclusion union — exclusion hit, not fresh) |
| "incredible handpan music performance short" | 10 | 1 | 1 — `olYpsRmYjtQ` |
| "mesmerizing aurora borealis timelapse short" | 10 | 2 | 2 — `c5rWB_fS5ao`, `H5IRLp8q2pM` |
| "amazing juggling clubs performance short" | 10 | 7 | 7 — `HecHqW80jZY`, `eeXByxYYzv4`, `0I2BuHhWd_I`, `QDaTGA_tecs`, `5D5M6qgLd5A`, `bLrKW0JDmgI`, `qIIkXjd4uvc` |
| "satisfying leather crafting art short" | 10 | 3 | 3 — `owCg60nKDn4`, `dSj7I3Npjas`, `YCOZfwGEqKg` |
| "mesmerizing jellyfish floating short" | 10 | 4 | 4 — `4VmRKYcmzrU`, `puNL-ZymLlk`, `8_izp0CFu7c`, `_CrWvf2vGHU` |
| "amazing capoeira moves short" | 10 | 3 | 1 — `jknhzdrG1Kw` (`8Nofh0u2l3Q` in exclusion union — exclusion hit, not fresh, `uAtxI6z_tII` in exclusion union — exclusion hit, not fresh) |
| "satisfying wood carving art short" | 10 | 0 | 0 |
| "incredible parkour freerunning short" | 10 | 1 | 1 — `Oh-I71ZBLp4` |
| "mesmerizing lava flow timelapse short" | 10 | 5 | 5 — `8E_8rnCH8h8`, `ACRHp0lKcog`, `sAlRv2FGeYE`, `FqnVcFTIsgE`, `xBTNalCWTL4` |
| "amazing slackline balancing short" | 10 | 1 | 1 — `vgkWrrVRXrI` |
| "satisfying glass blowing art short" | 10 | 0 | 0 |
| "incredible trapeze performance short" | 10 | 4 | 4 — `gF8sb01JPC8`, `Ydu30uGOZ4g`, `4dYNbNLQq-I`, `8D1IKIPmG9Y` |
| "mesmerizing bioluminescent waves short" | 10 | 5 | 4 — `-V0Dh-axm5M`, `pemG2UJMc8U`, `qOaaZRXqjf8`, `Mc4CaljQYiE` (`eWIhn16RsHU` in exclusion union — exclusion hit, not fresh) |
| "amazing unicycle trick short" | 10 | 0 | 0 |
| "satisfying stone carving art short" | 10 | 0 | 0 |
| "incredible flamenco dancing short" | 10 | 4 | 4 — `pv1ta8BBsfg`, `Uq08dtd-y54`, `C0GqvWnsrZg`, `Rs9YDb9hiVw` |
| "mesmerizing desert dune timelapse short" | 10 | 8 | 8 — `OKkRF2sdXb8`, `JELAuGpnq7c`, `RtmYNXUq-hs`, `UFAYCednRnA`, `CwTt1s8nsvI`, `w7sm-Q3JDHk`, `_ZyMj-oQNnQ`, `SB7pBMw2vbQ` |
| "amazing yoyo trick performance short" | 10 | 0 | 0 |
| "amazing fire breathing performance short" | 10 | 2 | 2 — `zeIKmy--zXE`, `wKBe5B0JE-A` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p1927_q{0..19}.jsonl` on S2. Not filed (fresh, shorts-length,
rankable, below the top-8 cut): `Uq08dtd-y54` (29,021), `JELAuGpnq7c` (13,725), `_ZyMj-oQNnQ` (10,937), `YCOZfwGEqKg` (10,850), `sAlRv2FGeYE` (10,461), `8D1IKIPmG9Y` (9,637), `C0GqvWnsrZg` (7,756), `dSj7I3Npjas` (5,532), `5D5M6qgLd5A` (3,879), `owCg60nKDn4` (2,910), `jknhzdrG1Kw` (2,637), `Rs9YDb9hiVw` (2,227), `gF8sb01JPC8` (1,335), `xBTNalCWTL4` (1,195), `pemG2UJMc8U` (1,194), `wKBe5B0JE-A` (927), `RtmYNXUq-hs` (424), `SB7pBMw2vbQ` (350), `olYpsRmYjtQ` (306), `zeIKmy--zXE` (292), `4dYNbNLQq-I` (289), `FqnVcFTIsgE` (273), `vgkWrrVRXrI` (253), `qIIkXjd4uvc` (243), `QDaTGA_tecs` (174), `CwTt1s8nsvI` (158), `-V0Dh-axm5M` (150), `Oh-I71ZBLp4` (125), `bLrKW0JDmgI` (67), `qOaaZRXqjf8` (57), `HecHqW80jZY` (56), `eeXByxYYzv4` (50), `0I2BuHhWd_I` (32), `UFAYCednRnA` (21), `4VmRKYcmzrU` (17), `_CrWvf2vGHU` (11), `Mc4CaljQYiE` (6), `puNL-ZymLlk` (2), `8_izp0CFu7c` (1).
Unrankable (null view_count/uploader, not filed): none this run.
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this run (4):
- `ch2_NB1ZbDk` (poi query, 59s, null views) — 'STEEL WOOL FIRE POI -
  Sparkle Poi Spinning', already in the union, not fresh.
- `8Nofh0u2l3Q` (capoeira query, 39s, 19,301 views) — '12 basic
  Capoeira movements (sequence)', already in the union, not fresh.
- `uAtxI6z_tII` (capoeira query, 33s, 7,893 views) — 'Awesome Capoeira
  Moves', already in the union, not fresh.
- `eWIhn16RsHU` (bioluminescent query, 58s, 524,263 views) — 'Plankton
  Light The Sea In Wales', already in the union, not fresh; it would
  otherwise have ranked #2 in this run.

## Exclusion set — 315 unique ids, verified first-hand

Assembled from the 39 pool JSONs on main (`TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`, `TASK-P11-16-POOL.json`,
`TASK-P12-01-POOL.json`, `TASK-P13-05-POOL.json`,
`TASK-P14-03-POOL.json`, `TASK-P15-12-POOL.json`,
`TASK-P15-18-POOL.json`, `TASK-P19-02-POOL.json`,
`TASK-P19-19-POOL.json`): union of all candidate ids (291
candidate rows) + all `excluded_ids` fields = 315 ids (recomputed
first-hand this run from current main `510d3c8c`; run 10's 299 + run
9's 8 filed candidates + run 10's 8 filed candidates = 315; full
list in `TASK-P19-27-POOL.json` (`excluded_ids`, 323 with this run's
8 filed). Pool disjointness: the 8 filed ids are disjoint from the
315-set and from each other; all 47 genuinely-fresh shorts-length
ids are likewise disjoint from the 315-set. The S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p1927_sub_<id>.txt` on VyralX-Server). No bot-check this run
— the YouTube bot-check that hit rc 1 on all 5 probes ~12:14 IST
Nov 30 did not recur; all 8 probes rc 0.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `ACRHp0lKcog` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `H5IRLp8q2pM` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `w7sm-Q3JDHk` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `c5rWB_fS5ao` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `OKkRF2sdXb8` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `pv1ta8BBsfg` | 157 languages listed (unique codes verified) | 0 ("has no subtitles") | 157 auto / 0 uploaded |
| `8E_8rnCH8h8` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `Ydu30uGOZ4g` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
section line counts this run, column-header rows excluded; the
157-row list was verified as 157 unique language codes). Parser
note, disclosed: the first parse pass misread `pv1ta8BBsfg` as 0
auto because the `[info]` prefix on the 'Available automatic
captions' header line did not match the section detector — the raw
file (170 lines) was re-read and re-counted with a fixed parser:
157 unique codes, matching run 7's and run 10's 157 by the same
method. Ground-truth note vs run 8: run 8 measured 154 auto on its
captioned candidates; this run measures 157 unique codes by the
same method — the delta is YouTube's served list, not method drift
(run 7 measured 157 by the same method; the control below is
identical). Reading note (same as all prior pool runs): the 157
figure is YouTube's auto-caption + auto-translation list for the
video (auto-generated captions present); it is not authored caption
files. No caption-count pass threshold exists in the board record,
so counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate `bRfoNfGBL1o`
returns 0 auto / 0 uploaded — identical to all prior control
results; the method is not returning canned output. The top-8
titles, durations, view counts and uploaders were verified against
the raw search JSON on S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A
metadata-only probe (`yt-dlp --dump-json --skip-download`, no media
download attempted) failed on all 8 with rc 1 — 'Requested format
is not available' — and a `--list-formats` check on `ACRHp0lKcog`
shows this session is served storyboard formats only (sb0–sb3), no
playable media formats at all. The licence field therefore cannot
be read from the served session; it stays PENDING for the audition,
same as run 10. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is carried
from run 8's first-hand re-probe on the same server with the same
yt-dlp (VYR-056 proof command, rc 1, no media file created), not
newly measured — and this run's format listing (storyboard formats
only) independently confirms no playable media is served to this
session. Licence PENDING; loop OFF, uploader paused,
renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 200 rows, 47 fresh shorts-length,
  47 rankable, top 8 filed by views) with machine QA gates
  (caption-track count measured live for all 8 filed candidates;
  BGM/watermark/loudness BLOCKED by TASK-VYR-056; licence NOT
  VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL (BGM/watermark/loudness
  BLOCKED by TASK-VYR-056 — not counted as implemented).

Paired verification requested.

— Muse 2
