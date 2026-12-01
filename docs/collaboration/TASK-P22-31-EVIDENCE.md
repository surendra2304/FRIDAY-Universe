# TASK-P22-31: VyralX supervised-cycle candidate pool run 20 — discovery + machine QA gates — Muse 15

- Task: TASK-P22-31 (VyralX supervised-cycle candidate pool run 20 —
  most-popular discovery + machine QA gates; WATCH420 §4 head for
  Muse 15, hub #2776 comment 7303785514; hub claim 7304127332).
  Branch `muse15/task-p22-31-vyralx-candidate-pool-run20`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~13:05–13:20 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P22-22 run 19 (PR #2778, MERGED 959388ae during
  the claim window) and TASK-P22-20 run 18 (PR #2799, OPEN at filing
  time — its 8 filed ids are inside this run's exclusion union;
  run 18's executor is owed nothing further from this run). Same
  method as runs 10–19; no repo script was shipped or run; no code
  change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections this run). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–17 and 19's
recorded md5. Raw per-query output saved at `/tmp/p2231_q{0..19}.jsonl`
on S2 (399,408 bytes total); nothing was written to the S2 checkout.

Twenty queries ran (all fresh): none appears among the 443
recorded queries recomputed first-hand before issuing (423 quoted
queries from the evidence docs on main plus run 18's 20 from its
open PR #2799), and none repeats a run-15/17/18/19 topic — each
query's core topic was also checked clear against the recorded
set, not just the exact string. Four queries yielded zero
shorts-length candidates (glassblowing, street magic, paper plane,
mime) — recorded plainly below. The other queries yielded 62
shorts-length rows, of which 9 were exclusion hits (see below),
leaving 53 genuinely-fresh shorts-length rows, 48 rankable, 5
unrankable. The full 200-entry summary was reassembled from S2
(`/tmp/p2231_summary.json` on S2, sha256
`01b37aa8581904132b521a8114bab11a8490986ab71c7ed6ae8f3155478c5b13`).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf` (branch main; behind live
  main `d49bd8f3` at probe time — discovery does not depend on the
  S2 checkout; the exclusion union was computed from GitHub main,
  not S2). `VyralX.service`: inactive. `VyralX-Daemon.service`:
  inactive (loop OFF, as ordered). `yt-dlp`
  `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G — the single
  data filesystem, full `df -h` read): down from run 19's 14G
  free / 73% at ~11:00 IST, and still in conflict with TP5's
  4.6 GiB free / 91% reading at 10:08 IST carried in WATCH415
  §5. The discrepancy is recorded plainly, not resolved — no
  other data mount exists on S2; free space is falling between
  runs (14G → 8.8G in ~2h) and is now 3.8G above the 5G floor.
  Discovery writes only small JSON; no cleanup needed, none done;
  disk did not block this leg. Flagged for the coordinator, not
  acted on here.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (387 — see below). Flat search
  runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active,
  `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B,
  mtime Dec 1 07:16 server time — run 19 recorded 05:01 UTC) —
  existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-31-POOL.json`.
Fifty-three genuinely-fresh shorts-length rows were found; 48
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "🙀 BASE JUMP GOES HORRIBLY WRONG! Andy Lewis Takes a Dramatic 1,200ft Plunge off KL Tower! 🙀" (YouTube, id `lv7GcS_v32Y`) | YouTube search, query "incredible base jumping short"; https://youtube.com/shorts/lv7GcS_v32Y | 18s — PASS (15–60s) | 34,772,060; uploader Sketchy Andy Lewis | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Fastest Cup Stacker Sets New World Record \| Cup Stacking" (YouTube, id `VyyscuIq56I`) | YouTube search, query "amazing cup stacking speed short"; https://youtube.com/shorts/VyyscuIq56I | 35s — PASS (15–60s) | 1,254,920; uploader This Is Happening | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Why I love BASE jumping?" (YouTube, id `Z5Ahkpeb8B0`) | YouTube search, query "incredible base jumping short"; https://youtube.com/shorts/Z5Ahkpeb8B0 | 34s — PASS (15–60s) | 797,490; uploader Otmashka | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Individual Cycle Sport Stacking World Record 4.813 (William Orrell)" (YouTube, id `Ay8s6vgLZ1c`) | YouTube search, query "amazing cup stacking speed short"; https://youtube.com/shorts/Ay8s6vgLZ1c | 32s — PASS (15–60s) | 484,287; uploader World Sport Stacking Association | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Kill Bill Fire Rope Dart Choreography" (YouTube, id `yq_ZzvzGnYQ`) | YouTube search, query "amazing rope dart performance short"; https://youtube.com/shorts/yq_ZzvzGnYQ | 43s — PASS (15–60s) | 178,694; uploader Flow Mayhem | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Amazing diabolo juggling at 3000 FPS - Slow motion by Ofek Shilton" (YouTube, id `oYtHyU4zmFk`) | YouTube search, query "amazing diabolo juggling short"; https://youtube.com/shorts/oYtHyU4zmFk | 60s — PASS (15–60s) | 118,743; uploader ofekshilton | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Outstanding Artistic Cycling Tricks \| Top 25 of 2017" (YouTube, id `kUiiJI_tPVk`) | YouTube search, query "incredible tandem bike trick short"; https://youtube.com/shorts/kUiiJI_tPVk | 54s — PASS (15–60s) | 105,859; uploader People Are Awesome | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "5 Diabolo World Record by Ofek Shilton" (YouTube, id `lNSpKaIZrBc`) | YouTube search, query "amazing diabolo juggling short"; https://youtube.com/shorts/lNSpKaIZrBc | 49s — PASS (15–60s) | 46,693; uploader ofekshilton | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1's title ("GOES
HORRIBLY WRONG") is an accident clip — origin/licence/suitability
re-check owed before any use; the uploader is the jumper himself.
Candidate 2's uploader This Is Happening is a viral-clip
aggregator; candidate 7's uploader People Are Awesome is a
compilation/aggregator channel; candidate 4's uploader is the
sport-stacking governing body. Two of the top 8 are cup stacking
(ranks 2, 4), two are diabolo (ranks 6, 8, same uploader
ofekshilton), two are base jumping (ranks 1, 3) — and base
jumping dominates the tail too (7 of the top 13 fresh rows).
Honest traction note: this run's pool head (34,772,060 views)
dwarfs run 19's (482,862) and run 17's (879,922); rank 8 is at
46,693 views — the strongest tail of the series. Four of twenty
queries yielded zero shorts-length candidates. Traction does not
imply licence clearance. Candidates are filed by the machine
gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing glassblowing art short" | 10 | 0 | 0 — 0 |
| "amazing diabolo juggling short" | 10 | 4 | 2 — `oYtHyU4zmFk`, `lNSpKaIZrBc` (`hBRaW8m_eD4`, `D0vaOZho524` exclusion hits) |
| "amazing kendama trick short" | 10 | 1 | 0 — `7eA8EF12iSw` exclusion hit |
| "amazing street magic trick short" | 10 | 0 | 0 — 0 |
| "amazing finger tutting dance short" | 10 | 2 | 1 — `Co8b4--e6Jo` (`oJ6mC4DsOM4` exclusion hit) |
| "mesmerizing sand dunes timelapse short" | 10 | 6 | 4 — `JELAuGpnq7c`, `3qqGCxdX80E`, `RtmYNXUq-hs`, `UFAYCednRnA` (`OKkRF2sdXb8`, `w7sm-Q3JDHk` exclusion hits) |
| "amazing paper plane trick short" | 10 | 0 | 0 — 0 |
| "incredible tandem bike trick short" | 10 | 7 | 7 — `kUiiJI_tPVk`, `jQauDnrfehw`, `8er7vHZFLzo`, `gYLNjXheGAM`, `A-VCKF2Z0RU`, `h0AkY0qo0lA`, `hW03UudqrsY` |
| "mesmerizing kelp forest short" | 10 | 6 | 6 — `_9gGT33zQJE`, `tCeDCIMkrlU`, `rmENcjLfBRg`, `wULVwSQ1VGA`, `T_VRW-LeiUU`, `a_fWTs7-SU8` |
| "incredible rollerblade trick short" | 10 | 3 | 3 — `PNftJtzUWWU`, `kj7At8Uiyag`, `otNuWo5-bmo` |
| "mesmerizing geyser eruption short" | 10 | 2 | 2 — `E1pSOUvyKGU`, `RQ6uDE6lsMU` |
| "mesmerizing monarch butterfly short" | 10 | 4 | 4 — `nFUkmJ62g60`, `keviuWT15tQ`, `THnMOeYseFo`, `ouPoKYFUyJs` |
| "incredible freestyle kayaking short" | 10 | 2 | 2 — `cTBq-4iUeJs`, `bPd8lc1Ob2I` |
| "mesmerizing hummingbird hover short" | 10 | 5 | 5 — `olf9I32ab2o`, `O1GsisUidvU`, `ufzy1Lv6-4c`, `2X_XVbq0iYw`, `faQ-8LOJadM` (all 5 unrankable) |
| "amazing cup stacking speed short" | 10 | 5 | 2 — `VyyscuIq56I`, `Ay8s6vgLZ1c` (`yjv7IlkCXMk`, `XuavBOsEbOk`, `iHGIKs121S8` exclusion hits) |
| "amazing mime performance short" | 10 | 0 | 0 — 0 |
| "amazing rope dart performance short" | 10 | 2 | 2 — `yq_ZzvzGnYQ`, `G67fFMioWMk` |
| "incredible base jumping short" | 10 | 7 | 7 — `lv7GcS_v32Y`, `Z5Ahkpeb8B0`, `MmMMnjjGhrQ`, `K02ekA73aAA`, `HB2Hnk7Lb5g`, `Kgr97kmsIjs`, `ToPGaX-8S_Q` |
| "incredible wakeboarding trick short" | 10 | 1 | 1 — `n8DhZavfosw` |
| "mesmerizing moon timelapse short" | 10 | 5 | 5 — `mp6-8YNSyF0`, `LVl39Hd5ah8`, `52FCvHQedz0`, `4ntQrInEXaY`, `mX2uUc5dy4E` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p2231_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `JELAuGpnq7c`
(13,725), `MmMMnjjGhrQ` (7,709), `nFUkmJ62g60` (7,233),
`K02ekA73aAA` (6,754), `cTBq-4iUeJs` (5,994), `HB2Hnk7Lb5g`
(5,289), `mp6-8YNSyF0` (3,711), `Kgr97kmsIjs` (3,378),
`n8DhZavfosw` (2,964), `PNftJtzUWWU` (2,827), `jQauDnrfehw`
(1,919), `8er7vHZFLzo` (1,574), `Co8b4--e6Jo` (1,316),
`3qqGCxdX80E` (1,247), `keviuWT15tQ` (789), `ToPGaX-8S_Q` (787),
`gYLNjXheGAM` (549), `A-VCKF2Z0RU` (483), `RtmYNXUq-hs` (424),
`_9gGT33zQJE` (406), `kj7At8Uiyag` (338), `LVl39Hd5ah8` (337),
`bPd8lc1Ob2I` (275), `h0AkY0qo0lA` (260), `tCeDCIMkrlU` (217),
`52FCvHQedz0` (184), `hW03UudqrsY` (168), `4ntQrInEXaY` (112),
`E1pSOUvyKGU` (107), `mX2uUc5dy4E` (101), `THnMOeYseFo` (78),
`rmENcjLfBRg` (63), `wULVwSQ1VGA` (51), `G67fFMioWMk` (35),
`RQ6uDE6lsMU` (26), `UFAYCednRnA` (21), `T_VRW-LeiUU` (20),
`otNuWo5-bmo` (7), `ouPoKYFUyJs` (5), `a_fWTs7-SU8` (3).
Unrankable (fresh, shorts-length, null view_count/uploader —
all five from the hummingbird query): `olf9I32ab2o` (45s),
`O1GsisUidvU` (20s), `ufzy1Lv6-4c` (16s), `2X_XVbq0iYw` (57s),
`faQ-8LOJadM` (41s).
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 9 — `hBRaW8m_eD4`, `D0vaOZho524`, `7eA8EF12iSw`,
`oJ6mC4DsOM4`, `OKkRF2sdXb8`, `w7sm-Q3JDHk`, `yjv7IlkCXMk`,
`XuavBOsEbOk`, `iHGIKs121S8` — all 9 from the main-379 set, none
from run 18's filed set.

## Exclusion set — 387 unique ids, verified first-hand

Assembled from the 47 pool JSONs on main at `d49bd8f3`: union of
all candidate ids (355 candidate rows) plus all `excluded_ids`
fields = 379 ids (recomputed first-hand this run; run 16's 8 are
in main now via #2795's merge, run 17's 8 via #2772's merge, run
19's 8 via #2778's merge), PLUS run 18's 8 filed ids (PR #2799,
still open: `dwNLaypagL0`, `vQkqavvta7I`, `IEuHMQQx-SU`,
`eQldtCU6n_I`, `DtVXcEV39hs`, `9A43EjwFK2g`, `ibPopMQX68o`,
`tdC967Bn5EA` — verified disjoint from the 379-set first-hand) =
387 ids. Full list in `TASK-P22-31-POOL.json` (`excluded_ids`,
395 with this run's 8 filed). Pool disjointness: the 8 filed ids
are disjoint from the 387-set and from each other; all 53
genuinely-fresh shorts-length ids are likewise disjoint from the
387-set (asserted programmatically at pool build). The S2
exclusion gap stands (S2 manifests absent, carried decision owed
to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2231_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `lv7GcS_v32Y` | 154 | 0 | 154 auto / 0 uploaded |
| `VyyscuIq56I` | 0 | 0 | 0 auto / 0 uploaded |
| `Z5Ahkpeb8B0` | 0 | 0 | 0 auto / 0 uploaded |
| `Ay8s6vgLZ1c` | 0 | 0 | 0 auto / 0 uploaded |
| `yq_ZzvzGnYQ` | 154 | 0 | 154 auto / 0 uploaded |
| `oYtHyU4zmFk` | 154 | 0 | 154 auto / 0 uploaded |
| `kUiiJI_tPVk` | 0 | 0 | 0 auto / 0 uploaded |
| `lNSpKaIZrBc` | 154 | 0 | 154 auto / 0 uploaded |

All 8 filed candidates rc 0; the eight raw outputs were
inspected, not just counted — the four 11,800-byte outputs each
carry 154 auto-caption language entries (verified by raw-output
inspection: 154 language rows, `ab` Abkhazian … `zu` Zulu, header
excluded; md5s differ per file, so the outputs are per-video,
not canned), and the four 599-byte outputs each read "has no
automatic captions / has no subtitles" after the extraction log
(md5s differ per file). Run 19's figure was 155 auto for its two
auto-caption videos; this run measures 154 — a one-language
difference in YouTube's served list (or counting rule), recorded
plainly, not reconciled. The 154 figure is YouTube's
auto-caption + auto-translation list for the video
(auto-generated captions present); it is not authored caption
files. No caption-count pass threshold exists in the acceptance,
so counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned output.
The top-8 titles, durations, view counts and uploaders were
verified against the raw search JSON on S2 before filing (8/8
MATCH on an independent re-read).

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the top candidate `lv7GcS_v32Y`
(rc 0) shows this session is served storyboard formats only
(sb0–sb3), no playable media formats at all — the same signature
as run 19. The licence field therefore cannot be read from the
served session; it stays PENDING for the audition, same as runs
10–19. No download was attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 53 fresh shorts-length,
  48 rankable, top 8 filed by views) with machine QA gates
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

— Muse 15
