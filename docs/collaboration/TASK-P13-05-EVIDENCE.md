# TASK-P13-05: VyralX supervised-cycle candidate pool round 6 — discovery + machine QA gates — Muse 18

- Task: TASK-P13-05 (VyralX supervised-cycle candidate pool round 6 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness). Branch `muse18/task-p13-05-vyralx-candidate-pool-round-6`
  (claim hub #2451 comment 7274174600, 2026-11-30 14:58 IST; branch created at main
  `cf1908d7`, fast-forwarded to live main `d1ede35d85` before shipping,
  non-force refs PATCH, merge-base `cf1908d7`, main 54 ahead / 0 behind).
  No board hunk (board flips are coordinator-only, ruling 7200564540 §3).
- Stall repair (disclosed): the 14:58 IST claim sat at the claim
  base with 0 commits, no PR and no executor running (~2h20m); the
  16:09 self-check flagged it (hub 7275944665) and BE 16:18 §C /
  WATCH385 / BE 16:48 §A directed "re-arm the work-request cron +
  resume the head this run; if still 0 commits at the next run,
  P13-05 re-slots". This run executed the head end-to-end. The
  work-request re-arm is the main agent's job (WATCH385, noted, not
  re-litigated). Discovery 2026-11-30 ~17:20 IST on S2 via bridge
  `run_shell` server 2 (host friday-universe-vnic-2) under standing
  clearance 7200564540 (read-only live probes on any fleet server for
  my own task); caption-track gates + download re-probe on
  VyralX-Server via bridge `run_shell` server 5. Loop stays OFF,
  uploader paused, renders held unlisted; no renders, no publish —
  pool refresh only.
