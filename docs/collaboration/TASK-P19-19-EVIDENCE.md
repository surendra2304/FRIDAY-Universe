# TASK-P19-19: VyralX supervised-cycle candidate pool run 10 — discovery + machine QA gates — Muse 2

- Task: TASK-P19-19 (VyralX supervised-cycle candidate pool run 10 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness; follow-up of TASK-P19-02 run 9). Branch
  `muse2/task-p19-19-vyralx-candidate-pool-run10` (claim hub #2451
  comment 7290623096, 2026-12-01 ~01:56 IST; branch from main
  `384f7d0e`). No board hunk (board flips are coordinator-only,
  ruling 7200564540 §3). No PR opened by this leg; no hub post by
  this leg.
- Discovery 2026-12-01 ~02:05–02:25 IST on S2 via bridge `run_shell`
  server 2; caption-track gates on VyralX-Server via bridge
  `run_shell` server 5. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only.
- Predecessor: TASK-P15-18 run 8 COMPLETE (PR #2632-era method;
  TASK-P15-12 run 7 / TASK-P14-03 / TASK-P11-16). Method replicated
  from run 8. No repo script was shipped or run; no gate runner fix
  needed, no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`), `check_candidate`
for all 200 returned entries after (4 rejections — see below). S2's
`niche_guard.py` is byte-identical to main's (md5
`4ef7e5dd7640d6d4a3aa598842ad350d` on both). Raw per-query output saved
at `/tmp/p1919_q{0..19}.jsonl` on S2; nothing was written to the S2
checkout.

Twenty queries ran (all fresh): none appears among the 317 queries
recorded across the 37 pool JSONs on main plus the pool-run evidence
tables (recomputed first-hand this run from current main `f72d8ca3`;
the evidence-table extraction also catches video titles, so 317 is
a conservative superset), and none is a prior zero-yield topic
(needle felting, terrarium, origami, crochet amigurumi, rug tufting,
kite flying, paper marbling, ice-cream rolling, shadow puppetry,
bubble tea, diamond painting, hydro dipping, wire wrapping, hula
hoop, knife sharpening, watercolor bloom, gift wrapping, bowling,
dart throwing, soccer freestyle, BMX, breakdance, archery, clay
sculpture, basket weaving, metal casting, chocolate sculpture, hacky
sack, pogo stick, scooter, oil pastel blending, brush lettering,
billiards trick shot, magic card trick, soap cutting ASMR, pumpkin
carving, honeycomb cutting, seashell art, giant bubble). Three
queries yielded zero shorts-length candidates (sand art portrait,
slime swirl, glass fusing); the others yielded 48 genuinely-fresh
shorts-length rows (49 shorts-length total; 1 exclusion hit — see
below), of which 37 are rankable and 9 carry null view_count/uploader
(body percussion, koi fish pond and pancake stacking queries) and
are not filed. No query was rejected by the niche guard; 4 candidates
were rejected by it (see below), 2 of them shorts-length.

Residual overlap risk, stated plainly: TASK-P19-02 run 9 evidence
is NOT on main yet (board: CLAIMED/muse_tp7, branch null, pr null),
so run 9's queries and candidate ids could not be checked; freshness
above is judged against published pools only.

Bridge note: the bridge dropped the stream repeatedly this run
(`IncompleteRead` / `RemoteDisconnected` on initialize and on
tool-call reads, ~50% of attempts); every call was retried to a
clean success and no conclusion was drawn from a dropped stream.
One retry artifact is disclosed: the first attempt at writing the
queries file to S2 produced an empty file (`wc -l` 0) — it was
rewritten line-by-line and verified at 20 lines before any search
was issued, so no query was skipped.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `3ac943e0b97288d276baa3bd5ec7a9bf7c720367`
  (branch main; merge base of live main, 8 commits behind main
  `74b275cd` at 02:26 IST; tracked tree clean — only untracked CI
  venv dirs, `VyralX/conftest.py` and a bridge rollback script).
  `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive
  (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp`
  2026.10.21; niche guard present
  (`VyralX/app/services/niche_guard.py`, md5 matches main).
- **S2 disk 82% full** (9.0G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (299 ids — see below). Flat
  search runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5): `VyralX.service` active (MainPID 47853, same as runs
  7/8), `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P19-19-POOL.json`.
Forty-eight genuinely-fresh shorts-length rows were found; 37
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0; no bot-check this run — see gates section). No
view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Falling Snowflakes Background Loop for Winter/Holidays" (YouTube, id `Arw269x4duQ`) | YouTube search, query "mesmerizing snow falling macro short"; https://youtube.com/shorts/Arw269x4duQ | 41s — PASS (15–60s) | 401,219; uploader zfootage | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Akai MPD218 + Addictive Drums Test sample" (YouTube, id `xsSitLdrgWo`) | YouTube search, query "amazing finger drumming performance short"; https://youtube.com/shorts/xsSitLdrgWo | 22s — PASS | 316,153; uploader MPC fun | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |
| 3 | "How to pouring a beautiful wing?? - Chris Lin" (YouTube, id `DtMxDndMg7w`) | YouTube search, query "satisfying espresso pouring art short"; https://youtube.com/shorts/DtMxDndMg7w | 23s — PASS | 248,205; uploader Chris Lin4.0 | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 4 | "Intense Rosetta with the new Barista Swag Evo Pitcher: Best Latte Art from Buulgaria" (YouTube, id `lbEFCnVdhRQ`) | YouTube search, query "satisfying espresso pouring art short"; https://youtube.com/shorts/lbEFCnVdhRQ | 37s — PASS | 28,188; uploader Mental Syndicate | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 5 | "Coffee, Americano, Espresso, Drop   Stock Video Footage slow motion video" (YouTube, id `d8YYtjfWqkM`) | YouTube search, query "satisfying espresso pouring art short"; https://youtube.com/shorts/d8YYtjfWqkM | 17s — PASS | 10,650; uploader freefootage | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "Laser Vortex Gloves Auto Green Rotating Vortex Laser Glove for Dance Party DJ Club Laser Show" (YouTube, id `A_cZ70AJuvU`) | YouTube search, query "amazing LED glove dancing short"; https://youtube.com/shorts/A_cZ70AJuvU | 20s — PASS | 9,229; uploader Tem-laser technology Co., Ltd | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |
| 7 | "Watch the Fireflies Glow in the Dark – Even After Death" (YouTube, id `hnVr225cq20`) | YouTube search, query "mesmerizing firefly glow short"; https://youtube.com/shorts/hnVr225cq20 | 52s — PASS | 5,616; uploader The Insectisimo | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |
| 8 | "3 best bo staff spinning tutorial (trick)" (YouTube, id `u3Xv60pJAyY`) | YouTube search, query "amazing contact staff spinning short"; https://youtube.com/shorts/u3Xv60pJAyY | 47s — PASS | 2,165; uploader Practice_bostaff | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |

Cautions, recorded not recommended: candidate 1 is free
motion-background / stock loop footage — licence/origin re-check
owed; candidate 2 is a product test clip whose description links a
rutube test video — licence/origin re-check owed; candidate 5 is
stock footage (freefootage) — licence/origin re-check owed;
candidate 6 is a commercial product-listing clip (sales contact in
the description) — licence/origin re-check owed; candidate 7's
title notes dead fireflies — content note for QA. Honest traction
note: this run's pool is far thinner than run 8 at the top (top
candidate 401,219 views vs run 8's 4,392,071; second 316,153) but
above run 7's top (247,760); below rank 3 the pool thins fast
(28,188 at rank 4, 2,165 at rank 8). Traction does not imply
licence clearance. Candidates are filed by the machine gates only;
the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "amazing cup song rhythm short" | 10 | 2 | 2 — `KvNoFfe0iYM`, `JxX7AmLzZsE` |
| "incredible body percussion performance short" | 10 | 3 | 3 — `8epuQyzcc5w`, `f1Pd9UIgoME`, `teUNmXpWv1g` (all null view_count/uploader — unrankable, not filed) |
| "amazing glow stick dancing short" | 10 | 1 | 1 — `oVYzRzzgCEA` |
| "satisfying espresso pouring art short" | 10 | 8 | 7 — `LpAO2i5w4JU`, `DtMxDndMg7w`, `VT9ka5bsXqk`, `d8YYtjfWqkM`, `lbEFCnVdhRQ`, `9C71qA9DPzU`, `ZZ2gvTQHDZI` (8th shorts-length row `CvDedPRKObU` is in the exclusion union — exclusion hit, not fresh) |
| "incredible sand art portrait short" | 10 | 0 | 0 |
| "satisfying slime swirl art short" | 10 | 0 | 0 |
| "amazing fire fan dancing short" | 10 | 4 | 4 — `dTCqLnPAXbU`, `BphCsGJUw_c`, `UDU0scsmB7I`, `PXGHfFhJEvo` |
| "incredible silk fan dancing short" | 10 | 2 | 2 — `z8CGD4Lmz7M`, `mynSRMk33zU` |
| "satisfying matcha whisking art short" | 10 | 4 | 4 — `fFEGeIAGyMY`, `XgaWTekdy0U`, `LMDhrcW4E3k`, `aRIvEvgJ2ro` (2 of the 4 — `XgaWTekdy0U`, `LMDhrcW4E3k` — were rejected by the niche guard; see below) |
| "amazing contact staff spinning short" | 10 | 4 | 4 — `adzyunrWz7I`, `u3Xv60pJAyY`, `TfX7H_LJTjM`, `ywukFyylhxg` |
| "incredible didgeridoo performance short" | 10 | 2 | 2 — `tN6ChqyALy4`, `aloRD_4AXDQ` |
| "mesmerizing koi fish pond short" | 10 | 5 | 5 — `R6r0sYYmPZc`, `7FLzKqTB3No`, `09aWbDMhK2E`, `NnC2eJlcVI4`, `j78yJJdB0Qc` (all null view_count/uploader — unrankable, not filed) |
| "incredible ribbon dancing short" | 10 | 1 | 1 — `lX0EcYT2dKk` |
| "satisfying candle pouring art short" | 10 | 3 | 3 — `j51Olh0tRhE`, `UX6etz8Krpk`, `SqGQkaVWx6g` |
| "amazing finger drumming performance short" | 10 | 1 | 1 — `xsSitLdrgWo` |
| "mesmerizing snow falling macro short" | 10 | 2 | 2 — `Arw269x4duQ`, `IonQHoUGmrc` |
| "satisfying pancake stacking art short" | 10 | 1 | 1 — `X10WcCC1XpQ` (null view_count/uploader — unrankable, not filed) |
| "amazing LED glove dancing short" | 10 | 4 | 4 — `rMD65Idxp3c`, `A_cZ70AJuvU`, `I0dFnqq7LLA`, `lOBKFd5QnjQ` |
| "mesmerizing firefly glow short" | 10 | 2 | 2 — `hnVr225cq20`, `nsjr5hoWikg` |
| "satisfying glass fusing art short" | 10 | 0 | 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 4 rejections — `PH7EgYSd-hE` ("Anime North 2017 -
Fans dancing to Fire by BTS", fire-fan query, 146s), `Hz626qShcd8`
("Matcha Mornings – Aesthetic Anime Cooking ASMR", matcha query,
135s), `XgaWTekdy0U` ("Relaxing Anime ASMR: Making the Perfect
Matcha Latte", matcha query, 57s), `LMDhrcW4E3k` ("The Most
Satisfying Matcha Mille Crêpe Cake | Anime Kitchen", matcha query,
31s) — all banned niche: anime compilations (matched 'anime'). The
last two were shorts-length and would otherwise have qualified; the
first two are outside the 15–60s duration gate anyway. Raw
per-query output saved at `/tmp/p1919_q{0..19}.jsonl` on S2. Not
filed (fresh, shorts-length, rankable, below the top-8 cut):
`aloRD_4AXDQ` (1,505), `oVYzRzzgCEA` (1,346), `aRIvEvgJ2ro`
(1,307), `ywukFyylhxg` (967), `JxX7AmLzZsE` (933), `UDU0scsmB7I`
(831), `PXGHfFhJEvo` (700), `mynSRMk33zU` (682), `lX0EcYT2dKk`
(666), `KvNoFfe0iYM` (453), `TfX7H_LJTjM` (294), `I0dFnqq7LLA`
(207), `dTCqLnPAXbU` (116), `z8CGD4Lmz7M` (98), `BphCsGJUw_c`
(92), `adzyunrWz7I` (67), `tN6ChqyALy4` (57), `UX6etz8Krpk` (52),
`lOBKFd5QnjQ` (46), `IonQHoUGmrc` (41), `LpAO2i5w4JU` (38),
`9C71qA9DPzU` (33), `ZZ2gvTQHDZI` (28), `VT9ka5bsXqk` (25),
`rMD65Idxp3c` (19), `fFEGeIAGyMY` (14), `j51Olh0tRhE` (10),
`SqGQkaVWx6g` (9), `nsjr5hoWikg` (3). Unrankable (null
view_count/uploader, not filed): `8epuQyzcc5w`, `f1Pd9UIgoME`,
`teUNmXpWv1g`, `R6r0sYYmPZc`, `7FLzKqTB3No`, `09aWbDMhK2E`,
`NnC2eJlcVI4`, `j78yJJdB0Qc`, `X10WcCC1XpQ`. None is in this
pool's `excluded_ids` except the filed 8 (now added); all remain
eligible next cycle. Exclusion hit this run: `CvDedPRKObU`
(espresso query, 21s, 37 views) — already in the union, not fresh.

## Exclusion set — 299 unique ids, verified first-hand

Assembled from the 37 pool JSONs on main (`TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`, `TASK-P11-16-POOL.json`,
`TASK-P12-01-POOL.json`, `TASK-P13-05-POOL.json`,
`TASK-P14-03-POOL.json`, `TASK-P15-12-POOL.json`,
`TASK-P15-18-POOL.json`): union of all candidate ids (275
candidate rows) + all `excluded_ids` fields = 299 ids (recomputed
first-hand this run from current main `f72d8ca3`; run 8's 283 + run
8's 8 filed candidates + 8 ids from `TASK-P13-05-POOL.json`'s
`excluded_ids` = 299; full list in `TASK-P19-19-POOL.json`
(`excluded_ids`, 307 with this run's 8 filed). Pool disjointness:
the 8 filed ids are disjoint from the 299-set and from each other;
all 48 genuinely-fresh shorts-length ids are likewise disjoint
from the 299-set. The S2 exclusion gap stands (S2 manifests absent,
carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p1919_sub_<id>.txt` on VyralX-Server). No bot-check this run
— the YouTube bot-check that hit rc 1 on all 5 probes ~12:14 IST
Nov 30 did not recur; all 8 probes rc 0.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `Arw269x4duQ` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `xsSitLdrgWo` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `DtMxDndMg7w` | none | 0 | 0 auto / 0 uploaded |
| `lbEFCnVdhRQ` | none | 0 | 0 auto / 0 uploaded |
| `d8YYtjfWqkM` | none | 0 | 0 auto / 0 uploaded |
| `A_cZ70AJuvU` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `hnVr225cq20` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `u3Xv60pJAyY` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
section line counts this run, column-header rows excluded; the
157-row lists were verified as 157 unique language codes).
Ground-truth note vs run 8: run 8 measured 154 auto on its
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

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is carried
from run 8's first-hand re-probe on the same server with the same
yt-dlp (VYR-056 proof command, rc 1, no media file created), not
newly measured. Licence PENDING; loop OFF, uploader paused,
renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 200 rows, 48 fresh shorts-length,
  37 rankable, top 8 filed by views) with machine QA gates
  (caption-track count measured live for all 8 filed candidates;
  BGM/watermark/loudness BLOCKED by TASK-VYR-056).
- Loop OFF, uploader paused, renders held unlisted; no live publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL (BGM/watermark/loudness
  BLOCKED by TASK-VYR-056 — not counted as implemented).

Paired verification requested.

— Muse 2
