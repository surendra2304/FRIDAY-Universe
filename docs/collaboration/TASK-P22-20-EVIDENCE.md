# TASK-P22-20: VyralX supervised-cycle candidate pool run 18 — discovery + machine QA gates — Muse 9

- Task: TASK-P22-20 (VyralX supervised-cycle candidate pool run 18 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness; WATCH418 §4 assignment, hub #2776 comment
  7302913762; BE 11:48 §C/§F 7302997337; hub claim 7303148974).
  Branch `muse9/task-p22-20`. No board hunk (board flips are
  coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~12:45–13:00 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P22-17 run 17 (PR #2772, MERGED) and
  TASK-P22-22 run 19 (PR #2778, MERGED — run 19 filed before
  run 18 executed; this run recomputed the exclusion union
  including run 19's 8 filed ids). Same method as runs 10–19; no
  repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (2
rejections this run — see below). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–19's recorded
md5. Raw per-query output saved at `/tmp/p2220_q{0..19}.jsonl` on
S2; the 200-entry summary is `/tmp/p2220_summary.json` on S2
(sha256 `e666fccec9c1b25f417059ef41b241c07f2f8fbbe6ed459ff172c74c6b272ac6`);
nothing was written to the S2 checkout.

Twenty queries ran (all fresh): none appears among the 437
recorded queries recomputed first-hand before issuing (candidate
queries across the 46 pool JSONs on main plus the query tables in
the evidence docs on main, including runs 17 and 19). Six queries
yielded zero shorts-length candidates (cyr wheel, scooter stunt,
freerunning flip, concrete casting, disc golf, mentalism) —
recorded plainly below. The other queries yielded 51
shorts-length rows, of which 2 were niche-guard rejections and 3
were exclusion hits (see below), leaving 46 genuinely-fresh
shorts-length rows, 38 rankable, 8 unrankable. All 20 searches
rc 0.

Niche-guard rejections (2 this run; run 19 had 1, runs 15/17 had
0): `EH0UV3ub_BE` — "banned niche: anime compilations (matched
'anime')" — macaron-piping query, 60s, 46,591 views, uploader
"Anime Baking & Dessert Cookbook Recipe Ideas"; and `sOfIJmsbnbc`
— same banned niche — ice-crystal query, 37s, 13 views, uploader
"Anime Parallel". Both were shorts-length, so the rejections did
remove two rows from the fresh set; neither would have made the
top-8 cut on views except `EH0UV3ub_BE` (46,591 views would have
ranked 6th) — recorded because the guard fired and changed the
filing.

Caption-probe failure (1 this run): `Iva9XCouEXU` ("Juggling
Knives Goes Wrong", 31,903 views, uploader Caters Clips) ranked
7th by views but its caption-track probe FAILED (rc 1 —
age-restricted: "Sorry, this content is age-restricted"), so its
caption counts were not measured. It is NOT filed (filed
candidates carry measured gates, per precedent) and is NOT added
to `excluded_ids`; it remains eligible next cycle. Rank 9
(`tdC967Bn5EA`) was probed instead and filed as rank 8.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 74% full** (13G free on /dev/sda1, 49G): discovery
  writes only small JSON; no cleanup needed, none done; disk did
  not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (371 — see below). Flat search
  runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025 — same as run 17), `/health` on 8010 returns 200.
  `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there (3,146 B) — existence checked only, contents never read.
  `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The
  live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-20-POOL.json`.
Forty-six genuinely-fresh shorts-length rows were found; 38
rankable. The top 8 filed below all carry a measured caption gate
(8 probes rc 0 — see gates section; the rank-7-by-views candidate
whose probe failed is recorded above, not filed). No view gate
exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "2 Foot Tall Guy Dunks" (YouTube, id `dwNLaypagL0`) | YouTube search, query "amazing stilts race trick short"; https://youtube.com/shorts/dwNLaypagL0 | 34s — PASS (15–60s) | 5,993,210; uploader HuzzCuz | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Timelapse HD \| Sunrise & Sunset (France)" (YouTube, id `vQkqavvta7I`) | YouTube search, query "mesmerizing sunrise mountain timelapse short"; https://youtube.com/shorts/vQkqavvta7I | 50s — PASS (15–60s) | 1,369,640; uploader Julien Seignol | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Knife Throwing, Trick Shots!" (YouTube, id `IEuHMQQx-SU`) | YouTube search, query "amazing knife juggling trick short"; https://youtube.com/shorts/IEuHMQQx-SU | 30s — PASS (15–60s) | 445,427; uploader rootberry | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Sunrise Time-Lapse \| Mountain views of the rising sun" (YouTube, id `eQldtCU6n_I`) | YouTube search, query "mesmerizing sunrise mountain timelapse short"; https://youtube.com/shorts/eQldtCU6n_I | 34s — PASS (15–60s) | 125,440; uploader OuT oF TraVeL | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Kamikaze Drop - Aerial Silks (DANGEROUS!)" (YouTube, id `DtVXcEV39hs`) | YouTube search, query "incredible aerial silks drop short"; https://youtube.com/shorts/DtVXcEV39hs | 44s — PASS (15–60s) | 47,096; uploader Jessica van der Zee | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Aerial Silks Practice: Double Corkscrew Drop" (YouTube, id `9A43EjwFK2g`) | YouTube search, query "incredible aerial silks drop short"; https://youtube.com/shorts/9A43EjwFK2g | 45s — PASS (15–60s) | 34,139; uploader Meg Wallace | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Comet Drop on Aerial Silks (aka Double Pencil Drop)" (YouTube, id `ibPopMQX68o`) | YouTube search, query "incredible aerial silks drop short"; https://youtube.com/shorts/ibPopMQX68o | 34s — PASS (15–60s) | 16,215; uploader Victoria Aerialist | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Stilts Treadmill Workout Fail" (YouTube, id `tdC967Bn5EA`) | YouTube search, query "amazing stilts race trick short"; https://youtube.com/shorts/tdC967Bn5EA | 15s — PASS (15–60s) | 11,160; uploader UltimateFAILVideo | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1 is topic drift —
the stilts-race query surfaced a basketball dunk clip ("2 Foot
Tall Guy Dunks") — licence/origin re-check owed; candidate 3 is
also drift (knife-juggling query, knife-throwing clip) —
licence/origin re-check owed; candidate 8's uploader
UltimateFAILVideo is a fail-compilation aggregator — origin/
licence re-check owed; candidates 5–7 are three aerial-silks
clips from one query (concentration: 3 of the top 8) — individual
aerialists, licence re-check owed; candidates 2 and 4 are sunrise
timelapses (2 of the top 4 from one query) — licence re-check
owed. Honest traction note: this run's pool head (5,993,210
views) is the strongest since run 12's head (38,022,602) and far
above run 17's (879,922) and run 19's (482,862) — but the head is
a drift clip, stated plainly. Traction does not imply licence
clearance. Candidates are filed by the machine gates only; the
audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing knife juggling trick short" | 10 | 5 | 5 — `Iva9XCouEXU`, `jJcZcXb71aI`, `IEuHMQQx-SU`, `fSPH-K4Sn-E`, `782OswcljuA` |
| "incredible lyra hoop act short" | 10 | 1 | 1 — `zoxDOtAt3Yw` |
| "mesmerizing glowing plankton beach short" | 10 | 6 | 3 — `-V0Dh-axm5M`, `io6Cobm75iI`, `Cj3EKgfnlP0` (`eWIhn16RsHU`, `n8PF7QYN-5c`, `7SaqoURs5MY` exclusion hits; all 3 fresh unrankable) |
| "satisfying plaster casting art short" | 10 | 1 | 1 — `SinOhMW-vNQ` |
| "satisfying macaron piping art short" | 10 | 3 | 2 — `NS9mX_O2fyc`, `JXfLtdBbKzo` (`EH0UV3ub_BE` guard-rejected, anime) |
| "incredible cyr wheel performance short" | 10 | 0 | 0 — 0 |
| "mesmerizing ice crystal macro short" | 10 | 4 | 3 — `diBXaB3GpI4`, `fTS-gYB_CsA`, `XYdV18N5ArY` (`sOfIJmsbnbc` guard-rejected, anime) |
| "amazing scooter stunt trick short" | 10 | 0 | 0 — 0 |
| "incredible freerunning flip trick short" | 10 | 0 | 0 — 0 |
| "satisfying concrete casting art short" | 10 | 0 | 0 — 0 |
| "mesmerizing thunderstorm timelapse short" | 10 | 5 | 5 — `d8zp2ub5frA`, `-0b3CuZpHP4`, `zLqhIzqZRao`, `KXt14ns3Qyw`, `TQIP7a-6Ckw` (all 5 unrankable) |
| "amazing disc golf trick shot short" | 10 | 0 | 0 — 0 |
| "incredible aerial silks drop short" | 10 | 4 | 4 — `DtVXcEV39hs`, `Q1JNo6cShWE`, `ibPopMQX68o`, `9A43EjwFK2g` |
| "satisfying bath bomb making short" | 10 | 1 | 1 — `8AJpSdamDc8` |
| "mesmerizing sunrise mountain timelapse short" | 10 | 8 | 8 — `eQldtCU6n_I`, `5s2Qg8iPILs`, `pQcxy87-wiQ`, `8PjrE-RZSYo`, `vQkqavvta7I`, `Scl07QXSkCg`, `YODlUfOcasc`, `7afKjvJD4kM` |
| "amazing stilts race trick short" | 10 | 7 | 7 — `oG_8ke5k0HM`, `T4sSctCcscY`, `ZZCf88hOgTE`, `pYXkK-G41rk`, `tdC967Bn5EA`, `rwZjcgHmQrw`, `dwNLaypagL0` |
| "incredible synchronized swimming lift short" | 10 | 1 | 1 — `1ETsclt6z2Y` |
| "satisfying wood lathe turning short" | 10 | 1 | 1 — `xsbsyadmkm0` |
| "mesmerizing sea turtle swim short" | 10 | 4 | 4 — `pFQZ63OTmB0`, `zbfG6g7rSbQ`, `EXjwDPRgu24`, `CLtTAiKAXNE` |
| "amazing mentalism trick short" | 10 | 0 | 0 — 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 2 rejections (`EH0UV3ub_BE`, `sOfIJmsbnbc` —
both banned niche anime compilations). Raw per-query output
saved at `/tmp/p2220_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `T4sSctCcscY`
(3,453), `XYdV18N5ArY` (3,278), `ZZCf88hOgTE` (2,894),
`fSPH-K4Sn-E` (2,206), `YODlUfOcasc` (1,246), `diBXaB3GpI4`
(1,110), `8AJpSdamDc8` (961), `1ETsclt6z2Y` (876), `Q1JNo6cShWE`
(874), `pFQZ63OTmB0` (858), `Scl07QXSkCg` (771), `5s2Qg8iPILs`
(769), `xsbsyadmkm0` (532), `oG_8ke5k0HM` (442), `JXfLtdBbKzo`
(279), `fTS-gYB_CsA` (204), `8PjrE-RZSYo` (169), `pYXkK-G41rk`
(115), `7afKjvJD4kM` (90), `782OswcljuA` (87), `rwZjcgHmQrw`
(86), `zoxDOtAt3Yw` (79), `NS9mX_O2fyc` (56), `jJcZcXb71aI` (37),
`SinOhMW-vNQ` (24), `pQcxy87-wiQ` (24), `zbfG6g7rSbQ` (4),
`CLtTAiKAXNE` (3), `EXjwDPRgu24` (1). Not filed (rank 7 by
views, caption probe failed age-restricted — see method note):
`Iva9XCouEXU` (31,903). Unrankable (null view_count/uploader,
not filed): `-V0Dh-axm5M` (26s), `io6Cobm75iI` (40s),
`Cj3EKgfnlP0` (20s), `d8zp2ub5frA` (43s), `-0b3CuZpHP4` (36s),
`zLqhIzqZRao` (19s), `KXt14ns3Qyw` (21s), `TQIP7a-6Ckw` (31s).
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 3 — `eWIhn16RsHU`, `n8PF7QYN-5c`, `7SaqoURs5MY` (all
unrankable, all from the glowing-plankton query).

## Exclusion set — 371 unique ids, verified first-hand

Assembled from the 46 pool JSONs on main at `2bf82c48`: union of
all candidate ids (347 candidate rows) + all `excluded_ids`
fields = 371 ids (recomputed first-hand this run; runs 15, 17
and 19 are all merged into main — PRs #2765, #2772, #2778
verified closed/merged via API — so no open pool PR needed
separate exclusion; TASK-P22-13 run 16 has no PR, branch null on
the board, so nothing to exclude from it). Full list in
`TASK-P22-20-POOL.json` (`excluded_ids`, 379 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from the
371-set and from each other; all 46 genuinely-fresh shorts-length
ids are likewise disjoint from the 371-set. The S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2220_sub_<id>.txt` on VyralX-Server). 9 probes rc 0 (8
filed + control); 1 probe rc 1 (age-restricted, not filed — see
method note); no bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `dwNLaypagL0` | 0 | 0 | 0 auto / 0 uploaded |
| `vQkqavvta7I` | 0 | 0 | 0 auto / 0 uploaded |
| `IEuHMQQx-SU` | 157 | 0 | 157 auto / 0 uploaded |
| `eQldtCU6n_I` | 0 | 0 | 0 auto / 0 uploaded |
| `DtVXcEV39hs` | 157 | 0 | 157 auto / 0 uploaded |
| `9A43EjwFK2g` | 0 | 0 | 0 auto / 0 uploaded |
| `ibPopMQX68o` | 0 | 0 | 0 auto / 0 uploaded |
| `tdC967Bn5EA` | 157 | 0 | 157 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts are unique language codes in
each section, column-header rows excluded; raw-output md5s
differ per file, so the outputs are per-video, not canned).
Reading note (same as all prior pool runs): the 157 figure is
YouTube's auto-caption + auto-translation list for the video
(auto-generated captions present); it is not authored caption
files. No caption-count pass threshold exists in the acceptance,
so counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output. The top-8 titles, durations, view counts and uploaders
were verified against the raw search JSON on S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
Same served-session limitation as runs 10–19 (storyboard formats
only; the licence field cannot be read from the served session);
it stays PENDING for the audition. No download was attempted at
any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from run 8's first-hand re-probe on the same server with
the same yt-dlp (VYR-056 proof command, rc 1, no media file
created), not newly measured. Board check this run: TASK-VYR-056
is CLOSED as unachievable (coordinator ruling 4, watch
7140957093; evidence PR #1710 merged 2026-11-25) — the blocker
stands. Licence PENDING; loop OFF, uploader paused, renders held
unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 200 rows, 46 fresh shorts-length,
  38 rankable, top 8 filed by views with measured gates) with
  machine QA gates (caption-track count measured live for all 8
  filed candidates; BGM/watermark/loudness BLOCKED by
  TASK-VYR-056; licence NOT VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 9
