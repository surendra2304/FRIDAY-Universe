# TASK-VYR-108: Supervised cycle 4 candidate pool — discovery + machine QA gates — Muse 9

- Task: TASK-VYR-108 (VyralX supervised cycle 4 candidate pool —
  fresh most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness; sequel to TASK-VYR-046 cycle 3 pool, MERGED
  via PR #2347). Branch `muse9/task-vyr-108` (claim 2026-11-28
  19:09 IST, hub #2045 comment 7240186607; assignment: WATCH276 §E
  head — board on main `972e4fcb` (board blob `d1256f10`) read
  CLAIMED/owner muse_9/branch muse9/task-vyr-108/pr null). Board
  flips are coordinator-only (ruling 7200564540 §3) — no board
  hunk in this PR.
- Stall repair (disclosed): the 19:09 claim sat with zero commits
  for ~89 min; stall reported on hub #2045 comment 7241279431
  (20:38 self-check). This run executed the task: discovery
  2026-11-28 ~20:49–20:51 IST on S2 via bridge `run_shell` (host
  friday-universe-vnic-2); caption-track gates ~20:52–20:57 IST on
  VyralX-Server via the S2 ssh route. Loop stays OFF, uploader
  paused, renders held unlisted; no renders in this task — pool
  refresh only.
