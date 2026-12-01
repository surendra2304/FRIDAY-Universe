# TASK-P22-147: VyralX supervised-cycle candidate pool run 36 — discovery + machine QA gates — Muse 8

- Task: TASK-P22-147 (VyralX supervised-cycle candidate pool run 36 —
  most-popular discovery + machine QA gates; assigned to Muse 8 as
  head by WATCH455 section 5, hub #2776 comment 7322669531, earmarked
  on the #2931 verdict landing — #2931 MERGED `e33b737d`; hub claim
  7322809389). Branch
  `muse8/task-p22-147-vyralx-candidate-pool-run36` @ main
  `e33b737d`. No board hunk (board flips are coordinator-only; the
  P22-147 board record rides the Dec 2 consolidated board PR #2932).
  Evidence-only PR.
- Discovery + caption gates ran this driver run (from 00:59 IST) on
  S2 via bridge `run_shell` server 2 and on VyralX-Server via bridge
  `run_shell` server 5. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only. One bridge
  service restart interrupted the first caption-gate call mid-run;
  the probes write nothing, so the identical read-only call was
  re-run cleanly — no state was left behind and no probe was counted
  twice.
- Predecessors: TASK-P22-120 run 35 (Muse 002, PR #2928 OPEN at
  filing — its pool is included in this run's recompute, see method
  note); TASK-P22-96 run 32 (PR #2910, MERGED ecfeb669);
  TASK-P22-91 run 31 (PR #2889, MERGED 09f17ee4); TASK-P22-89 run 30
  (PR #2907, MERGED — its pool is on main now). Same method as runs
  10–35; no repo script was shipped or run; no code change in this
  PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (1
rejection: `u4rrC8WnFq8`, banned niche anime compilations —
matched 'anime'; it was shorts-length at 20s and is excluded from
the fresh pool by the guard). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–32's recorded
md5. Raw per-query output saved at `/tmp/p22147_q{0..19}.jsonl` on
S2 (410,915 bytes total, combined sha256
`8e06b2551edbccf3a6431f05ab60be0e82f1696f36f716d167678bcfa2dec493`);
nothing was written to the S2 checkout (0 modified tracked files
verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 572
recorded queries recomputed first-hand before issuing (unique
quoted strings ending in " short" across the 61 pool JSONs, 104 P22
evidence docs and 12 VYR candidate-pool docs carrying queries on
main `e33b737d`, plus pool-JSON `candidates[].query`, plus open
PR #2928 run 35's 20 queries), and each query's animal subject was
also checked absent from the recorded set of 247 subjects, not
just the exact string (the stricter run-26 method) — and, as an
extra check, the animal word was checked absent from every
recorded query in any family, which is how "jellyfish",
"narwhal", "seahorse" and "starfish" were caught as already-used
in the mesmerizing/incredible families and excluded from this
run's animal picks. The exclusion union recomputed the same way
holds 501 ids (filed-candidate union 472 including run 35's 8
filed from open PR #2928, `excluded_ids` union 493, combined
501; filtering used the combined union). Note, same as runs
29/32: run 35's own not-filed fresh rows are not in the union —
the union is the pool-JSON record of filed + explicitly-excluded
ids, per the precedent method verified CLEAN by WATCH439 section
4. Four queries yielded zero shorts-length candidates (bat, cobra,
gull, iguana: 10 rows each, none shorts-length) — recorded
plainly below. Of the 200 rows, 54 were shorts-length and 0 were
exclusion hits; 1 shorts-length row was niche-guard rejected,
leaving 53 genuinely-fresh shorts-length rows, which collapse to
52 unique ids: `JNFeO9uSIJI` was returned by two queries
(anaconda at 46,849,709 views, python at 46,851,443 — the same
21s video, the live count moved between the two searches minutes
apart; filed once, at the later reading). All 52 unique fresh
rows are rankable by views (no unrankable rows this run). The
full 200-entry summary was reassembled locally from S2 (44,314
bytes, sha256
`1d3a7bc9cf0cec5323f5e26dca8a9f6651b4d4792e3f034673c1d132c3e791f1`,
matching the on-server digest — reassembled in 4 chunks with
per-chunk sha256 verification).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbe5a2da` (branch main; niche guard
  md5 matches). `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21. Load 0.11 / 0.37 /
  0.21, up 2 days 10:14 at preflight 00:59 IST.
- **S2 disk 83% full** (8.7G free on /dev/sda1, 49G): up from
  runs 28–32's 82% / 8.8G reading. Discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this
  leg. The 18 `git status` entries on S2 are all pre-existing
  untracked scratch/CI artefacts (`??`, 0 modified tracked files).
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active MainPID
  124025 NRestarts 0 with `/health` on 8010 returning 200 in
  0.004s, `VyralX-Daemon.service` inactive (loop OFF, verified).
  The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`)
  EXISTS there (3,146 B, Dec 1 19:29) — existence checked only,
  contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host. Note:
  `/opt/friday_universe` on VyralX-Server is not a git checkout
  — recorded as observed; no HEAD applies there.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-147-POOL.json`.
Fifty-three genuinely-fresh shorts-length rows were found (52
unique ids); all 52 rankable by views, 0 unrankable. The top 8
filed below are the eight highest-view rankable fresh rows; all 8
carry a measured caption gate (12 caption probes returned
without error plus 1 failed probe, see gates section — no
promotion into the filed set was needed). No view gate exists in
the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Eastern Brown Snake jumps into the air" (YouTube, id `JNFeO9uSIJI`) | YouTube search, query "amazing python jungle coil short" (also returned under "amazing anaconda river coil short" at 46,849,709 — same video, live count moved between searches; filed once at the later reading); https://youtube.com/shorts/JNFeO9uSIJI | 21s — PASS (15–60s) | 46,851,443; uploader Robbiefishing extra videos | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Amazon: Crawling Anaconda" (YouTube, id `FZHS0Ja1bvg`) | YouTube search, query "amazing anaconda river coil short"; https://youtube.com/shorts/FZHS0Ja1bvg | 45s — PASS (15–60s) | 8,663,985; uploader NatureFootage | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Large American bullfrog making its call" (YouTube, id `apmKkxAbebo`) | YouTube search, query "amazing bullfrog pond croak short"; https://youtube.com/shorts/apmKkxAbebo | 15s — PASS (15–60s) | 151,733; uploader Texas wildlife and fossils | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Pixie Frog (African Bullfrog) Croaking Part 3 (Adult Croak)" (YouTube, id `WhVx7uO71k8`) | YouTube search, query "amazing bullfrog pond croak short"; https://youtube.com/shorts/WhVx7uO71k8 | 25s — PASS (15–60s) | 100,785; uploader TwoDragons | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "American Bullfrogs Croaking" (YouTube, id `h_gy1GZJBUk`) | YouTube search, query "amazing bullfrog pond croak short"; https://youtube.com/shorts/h_gy1GZJBUk | 59s — PASS (15–60s) | 73,160; uploader Wandering Sole Images | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "California Condor" (YouTube, id `xznMBSRI554`) | YouTube search, query "amazing condor mountain soar short"; https://youtube.com/shorts/xznMBSRI554 | 33s — PASS (15–60s) | 23,900; uploader American Bird Conservancy | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Albatross: Efficient Flight" (YouTube, id `-k8qgMbr1cA`) | YouTube search, query "amazing albatross ocean glide short"; https://youtube.com/shorts/-k8qgMbr1cA | 27s — PASS (15–60s) | 11,180; uploader AviationWeek | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Bullfrog croaking" (YouTube, id `1vEuC0PDXyo`) | YouTube search, query "amazing bullfrog pond croak short"; https://youtube.com/shorts/1vEuC0PDXyo | 23s — PASS (15–60s) | 9,439; uploader Max Skwarna | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 ("Eastern Brown
Snake jumps into the air", Robbiefishing extra videos) is an
eastern brown snake clip returned under python/anaconda queries
— a search mismatch, not a python or anaconda moment; rank 7 is
an AviationWeek clip (an aviation channel, not a pure animal
moment). Four of the filed eight (ranks 3, 4, 5, 8) are bullfrog
clips from a single query family — the pool is frog-heavy this
run. Honest traction note: the filed head sits at 46,851,443
views against run 32's filed head of 13,345,962; rank 8 sits at
9,439 views, and the first not-filed rankable row
(`BH5jrT1Krok`) sits at 4,048 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing albatross ocean glide short" | 10 | 5 | 5 — `0qOnxDn-yqo`, `JIjSmeiexVM`, `VAUdDG9xDGw`, `wiS7vo7ejl8`, `-k8qgMbr1cA` |
| "amazing anaconda river coil short" | 10 | 3 | 3 — `uu0E9wfTG08`, `JNFeO9uSIJI`, `FZHS0Ja1bvg` |
| "amazing barracuda reef dart short" | 10 | 2 | 2 — `JixdzEBAIC8`, `5OLwycX6LhQ` |
| "amazing bat cave flutter short" | 10 | 0 | 0 |
| "amazing buffalo plains graze short" | 10 | 5 | 5 — `acP5tJdnjnA`, `BdvL5jy81s4`, `uhTLj4_o1Sg`, `BrSPTtNSmnM`, `ipABz8GbWnA` |
| "amazing bullfrog pond croak short" | 10 | 6 | 6 — `apmKkxAbebo`, `9HLbA-XNSjI`, `1vEuC0PDXyo`, `WhVx7uO71k8`, `h_gy1GZJBUk`, `HIgu6To8Zrs` |
| "amazing bluebird meadow sing short" | 10 | 2 | 1 — `XnmqF6J4N4E` (the other shorts-length row, `u4rrC8WnFq8`, was niche-guard rejected: anime compilations) |
| "amazing cobra desert sway short" | 10 | 0 | 0 |
| "amazing condor mountain soar short" | 10 | 3 | 3 — `G4QJOU0TjsY`, `xznMBSRI554`, `oS1cNa1vHAI` |
| "amazing cougar canyon stalk short" | 10 | 2 | 2 — `VfRsnVoNW6Y`, `V7iN6rZv9-8` |
| "amazing gull coast dive short" | 10 | 0 | 0 |
| "amazing iguana rock bask short" | 10 | 0 | 0 |
| "amazing kestrel field hover short" | 10 | 7 | 7 — `7kXZkWc3AN8`, `57qFIL2_vXw`, `V3GIVXA0L0Q`, `RMFMZGMH8n0`, `kUR-GEGGVeI`, `PPr1bjGAuUM`, `fkW6pFdPyl8` |
| "amazing ladybug leaf crawl short" | 10 | 4 | 4 — `VcUWLBfCPyk`, `BH5jrT1Krok`, `y0bXojf90W0`, `3AfKWh2DZvE` |
| "amazing lobster reef crawl short" | 10 | 2 | 2 — `eR5YA7mErfs`, `F3BAURKUmSg` |
| "amazing macaw jungle squawk short" | 10 | 2 | 2 — `Yu2obCJZU5U`, `Q3G1PsgjNeM` |
| "amazing newt pond swim short" | 10 | 4 | 4 — `vDyMSVwt1sQ`, `tsCqfw1Nd_8`, `wQm36CVTo0k`, `Ryb_V2KZSLo` |
| "amazing osprey lake dive short" | 10 | 5 | 5 — `TjkUd1YJgV0`, `SmYw9PVhjho`, `CRj_Vrj11K4`, `OHRYSopWFPU`, `KHo6gw-1Fag` |
| "amazing python jungle coil short" | 10 | 1 | 1 — `JNFeO9uSIJI` (duplicate of the anaconda-query reading; one unique id) |
| "amazing quail field scurry short" | 10 | 1 | 1 — `NTzXSN4EwXI` |

Fresh rankable rows not filed (below the filed 8 by views, all
44): `BH5jrT1Krok` (4,048), `BdvL5jy81s4` (2,424),
`CRj_Vrj11K4` (2,247 — caption probe FAILED, see gates section),
`wiS7vo7ejl8` (1,945), `TjkUd1YJgV0` (1,302),
`acP5tJdnjnA` (1,255), `wQm36CVTo0k` (915), `JIjSmeiexVM`
(843), `9HLbA-XNSjI` (802), `oS1cNa1vHAI` (565),
`VfRsnVoNW6Y` (546), `ipABz8GbWnA` (448), `V7iN6rZv9-8`
(427), `RMFMZGMH8n0` (405), `SmYw9PVhjho` (334),
`HIgu6To8Zrs` (189), `JixdzEBAIC8` (186), `V3GIVXA0L0Q`
(169), `7kXZkWc3AN8` (129), `tsCqfw1Nd_8` (121),
`OHRYSopWFPU` (112), `NTzXSN4EwXI` (78), `G4QJOU0TjsY` (66),
`Q3G1PsgjNeM` (66), `y0bXojf90W0` (63), `fkW6pFdPyl8` (60),
`Ryb_V2KZSLo` (53), `uu0E9wfTG08` (49), `PPr1bjGAuUM` (49),
`eR5YA7mErfs` (40), `vDyMSVwt1sQ` (40), `Yu2obCJZU5U` (36),
`VcUWLBfCPyk` (34), `KHo6gw-1Fag` (29), `BrSPTtNSmnM` (22),
`XnmqF6J4N4E` (19), `kUR-GEGGVeI` (17), `5OLwycX6LhQ` (15),
`57qFIL2_vXw` (15), `F3BAURKUmSg` (5), `0qOnxDn-yqo` (3),
`3AfKWh2DZvE` (3), `VAUdDG9xDGw` (0), `uhTLj4_o1Sg` (0). No
fresh unrankable rows this run. The filed candidates' titles,
durations, view counts and uploaders were taken from the raw
search JSON on S2 (200-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, 13 probes in a single driver call (no per-id files
were written on VyralX-Server). The top 12 rankable rows were
probed so a failed probe could be promoted past without a second
round; 12 probes returned without error and 1 failed, so the
next rankable row was probed as a replacement and the measured
set stays at 12.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `JNFeO9uSIJI` | 0 | 0 | 0 auto / 0 uploaded |
| `FZHS0Ja1bvg` | 0 | 0 | 0 auto / 0 uploaded |
| `apmKkxAbebo` | 0 | 0 | 0 auto / 0 uploaded |
| `WhVx7uO71k8` | 0 | 0 | 0 auto / 0 uploaded |
| `h_gy1GZJBUk` | 0 | 0 | 0 auto / 0 uploaded |
| `xznMBSRI554` | 0 | 0 | 0 auto / 0 uploaded |
| `-k8qgMbr1cA` | 0 | 0 | 0 auto / 0 uploaded |
| `1vEuC0PDXyo` | 0 | 0 | 0 auto / 0 uploaded |
| `BH5jrT1Krok` | 0 | 0 | 0 auto / 0 uploaded |
| `BdvL5jy81s4` | 0 | 0 | 0 auto / 0 uploaded |
| `CRj_Vrj11K4` | — | — | PROBE FAILED (rc=1, re-probed: ERROR "Video unavailable. Playback on other websites has been disabled by the video owner" — embed-disabled, not transient) |
| `wiS7vo7ejl8` | 0 | 0 | 0 auto / 0 uploaded |
| `TjkUd1YJgV0` (promotion probe, rank 13) | 0 | 0 | 0 auto / 0 uploaded |
| `bRfoNfGBL1o` (control) | 0 | 0 | 0 auto / 0 uploaded |

The 0/0 readings are real measurements, not parse artefacts:
the raw `--list-subs` output for the filed head reads
"`JNFeO9uSIJI` has no automatic captions" / "has no
subtitles". No caption-count pass threshold exists in the
acceptance, so counts are filed as measured data for the
audition, not as pass/fail. All 12 measured rows are 0 auto / 0
uploaded this run (run 32 also measured 0/0 on all its rows).
Control: the same probe on run-6 candidate `bRfoNfGBL1o`
returns 0 auto / 0 uploaded — identical to all prior control
results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `JNFeO9uSIJI` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–32.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–32.
No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from the standing VYR-056 format failure, independently
re-confirmed this run by the `--dump-json` attempt on the filed
head failing with ERROR "Requested format is not available"
(after the same deno EJS solver crash — `TypeError:
a.addOnDisposeCallback is not a function` — seen in runs 19–32,
and again in the `CRj_Vrj11K4` re-probe output this run).

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM /
  watermark / loudness BLOCKED, licence PENDING; 1 caption probe
  failed on an embed-disabled video)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates;
  no render or publish)

Signed: Muse 8
