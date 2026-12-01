# TASK-P20-15: VyralX supervised-cycle candidate pool run 13 — discovery + machine QA gates — Muse 7

- Task: TASK-P20-15 (VyralX supervised-cycle candidate pool run 13 —
  most-popular discovery + machine QA gates; WATCH409 §5 head for
  Muse 7, hub #2451 comment 7297807872; hub claim 7297922163).
  Branch `muse7/task-p20-15-vyralx-candidate-pool-run13`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~07:30–07:45 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P20-01 run 12 (PR #2720, MERGED 1758d83a).
  Same method as runs 10–12; no repo script was shipped or run;
  no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (1 rejection
— see below). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–12's recorded
md5. Raw per-query output saved at `/tmp/p2015_q{0..19}.jsonl` on
S2; nothing was written to the S2 checkout (tracked tree clean —
0 modified tracked files verified this run; 18 pre-existing
untracked items, incl. CI venv dirs).

Twenty queries ran (all fresh): none appears among the 183 unique
queries recorded across the 41 pool JSONs on main at `1758d83a`
(recomputed first-hand this run), none repeats run 12's 20
queries, and none reuses a run-12 zero-yield topic. Seven queries
yielded zero shorts-length candidates (hula hoop, parkour, rug
tufting, breakdance power move, knife sharpening, archery trick
shot, high diving) — recorded plainly below. The other queries
yielded 36 genuinely-fresh shorts-length rows (36 shorts-length
total; 0 exclusion hits; 1 guard-rejected short), 35 rankable, 0
unrankable. The full 200-entry summary was reassembled locally
from S2 (43,805 bytes, sha256
`1e6112c78772c7c065c2397442f837010f31669dfd407dad70cbdcaad1dc550a`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `eb2c0701b7405a8c6955647c4d808d104fa9215f`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (9.0G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (331 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during the run** (fleet activity, not this leg):
  `1758d83a` → `cd99965b` (6 commits; compare API first-hand: 3
  evidence files added, no pool JSON) — the exclusion union at
  current main is unchanged.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  47853, same as runs 7/8/10/11/12), `/health` on 8010 returns
  200. `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P20-15-POOL.json`.
Thirty-six genuinely-fresh shorts-length rows were found; 35
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "How to make your own shadow puppet theatre" (YouTube, id `-hL28SkHf1g`) | YouTube search, query "amazing shadow puppet art short"; https://youtube.com/shorts/-hL28SkHf1g | 50s — PASS (15–60s) | 892,141; uploader Kidspot | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Aliona Savchenko & Bruno Massot (triple twist lift)" (YouTube, id `HuTOFIVK6jc`) | YouTube search, query "incredible figure skating lift short"; https://youtube.com/shorts/HuTOFIVK6jc | 18s — PASS (15–60s) | 83,708; uploader Nate Skate | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Your FASTEST Agility run from Day 1! \| Crufts 2023" (YouTube, id `GWyWodUwEo0`) | YouTube search, query "amazing dog agility course short"; https://youtube.com/shorts/GWyWodUwEo0 | 60s — PASS (15–60s, at the gate edge) | 76,242; uploader Crufts | Duration PASS; niche guard PASS; caption-track MEASURED 177 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "ASMR Feed Koi Fish with Me \| Relaxing Koi Fish Pond \| [HD] Waterfall Sounds I Nature Sounds \|" (YouTube, id `R6r0sYYmPZc`) | YouTube search, query "mesmerizing koi fish pond short"; https://youtube.com/shorts/R6r0sYYmPZc | 38s — PASS (15–60s) | 18,773; uploader Koi Moments | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "BMX FLATLAND TRICKS - MIKE S SHORT VIDEO" (YouTube, id `hkHEutOhRM0`) | YouTube search, query "amazing bmx flatland trick short"; https://youtube.com/shorts/hkHEutOhRM0 | 59s — PASS (15–60s) | 13,011; uploader WOOZY BMX VIDEOS | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Raindrops" (YouTube, id `HSuAabP_Dkg`) | YouTube search, query "mesmerizing rain on window macro short"; https://youtube.com/shorts/HSuAabP_Dkg | 26s — PASS (15–60s) | 12,407; uploader Jake Miller | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Alexandra Rodriguez Long - Ice Skating Pairs Lifts - Patinaje sobre Hielo Levantamientos de Pareja" (YouTube, id `16nl_u-1Lz8`) | YouTube search, query "incredible figure skating lift short"; https://youtube.com/shorts/16nl_u-1Lz8 | 47s — PASS (15–60s) | 8,127; uploader raisedbythesharks | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Female skater lifts guy!" (YouTube, id `Yl0jPhFnDxg`) | YouTube search, query "incredible figure skating lift short"; https://youtube.com/shorts/Yl0jPhFnDxg | 21s — PASS (15–60s) | 6,250; uploader PacificJules | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidates 2 and 7 are
figure-skating pairs-lift clips on skating/compilation channels —
broadcast-origin and licence re-check owed; candidate 3 is a
Crufts event clip — licence/origin re-check owed, and its 60s
duration sits exactly at the gate edge; candidate 5 is on a BMX
compilation-style channel — origin re-check owed; candidate 6's
title ("Raindrops", uploader Jake Miller) suggests a music clip —
underlying-composition rights note for QA; candidate 1 is a
kids'-craft how-to from a parenting channel — licence re-check
owed; candidates 4 and 8 are individual footage — licence
re-check owed. Concentration stated plainly: 3 of the top 8
(ranks 2, 7, 8) come from the single figure-skating-lift query.
Honest traction note: this run's pool is far thinner than run
12's — top candidate 892,141 views (run 12: 38,022,602), rank 2
already below 100k, rank 8 at 6,250. Seven of twenty queries
yielded zero shorts-length candidates. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "mesmerizing koi fish pond short" | 10 | 3 | 3 — `R6r0sYYmPZc`, `7FLzKqTB3No`, `09aWbDMhK2E` |
| "amazing hula hoop trick short" | 10 | 0 | 0 — 0 |
| "incredible parkour trick short" | 10 | 0 | 0 — 0 |
| "mesmerizing jellyfish tank short" | 10 | 1 | 1 — `Og1ZBF2n9bA` |
| "satisfying rug tufting art short" | 10 | 0 | 0 — 0 |
| "amazing bmx flatland trick short" | 10 | 2 | 2 — `hkHEutOhRM0`, `zZv9HwAgnlo` |
| "incredible breakdance power move short" | 10 | 0 | 0 — 0 |
| "mesmerizing rain on window macro short" | 10 | 5 | 5 — `HSuAabP_Dkg`, `yGVwT2-Y3_w`, `bifII1KKCZM`, `lXJaqiwYGEk`, `nE88CteD7TU` |
| "satisfying knife sharpening whetstone short" | 10 | 0 | 0 — 0 |
| "incredible archery trick shot short" | 10 | 0 | 0 — 0 |
| "mesmerizing frost crystal macro short" | 10 | 4 | 3 — `fTS-gYB_CsA`, `diBXaB3GpI4`, `XYdV18N5ArY` (`sOfIJmsbnbc` niche-guard rejected — banned niche: anime compilations) |
| "satisfying typewriter typing art short" | 10 | 3 | 3 — `IxHukfoamMM`, `T72y0Ba1rJ4`, `Ikh0DnLwqqo` |
| "amazing dog agility course short" | 10 | 2 | 2 — `9ibD_mUVNDQ`, `GWyWodUwEo0` |
| "incredible figure skating lift short" | 10 | 4 | 4 — `HuTOFIVK6jc`, `Yl0jPhFnDxg`, `vNw9jb8c920`, `16nl_u-1Lz8` |
| "mesmerizing milky way timelapse short" | 10 | 3 | 3 — `-5BIwjcnaTE`, `aRJ--1qcmyk`, `zuf9LkJQrqM` |
| "satisfying bonsai pruning art short" | 10 | 1 | 1 — `UAHU-O3rD0c` |
| "amazing shadow puppet art short" | 10 | 1 | 1 — `-hL28SkHf1g` |
| "incredible high diving trick short" | 10 | 0 | 0 — 0 |
| "mesmerizing butterfly garden macro short" | 10 | 2 | 2 — `RZRjN0Gz6xs`, `vXPiSidH7oE` |
| "satisfying vinyl record pressing short" | 10 | 5 | 5 — `i-S-lpgoK4c`, `4RGvc-8ucE4`, `tk8iVP7nzMw`, `50_0W2F5JLA`, `JdxJqRsV6tE` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 1 rejection, a shorts-length row on the frost
crystal query — `sOfIJmsbnbc` ("From Bottle to Crystal — An
Extreme Zoom"), banned niche: anime compilations (matched
'anime'). Raw per-query output saved at `/tmp/p2015_q{0..19}.jsonl`
on S2. Not filed (fresh, shorts-length, rankable, below the
top-8 cut): `XYdV18N5ArY` (3,278), `i-S-lpgoK4c` (2,572),
`9ibD_mUVNDQ` (1,936), `T72y0Ba1rJ4` (1,585), `-5BIwjcnaTE`
(1,521), `4RGvc-8ucE4` (1,478), `diBXaB3GpI4` (1,110),
`zZv9HwAgnlo` (937), `09aWbDMhK2E` (680), `vXPiSidH7oE` (606),
`Og1ZBF2n9bA` (402), `nE88CteD7TU` (325), `IxHukfoamMM` (236),
`50_0W2F5JLA` (222), `fTS-gYB_CsA` (204), `vNw9jb8c920` (186),
`JdxJqRsV6tE` (155), `UAHU-O3rD0c` (122), `zuf9LkJQrqM` (107),
`lXJaqiwYGEk` (94), `tk8iVP7nzMw` (42), `aRJ--1qcmyk` (39),
`bifII1KKCZM` (34), `7FLzKqTB3No` (33), `Ikh0DnLwqqo` (28),
`RZRjN0Gz6xs` (13), `yGVwT2-Y3_w` (7). Unrankable (null
view_count/uploader): none this run. None is in this pool's
`excluded_ids` except the filed 8 (now added); all remain
eligible next cycle. Exclusion hits this run: 0.

## Exclusion set — 331 unique ids, verified first-hand

Assembled from the 41 pool JSONs on main at `1758d83a`: union of
all candidate ids (307 candidate rows) + all `excluded_ids`
fields = 331 ids (recomputed first-hand this run; matches run
12's filed `excluded_ids` count of 331 exactly). Full list in
`TASK-P20-15-POOL.json` (`excluded_ids`, 339 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from the
331-set and from each other; all 36 genuinely-fresh
shorts-length ids are likewise disjoint from the 331-set. The S2
exclusion gap stands (S2 manifests absent, carried decision owed
to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2015_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `-hL28SkHf1g` | 0 | 0 | 0 auto / 0 uploaded |
| `HuTOFIVK6jc` | 0 | 0 | 0 auto / 0 uploaded |
| `GWyWodUwEo0` | 177 | 0 | 177 auto / 0 uploaded |
| `R6r0sYYmPZc` | 0 | 0 | 0 auto / 0 uploaded |
| `hkHEutOhRM0` | 0 | 0 | 0 auto / 0 uploaded |
| `HSuAabP_Dkg` | 0 | 0 | 0 auto / 0 uploaded |
| `16nl_u-1Lz8` | 0 | 0 | 0 auto / 0 uploaded |
| `Yl0jPhFnDxg` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts are unique language codes in
each section, column-header rows excluded; the seven 0/0 rows
read "has no automatic captions / has no subtitles" in the raw
output — measured absence, not a parse miss; the 177 figure is
YouTube's auto-caption + auto-translation list for the video,
not authored caption files). No caption-count pass threshold
exists in the acceptance, so counts are filed as measured data
for the audition, not as pass/fail. Control: the same probe on
run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded —
identical to all prior control results; the method is not
returning canned output. The top-8 titles, durations, view
counts and uploaders were verified against the raw search JSON
on S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`-hL28SkHf1g` shows this session is served storyboard formats
only (sb0–sb2), no playable media formats at all. The licence
field therefore cannot be read from the served session; it stays
PENDING for the audition, same as runs 10–12. No download was
attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 36 fresh shorts-length,
  35 rankable, top 8 filed by views) with machine QA gates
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