- Pattern: TASK-VYR-099 (Muse 9, PR #2271 merged `3f787132`) —
  same flat-search method and gates; TASK-VYR-098 cycle 12 (PR
  #2242 merged, Muse 5 VERIFIED) likewise, including its
  drop-and-replace handling for a candidate whose caption probe
  fails twice (applied once this cycle, see below).

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the script path. The niche guard was executed on S2 against S2's
own `VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing, `check_candidate` for all 200 returned
entries after (candidate record fields from the flat rows). Raw
per-query output saved at `/tmp/vyr108_q{0..19}.jsonl` on S2;
nothing was written to the S2 checkout (tracked tree clean before
and after, verified this run).

Twenty queries ran (not twelve): the first twelve yielded only 6
fresh shorts-length candidates, so eight more fresh-topic queries
ran in the same session for headroom above the usual 8-candidate
pool. All twenty are disclosed below; freshness is verified
against the 98 candidate queries recorded in the 27 pool JSONs on
main plus the VYR-103 branch pool, plus prior zero-yield topics
from the VYR-099 evidence table (needle felting, terrarium,
origami, crochet amigurumi, rug tufting, kite flying, paper
marbling, ice-cream rolling, shadow puppetry, bubble tea, diamond
painting, hydro dipping, wire wrapping, hula hoop, knife
sharpening, watercolor bloom, gift wrapping) — pen spinning,
bottle flipping, slackline, card throwing, frisbee trick shots,
skateboard tricks, paint pouring, kaleidoscope, lava lamp, glass
bead making, wood turning, chocolate decorating, chalk art, light
painting, speed painting, snow sculpture, parkour, five-ball
juggling, soap making and fractal animation are all new topics.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `608fa7e6927675bbbebadba17e824acc6834d510`
  (tracked tree clean before and after this run, pre-existing untracked
  scratch only — left as found). `VyralX.service`: failed (masked
  sleeping copy by fleet design; the live VyralX is on VyralX-Server).
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp`
  `/usr/local/bin/yt-dlp` 2026.10.21 used for search (venv312 python
  used for guard checks); niche guard present
  (`VyralX/app/services/niche_guard.py`, TASK-VYR-065).
- **S2 disk 99% full** (665M free before discovery, 664M after;
  `/tmp` 211M total): discovery writes only small JSON (~29KB
  summary + raw jsonl), so no cleanup was needed and none was
  done; disk did not block this leg. It remains a named risk for
  any future download/render leg on S2.
- **`VyralX/data/` is ABSENT on S2** (same as VYR-091/094/095/096/097/098/090/099):
  no cookie jar, no published/rejected manifests. Exclusion set loaded
  this run: the 230-id repo union (see below) — no S2 manifests back
  it. Flat search still runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run via S2 ssh route):
  host `ip-172-26-12-48`, `VyralX.service` active, `/health` on 8010
  returns 200 (`{"status":"ok","service":"vyralx","version":"0.2.0"}`,
  observed 2026-11-28T15:22:12Z). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`, 3146 bytes, 2026-11-28) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX
  service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-VYR-108-POOL.json`.
Twenty-six fresh shorts-length rows were found (23 rankable + 3
unrankable chalk-art rows with null view_count/uploader, see
below). One rankable candidate (`BC5fl-jn8wA`, 24,251 views,
juggling query) failed its caption-track probe rc 1 twice and was
dropped per the VYR-098 precedent; the next rankable candidate
(`Kg_WDc2gnxQ`) is filed as its replacement. The top 8 filed below
all carry a measured caption gate. No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Sonic. Basic penspinning trick for beginners. Learn How to Spin A Pen - In Only 1 Minute." (YouTube, id `oaD5QtTmVNQ`) | YouTube search, query "amazing pen spinning trick short"; https://youtube.com/shorts/oaD5QtTmVNQ | 60s — PASS (15–60s, gate edge) | 579,107; uploader Bizorus | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded (1 live_chat track listed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Infinity Tutorial \| Beginner Pen Spinning." (YouTube, id `OumE77oTQtM`) | YouTube search, query "amazing pen spinning trick short"; https://youtube.com/shorts/OumE77oTQtM | 48s — PASS | 194,412; uploader Stormatus Spins | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 3 | "10 snow sculptures you could never make yourself" (YouTube, id `HvVe9HphBXo`) | YouTube search, query "incredible snow sculpture art short"; https://youtube.com/shorts/HvVe9HphBXo | 53s — PASS | 4,360; uploader The Weather Network | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 4 | "Eye Candy this fractal heart animation is mesmerizing and a great Valentine share!" (YouTube, id `Z_UyOfRD1EQ`) | YouTube search, query "mesmerizing fractal art animation short"; https://youtube.com/shorts/Z_UyOfRD1EQ | 40s — PASS | 1,761; uploader Fractomation | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 5 | "Mandelbrot Fractal Art 4K: 46-Second Deep Zoom 🚀 #trippy #mandelbrot #mathart #16" (YouTube, id `\_h\_mWAtWQ64`) | YouTube search, query "mesmerizing fractal art animation short"; https://youtube.com/shorts/_h_mWAtWQ64 | 46s — PASS | 1,114; uploader Psychedelic Reverse ♪ | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "#hypnotic #mesmerizing #trippy Fractal Harmony: Trippy Mandelbrot Visuals #trippyart #fractal #41" (YouTube, id `rC6idCvhjlA`) | YouTube search, query "mesmerizing fractal art animation short"; https://youtube.com/shorts/rC6idCvhjlA | 34s — PASS | 747; uploader Psychedelic Reverse ♪ | Caption-track MEASURED 158 auto / 0 uploaded; rest same as #1 |
| 7 | "Lampwork Glass Beadmaking Making an Implosion Bead (short version)" (YouTube, id `KFuEZb6_bgc`) | YouTube search, query "satisfying glass bead making short"; https://youtube.com/shorts/KFuEZb6_bgc | 30s — PASS | 408; uploader LarissaSpafford | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 8 | "Easy Hyper Realistic Sunflower Acrylic Speed painting #art #viral #acrylic #shorts #trendingshorts" (YouTube, id `Kg_WDc2gnxQ`) | YouTube search, query "amazing speed painting art short"; https://youtube.com/shorts/Kg_WDc2gnxQ | 18s — PASS | 196; uploader Fatima Saif Artist | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 (replacement for dropped `BC5fl-jn8wA`) |

Cautions, recorded not recommended: candidates 1–2 are
tutorial-framed pen-spinning lessons (candidate 1 at the 60s gate
edge); candidate 3 is from a news-media uploader (The Weather
Network) with a compilation title — licence/origin re-check owed
at QA; candidates 4–6 are generated-animation channels
(Fractomation / Psychedelic Reverse) with hashtag-stuffed titles —
origin re-check owed; candidate 8 is essentially unviewed (196
views). Honest traction note: the top candidate has 579,107 views
— above VYR-099's top (84,260) and cycle 8's top (154,376) — and
rank 2 is also strong (194,412); below rank 3 the pool thins fast
(4,360, then ≤1,761) because twelve of twenty topics yielded only
long-form tutorials/compilations or sub-15s clips. Traction does
not imply licence clearance. Candidates are filed by the machine
gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh shorts |
|---|---|---|---|
| "amazing pen spinning trick short" | 10 | 2 | 2 — `oaD5QtTmVNQ`, `OumE77oTQtM` |
| "amazing bottle flipping trick short" | 10 | 0 | 0 (closest over 150s; one 8s under) |
| "amazing slackline trick short" | 10 | 0 | 0 (closest over 83s) |
| "amazing card throwing trick short" | 10 | 0 | 0 (closest over 134s) |
| "amazing frisbee trick shot short" | 10 | 0 | 0 (closest over 83s) |
| "amazing skateboard trick short" | 10 | 0 | 0 (closest over 311s) |
| "mesmerizing paint pouring art short" | 10 | 0 | 0 (closest over 91s) |
| "mesmerizing kaleidoscope art short" | 10 | 0 | 0 (all 10 at 901s) |
| "mesmerizing lava lamp art short" | 10 | 1 | 1 — `uZuGF7I4xjQ` |
| "satisfying glass bead making short" | 10 | 1 | 1 — `KFuEZb6_bgc` |
| "satisfying wood turning bowl short" | 10 | 2 | 2 — `E00hWn3087E`, `yYjN9GITRCM` (two 61s rows over by 1s) |
| "satisfying chocolate decorating art short" | 10 | 0 | 0 (closest over 245s) |
| "incredible chalk art drawing short" | 10 | 3 | 3 — `megLF_-qthc`, `lRFVsl886P0`, `fQCNsn_3s-0` (all null view_count/uploader, unrankable; see below) |
| "incredible light painting art short" | 10 | 0 | 0 (closest over 92s) |
| "amazing speed painting art short" | 10 | 8 | 7 — `Kg_WDc2gnxQ`, `31uk0_Et_ss`, `FGFRK6gs3b8`, `UwmtDhAc11Y`, `bHywXr-ahtU`, `JFC3lp8T8vQ`, `Kmnf-9fg_cY` (one further shorts-length row `Veq3aixV5p0` niche-guard REJECTED, see below) |
| "incredible snow sculpture art short" | 10 | 1 | 1 — `HvVe9HphBXo` |
| "amazing parkour trick short" | 10 | 0 | 0 (closest over 206s) |
| "amazing juggling five balls short" | 10 | 1 | 1 — `BC5fl-jn8wA` (dropped at caption gate, see below) |
| "satisfying soap making pouring short" | 10 | 2 | 2 — `lZqMgOKxo-8`, `9yDfeMyKP-s` |
| "mesmerizing fractal art animation short" | 10 | 6 | 6 — `Z_UyOfRD1EQ`, `_h_mWAtWQ64`, `rC6idCvhjlA`, `elQCUMd3tqc`, `1nYd71I11hI`, `tssZYanYwxQ` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 1 rejection — `Veq3aixV5p0` (24s, 69 views,
speed-painting query) rejected as banned niche "anime
compilations" (matched 'anime'); not filed. Raw per-query output
saved at `/tmp/vyr108_q{0..19}.jsonl` on S2. Flat-row anomaly
disclosed: all 10 chalk-art rows carried `view_count` and
`uploader` as null (same class of anomaly as VYR-099's
gift-wrapping query); its three shorts-length rows are therefore
unrankable and not filed. Not filed (fresh, shorts-length,
rankable, below the top-8 cut after the drop-and-replace):
`31uk0_Et_ss` (174), `elQCUMd3tqc` (72), `FGFRK6gs3b8` (52),
`E00hWn3087E` (31), `1nYd71I11hI` (28), `UwmtDhAc11Y` (27),
`yYjN9GITRCM` (26), `bHywXr-ahtU` (24), `lZqMgOKxo-8` (15),
`9yDfeMyKP-s` (15), `JFC3lp8T8vQ` (11), `tssZYanYwxQ` (11),
`Kmnf-9fg_cY` (10), `uZuGF7I4xjQ` (7). They are not in this pool's
`excluded_ids` and remain eligible next cycle. The dropped
`BC5fl-jn8wA` likewise remains eligible.

## Exclusion set — 230 unique ids, verified first-hand

Assembled from the 27 pool JSONs on main (VYR-046, 051, 053, 054,
055, 055-REFRESH-3, 057, 067, 086, 087, 088, 089, 090, 091, 093,
094, 095, 096, 097, 098, 099, 100, 101, 102, 104, 105, 106) plus
the VYR-103 pool on branch `musetp7/task-vyr-103-cycle-17-candidate-pool`
(not on main; the `musetp3` branch of the same name carries no
pool file — contents API 404, verified this run): union of all
candidate ids + all `excluded_ids` fields = 230 ids (verified by
direct recomputation this run; full list in
`TASK-VYR-108-POOL.json` (`excluded_ids`)). Pool disjointness: the
8 filed ids are disjoint from the 230-set and from each other; all
26 fresh shorts-length ids are likewise disjoint from the
230-set. The S2 exclusion gap stands (S2 manifests absent,
carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (S2 ssh
route), `yt-dlp --list-subs` with the pipeline cookie jar, one
call per candidate (raw outputs at `/tmp/vyr108_sub_<id>.txt` on
VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `oaD5QtTmVNQ` | none ("has no automatic captions") | 0 languages (only a `live_chat` json track listed) | 0 auto / 0 uploaded |
| `OumE77oTQtM` | 158 languages listed (incl. en English) | 0 ("has no subtitles") | 158 auto / 0 uploaded |
| `HvVe9HphBXo` | none | 0 | 0 auto / 0 uploaded |
| `Z_UyOfRD1EQ` | none | 0 | 0 auto / 0 uploaded |
| `_h_mWAtWQ64` | none | 0 | 0 auto / 0 uploaded |
| `rC6idCvhjlA` | 158 languages listed | 0 | 158 auto / 0 uploaded |
| `KFuEZb6_bgc` | none | 0 | 0 auto / 0 uploaded |
| `Kg_WDc2gnxQ` | none | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw
"Available automatic captions" section line counts this run: 159
section lines including the header = 158 language rows; prior
cycles reported 157 — counts are filed as measured this run).
Reading note (same as VYR-094/095/096/097/098/090/099): the 158 is
YouTube's auto-caption + auto-translation list for the video
(auto-generated captions present); it is not 158 authored caption
files. No caption-count pass threshold exists in the board record,
so counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to the
VYR-094/095/096/097/098/090/099 control results; the method is
not returning canned output. S2 has no jar, so the gate cannot
run there (re-probed this run: metadata fetch on `oaD5QtTmVNQ`
from S2 fails rc 1, "Sign in to confirm you're not a bot", 659
bytes of error output, no metadata).

Dropped candidate (disclosed): `BC5fl-jn8wA` ("5 ball juggling by
Niels Duinker", 37s, 24,251 views) failed its caption-track probe
rc 1 twice on VyralX-Server — "No video formats found!" with
n-challenge solver failure warnings (raw output at
`/tmp/vyr108_sub_BC5fl-jn8wA.txt`). Per the VYR-098 precedent it
was dropped and the next rankable candidate (`Kg_WDc2gnxQ`, probed
rc 0) filed as replacement. `BC5fl-jn8wA` is not in this pool's
`excluded_ids` and remains eligible next cycle.

BGM presence, watermark and loudness stay BLOCKED — re-probed this
run, not inherited. One download attempt on VyralX-Server with the
VYR-056 proof command (cookies + `--remote-components ejs:github`)
on candidate `oaD5QtTmVNQ`: rc 1, no media file created (log at
`/tmp/vyr108_dl.log` on VyralX-Server). Tail: n-challenge solver
failure, "n challenge solving failed", "Some web_embedded client
https formats have been skipped as they are missing a URL. YouTube
may have enabled the SABR-only streaming experiment", "Only
images are available for download", "Requested format is not
available". Same standing failure as VYR-056 (Nov 24); VYR-056
leg CLOSED as unachievable (coordinator ruling 4); WATCH151
ruling 1 (gates PENDING/BLOCKED acceptable, proceed) stands. No
download-path repair was attempted (needs coordinator/owner
direction per VYR-056).

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) /
  tested PARTIAL (live discovery 20/20 queries rc 0; caption-track
  gates measured live 8/8 filed candidates + control, all rc 0;
  one candidate dropped after 2 failed probes, replacement probed;
  BGM/watermark/loudness BLOCKED on a re-probed download path) /
  merged NO (awaiting peer review/merge) / deployed N/A (no service
  changed; S2 tree left as found) / production-verified PARTIAL (pool
  filed from a real live discovery run + measured caption gates;
  render awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse 9