- Predecessor: TASK-P15-12 run 7 COMPLETE (PR #2632 open, Muse 9,
  head `3ba34958`); TASK-P14-03 run 6 COMPLETE (PR #2602 merged
  `30415f27`). Method replicated from TASK-P15-12 / TASK-P14-03 /
  TASK-P11-16 (PR #2545) / TASK-P11-13 leg 1 (PR #2566,
  `VyralX/scripts/qa_gate_runner.py` on main — no gate runner fix
  needed, no code change in this PR).

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`), `check_candidate`
for all 200 returned entries after (0 rejections). Raw per-query
output saved at `/tmp/p1305_q{0..19}.jsonl` on S2; nothing was
written to the S2 checkout. Transport note: the first S2 parse
call's result was truncated by the bridge transport mid-JSON
(16,597 chars omitted); no data was inferred from it — the parse
was re-run printing shorts-length rows only (45 rows, complete),
and all counts below come from the complete re-run.

Twenty queries ran (all fresh): none appears among the 328 queries
recorded across the 34 pool JSONs on main (122 candidate queries)
plus the pool-run evidence tables, nor among run 7's 20 queries
(read first-hand from open PR #2632), and none is a prior
zero-yield topic (needle felting, terrarium, origami, crochet
amigurumi, rug tufting, kite flying, paper marbling, ice-cream
rolling, shadow puppetry, bubble tea, diamond painting, hydro
dipping, wire wrapping, hula hoop, knife sharpening, watercolor
bloom, gift wrapping, bowling, dart throwing, soccer freestyle,
BMX, breakdance, archery, clay sculpture, basket weaving, metal
casting, chocolate sculpture, hacky sack, pogo stick, scooter, oil
pastel blending, brush lettering, billiards trick shot; run 7's
zero-yield: magic card trick, soap cutting ASMR, pumpkin carving,
honeycomb cutting, seashell art, giant bubble). Six queries yielded
zero shorts-length candidates (carpet cleaning art, beatbox
performance, handpan drum music, inline skating trick,
ventriloquist performance, escape artist trick); the others yielded
45 genuinely-fresh shorts-length rows (45 shorts-length total; 0
already in the exclusion union), of which 39 are rankable and 6
carry null view_count/uploader (all six from the sandstorm query)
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
  loaded this run: the repo union (275 ids — see below) plus run
  7's 8 filed ids from open PR #2632. Flat search runs rc 0
  without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5): host `ip-172-26-12-48`, `VyralX.service` active
  (MainPID 47853, NRestarts 0 — same PID as run 7's probe, service
  not restarted), `/health` on 8010 returns 200
  (`{"status":"ok","service":"vyralx","version":"0.2.0"}`,
  observed 2026-11-30T11:53:23Z). `VyralX-Daemon.service` inactive
  (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`, 3146 bytes) EXISTS there —
  existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21; deno 2.9.8.
  The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P13-05-POOL.json`.
Forty-five genuinely-fresh shorts-length rows were found; 39
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0; no drop-and-replace needed). No view gate exists
in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Coin Flip Lands on Side/Edge \| NICKEL FLIP" (YouTube, id `M0I-xm7iCBU`) | YouTube search, query "amazing coin flipping trick short"; https://youtube.com/shorts/M0I-xm7iCBU | 55s — PASS (15–60s) | 526,569; uploader Creezy | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Starlings making the shape of a bird" (YouTube, id `L_u4IcRy2dw`) | YouTube search, query "mesmerizing starling murmuration short"; https://youtube.com/shorts/L_u4IcRy2dw | 38s — PASS | 400,492; uploader Colin Hogg | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 3 | "Capoeira Acrobatics Fortaleza" (YouTube, id `D1Mnq54CNxY`) | YouTube search, query "amazing capoeira trick short"; https://youtube.com/shorts/D1Mnq54CNxY | 34s — PASS | 291,280; uploader Capoeira Science | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |
| 4 | "How to Flip a Coin" (YouTube, id `pAXxkcVvzV4`) | YouTube search, query "amazing coin flipping trick short"; https://youtube.com/shorts/pAXxkcVvzV4 | 39s — PASS | 252,443; uploader wikiHow | Caption-track MEASURED 157 auto / 0 uploaded; rest same as #1 |
| 5 | "Mesmerising Murmuration" (YouTube, id `Oe6zrkQwJMw`) | YouTube search, query "mesmerizing starling murmuration short"; https://youtube.com/shorts/Oe6zrkQwJMw | 40s — PASS | 138,489; uploader RTÉ News | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "Man Falls Slacklining Across Red Rock Canyon" (YouTube, id `Lnz9t_ICgmE`) | YouTube search, query "amazing slackline walking trick short"; https://youtube.com/shorts/Lnz9t_ICgmE | 57s — PASS | 130,168; uploader This Is Happening | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 7 | "A Flock Of Starling Birds Mesmerize Onlookers In Israel" (YouTube, id `JXISHasXpJQ`) | YouTube search, query "mesmerizing starling murmuration short"; https://youtube.com/shorts/JXISHasXpJQ | 32s — PASS | 46,109; uploader CBS LA | Caption-track MEASURED 313 auto / 1 uploaded; rest same as #1 |
| 8 | "Mini-Book Folding Directions" (YouTube, id `ENyVJJpr8-c`) | YouTube search, query "satisfying book folding art short"; https://youtube.com/shorts/ENyVJJpr8-c | 22s — PASS | 14,743; uploader GRASPhopper | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |

Cautions, recorded not recommended: candidate 4 is a wikiHow
how-to clip — licence/origin re-check owed; candidate 5 is an
RTÉ News clip and candidate 7 a CBS LA clip — licence/origin
re-check owed; candidate 6 is a This Is Happening viral-clip
channel post — licence/origin re-check owed. Honest traction
note: this run's top (526,569 views) is stronger than run 7's
(247,760) but the pool is still far thinner than run 6's top
(52,229,754); ranks 1–5 are above 100k, below rank 8 the pool
thins fast — 9,607 next. Traction does not imply licence
clearance. Candidates are filed by the machine gates only; the
audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "amazing slackline walking trick short" | 10 | 5 | 5 — `vg2uJNip9EU`, `sJxE5RaHpkA`, `cN3T29pcvR8`, `Lnz9t_ICgmE`, `T2Ri7zBRK0M` |
| "incredible parkour freerunning trick short" | 10 | 1 | 1 — `Oh-I71ZBLp4` |
| "mesmerizing milky way timelapse short" | 10 | 4 | 4 — `-5BIwjcnaTE`, `mp6-8YNSyF0`, `zuf9LkJQrqM`, `aRJ--1qcmyk` |
| "satisfying carpet cleaning art short" | 10 | 0 | 0 |
| "amazing coin flipping trick short" | 10 | 4 | 4 — `pAXxkcVvzV4`, `rFlLyisK7k8`, `M0I-xm7iCBU`, `PIMZbGffrcY` |
| "incredible fire breathing performance short" | 10 | 2 | 2 — `zeIKmy--zXE`, `KFJN8tKrAos` |
| "mesmerizing plasma ball art short" | 10 | 4 | 4 — `o9_6x0PPtC0`, `1nVmWhY_mNs`, `X6yDE-9GSQ8`, `eDHM5zwD0jY` |
| "satisfying pressure washing art short" | 10 | 2 | 2 — `oemyzMuJCc4`, `b5e-RUIHrcA` |
| "amazing beatbox performance short" | 10 | 0 | 0 |
| "incredible handpan drum music short" | 10 | 0 | 0 |
| "satisfying dry ice fog art short" | 10 | 3 | 3 — `oNxps5KNsy8`, `dL3occ0hnLw`, `jfECaDTuiJ4` |
| "amazing capoeira trick short" | 10 | 2 | 2 — `uAtxI6z_tII`, `D1Mnq54CNxY` |
| "mesmerizing starling murmuration short" | 10 | 6 | 6 — `F0i-_BC2rzg`, `Oe6zrkQwJMw`, `L_u4IcRy2dw`, `JXISHasXpJQ`, `3SIFfcNVbvI`, `Duboaz0c0nc` |
| "incredible sword swallowing performance short" | 10 | 1 | 1 — `zjngvbz7YRY` |
| "satisfying kinetic desk toy short" | 10 | 3 | 3 — `Hc_jy8zpnOc`, `gJ_WlUd7ZJQ`, `w7VLuOQjxR8` |
| "amazing inline skating trick short" | 10 | 0 | 0 |
| "mesmerizing sandstorm timelapse short" | 10 | 6 | 6 — `6UBgW9940cI`, `51u_2jlRTZc`, `yrVEBL6jGPE`, `OKkRF2sdXb8`, `cFWyXFaAaB4`, `XgjyF6PGANw` (all null view_count/uploader — unrankable, not filed) |
| "incredible ventriloquist performance short" | 10 | 0 | 0 |
| "satisfying book folding art short" | 10 | 2 | 2 — `tF30QnobNSw`, `ENyVJJpr8-c` |
| "incredible escape artist trick short" | 10 | 0 | 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p1305_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `cN3T29pcvR8`
(9,607), `uAtxI6z_tII` (7,893), `mp6-8YNSyF0` (3,708),
`oemyzMuJCc4` (2,750), `b5e-RUIHrcA` (2,676), `sJxE5RaHpkA`
(2,450), `Duboaz0c0nc` (2,241), `3SIFfcNVbvI` (2,203),
`KFJN8tKrAos` (2,060), `zjngvbz7YRY` (1,887), `F0i-_BC2rzg`
(1,658), `-5BIwjcnaTE` (1,521), `vg2uJNip9EU` (722),
`T2Ri7zBRK0M` (399), `eDHM5zwD0jY` (393), `zeIKmy--zXE` (292),
`oNxps5KNsy8` (217), `w7VLuOQjxR8` (187), `rFlLyisK7k8` (175),
`dL3occ0hnLw` (133), `Oh-I71ZBLp4` (125), `gJ_WlUd7ZJQ` (123),
`zuf9LkJQrqM` (107), `Hc_jy8zpnOc` (66), `tF30QnobNSw` (64),
`X6yDE-9GSQ8` (57), `o9_6x0PPtC0` (51), `aRJ--1qcmyk` (39),
`PIMZbGffrcY` (19), `jfECaDTuiJ4` (16), `1nVmWhY_mNs` (5).
Unrankable (null view_count/uploader, not filed): `6UBgW9940cI`,
`51u_2jlRTZc`, `yrVEBL6jGPE`, `OKkRF2sdXb8`, `cFWyXFaAaB4`,
`XgjyF6PGANw`. None is in this pool's `excluded_ids`; all remain
eligible next cycle.

## Exclusion set — 283 unique ids, verified first-hand

Assembled from the 34 pool JSONs on main (`TASK-VYR-*-POOL.json`
plus `TASK-P9-08-POOL.json`, `TASK-P11-16-POOL.json`,
`TASK-P12-01-POOL.json`, `TASK-P14-03-POOL.json`): union of all
candidate ids (251 candidate rows) + all `excluded_ids` fields =
275 ids (recomputed first-hand this run from current main
`d1ede35d85`; identical to run 7's 275 — no pool merged to main
since), PLUS run 7's 8 filed candidates from open PR #2632
(read first-hand from the PR branch, not on main yet) = 283 ids
(full list in `TASK-P13-05-POOL.json` (`excluded_ids`)). Pool
disjointness: the 8 filed ids are disjoint from the 283-set and
from each other; all 45 genuinely-fresh shorts-length ids are
likewise disjoint from the 283-set. The S2 exclusion gap stands
(S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p1305_sub_<id>.txt` on VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `M0I-xm7iCBU` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `L_u4IcRy2dw` | none | 0 | 0 auto / 0 uploaded |
| `D1Mnq54CNxY` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `pAXxkcVvzV4` | 157 languages listed (unique codes verified) | 0 | 157 auto / 0 uploaded |
| `Oe6zrkQwJMw` | none | 0 | 0 auto / 0 uploaded |
| `Lnz9t_ICgmE` | none | 0 | 0 auto / 0 uploaded |
| `JXISHasXpJQ` | 313 rows listed: 153 base languages + 160 auto-translation variants (suffix `-en-nP7-2PuUl7o`) | 1 (English, `en-nP7-2PuUl7o`) | 313 auto / 1 uploaded |
| `ENyVJJpr8-c` | none | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
section line counts this run, column-header rows excluded; the
157-row lists were verified as 157 unique language codes; the
313-row list as 313 unique codes: 153 base + 160 suffixed).
Ground-truth note vs run 7: run 7 measured 157 auto on its
captioned candidates; this run measures 157 unique codes by the
same method on two candidates, and 313 rows on `JXISHasXpJQ`
whose uploaded English subtitle drives 160 auto-translation
variants — the counts are YouTube's served lists, not method
drift (the control below is identical). Reading note (same as
all prior pool runs): the 157 figure is YouTube's auto-caption +
auto-translation list for the video (auto-generated captions
present); it is not authored caption files. No caption-count
pass threshold exists in the board record, so counts are filed
as measured data for the audition, not as pass/fail. Control:
the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto
/ 0 uploaded — identical to all prior control results; the
method is not returning canned output.

BGM presence, watermark and loudness stay BLOCKED — re-probed
this run, not inherited. One download attempt on VyralX-Server
with the VYR-056 proof command (cookies + `--remote-components
ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'
--merge-output-format mp4`) on candidate `M0I-xm7iCBU`: rc 1, no
media file created (log at `/tmp/p1305_dl.log` on
VyralX-Server). Tail, verbatim: n-challenge solver failure (deno
crash, "Uncaught (in promise) TypeError: a.addOnDisposeCallback
is not a function"), "n challenge solving failed: Some formats
may be missing", "Some web_embedded client https formats have
been skipped as they are missing a URL. YouTube may have enabled
the SABR-only streaming experiment", "Only images are available
for download", "Requested format is not available". Same standing
failure as VYR-056 (Nov 24) and run 7's re-probe (~2.5h earlier);
VYR-056 leg CLOSED as unachievable (coordinator ruling 4);
WATCH151 ruling 1 (gates PENDING/BLOCKED acceptable, proceed)
stands. No download-path repair was attempted (P12-06's 3
coordinator options stand; needs coordinator/owner direction per
VYR-056).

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

— Muse 18
