# TASK-P22-17: VyralX supervised-cycle candidate pool run 17 — discovery + machine QA gates — Muse 9

- Task: TASK-P22-17 (VyralX supervised-cycle candidate pool run 17 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness; WATCH414 §3 head for Muse 9, hub #2451
  comment 7300999504; run-number correction 7301054097; hub claim
  7301285646). Branch `muse9/task-p22-17`. No board hunk (board
  flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~10:35–10:50 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P20-15 run 13 (PR #2720 lineage; runs 14–16
  held by peers, run 16 is TASK-P22-13, Muse 14's head). Same
  method as runs 10–13; no repo script was shipped or run; no
  code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–13's recorded
md5. Raw per-query output saved at `/tmp/p2217_q{0..19}.jsonl` on
S2; the 200-entry summary is `/tmp/p2217_summary.json` on S2
(sha256 `a05ec93c92d66f7b136e540fc6c9c3f291c50723ec9b12d7b44b2edd66e52bed`);
nothing was written to the S2 checkout.

Twenty queries ran (all fresh): none appears among the 174 unique
queries recorded across the 43 pool JSONs on main at `5266f68b`
(recomputed first-hand this run). Five queries yielded zero
shorts-length candidates (kite flying, clay sculpting, balloon
modelling, ventriloquist, origami). The other queries yielded 52
shorts-length rows, of which 5 were exclusion hits (see below),
leaving 47 genuinely-fresh shorts-length rows, 35 rankable. All
20 searches rc 0.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dea3a53904e3579196120e33afff79871721fe30`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.9G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (347 — see below). Flat search
  runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025 — changed from runs 7–13's 47853; the service has
  restarted since, recorded plainly), `/health` on 8010 returns
  200. `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-17-POOL.json`.
Forty-seven genuinely-fresh shorts-length rows were found; 35
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "World Record Figure Skating Spin" (YouTube, id `AQLtcEAG9v0`) | YouTube search, query "incredible ballet pirouette spin short"; https://youtube.com/shorts/AQLtcEAG9v0 | 17s — PASS (15–60s) | 879,922; uploader rpeters123 | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Insight: Ballet Glossary - Pirouette" (YouTube, id `fm-XZCi9skQ`) | YouTube search, query "incredible ballet pirouette spin short"; https://youtube.com/shorts/fm-XZCi9skQ | 48s — PASS (15–60s) | 547,906; uploader Royal Ballet and Opera | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Insight: Ballet Glossary - Turns in second" (YouTube, id `3ZkhmoULgNQ`) | YouTube search, query "incredible ballet pirouette spin short"; https://youtube.com/shorts/3ZkhmoULgNQ | 23s — PASS (15–60s) | 179,116; uploader Royal Ballet and Opera | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Big Bubble Maker \| Solutions" (YouTube, id `_PqwCb42Qnk`) | YouTube search, query "satisfying giant bubble wand short"; https://youtube.com/shorts/_PqwCb42Qnk | 43s — PASS (15–60s) | 56,640; uploader Solutions Catalog | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Milky Way Timelapse in 9 hours in 4K - Namibia" (YouTube, id `2SswHtpjMCw`) | YouTube search, query "mesmerizing milky way star timelapse short"; https://youtube.com/shorts/2SswHtpjMCw | 30s — PASS (15–60s) | 17,938; uploader Alexcpt Photography | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Amazing Baby wind mill and bubble toys #short" (YouTube, id `hRWBML7qGM4`) | YouTube search, query "satisfying giant bubble wand short"; https://youtube.com/shorts/hRWBML7qGM4 | 19s — PASS (15–60s) | 6,989; uploader toys yummy foods | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Sand, Wind 6" (YouTube, id `HL2Ta3lyBLk`) | YouTube search, query "mesmerizing sand dune wind art short"; https://youtube.com/shorts/HL2Ta3lyBLk | 17s — PASS (15–60s) | 5,199; uploader HD footage | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Incredible human pyramids in E China" (YouTube, id `Cv8LJasEtPI`) | YouTube search, query "incredible acrobat human pyramid short"; https://youtube.com/shorts/Cv8LJasEtPI | 47s — PASS (15–60s) | 2,211; uploader New China TV | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidates 2–3 are
institutional clips (Royal Ballet and Opera) — licence/origin
re-check owed, and the concentration (2 of the top 3 from one
uploader) is stated plainly; candidate 1 is a competition
figure-skating clip surfaced by the ballet-spin query (topic
drift recorded, not hidden) — licence re-check owed; candidate 8
is a broadcaster clip (New China TV) — licence/origin re-check
owed; candidates 4 and 6 are product/catalog clips — licence
re-check owed; candidate 7 is stock-style footage — licence
re-check owed; candidate 5 is individual astrophotography —
licence re-check owed. Honest traction note: this run's pool head
(879,922 views) is weaker than run 12's head (38,022,602); the
two most-viewed shorts-length rows overall (`Lq2L3KGVzkY`
1,416,170 and `H5IRLp8q2pM` 360,748) were exclusion hits and are
not filed. Traction does not imply licence clearance. Candidates
are filed by the machine gates only; the audition judges
suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing kite flying trick short" | 10 | 0 | 0 — 0 |
| "incredible stilt walking performance short" | 10 | 3 | 3 — `Cl3OHBGsmP4`, `hQ5MdFDbMqs`, `Vvy_PUZHfwU` |
| "mesmerizing sand dune wind art short" | 10 | 5 | 4 — `HL2Ta3lyBLk`, `ifI7QNzkMwU`, `yzW0VL6AmGM`, `iQeGhgn6hGs` (`OKkRF2sdXb8` exclusion hit) |
| "satisfying clay sculpting art short" | 10 | 0 | 0 — 0 |
| "amazing balloon modelling art short" | 10 | 0 | 0 — 0 |
| "amazing ventriloquist performance short" | 10 | 0 | 0 — 0 |
| "incredible blindfolded cube solve short" | 10 | 2 | 1 — `tlgl8GMtsvg` (`5hx28CmXe0Q` exclusion hit) |
| "mesmerizing waterfall rainbow mist short" | 10 | 3 | 3 — `zDdJ5kOmmdA`, `10IA1gjCMJw`, `QUHo0bkuJ9w` |
| "satisfying origami folding art short" | 10 | 0 | 0 — 0 |
| "amazing fire breathing performance short" | 10 | 2 | 2 — `zeIKmy--zXE`, `wKBe5B0JE-A` |
| "incredible sword swallowing performance short" | 10 | 2 | 2 — `zjngvbz7YRY`, `U4zuhgPbJwM` |
| "mesmerizing jellyfish tank art short" | 10 | 2 | 2 — `ceTVGkJfIFM`, `0vyfo3oZy9M` |
| "satisfying ceramic glazing dip short" | 10 | 3 | 2 — `tgWJQfoQOEU`, `jg3UNCcMl6s` (`OfEaVD7TtXM` exclusion hit) |
| "amazing juggling cascade trick short" | 10 | 7 | 7 — `XEcbjHDQ_ds`, `vwfVUCYePro`, `kwmmpzqcaMs`, `h73oBr1FLEg`, `FeDZ53ncOQ8`, `Ifey1FqVvYg`, `LyxWEVbq1HE` |
| "incredible ballet pirouette spin short" | 10 | 4 | 4 — `AQLtcEAG9v0`, `fm-XZCi9skQ`, `3ZkhmoULgNQ`, `I5p5TDMkwcw` |
| "mesmerizing milky way star timelapse short" | 10 | 3 | 2 — `2SswHtpjMCw`, `Q-Thza_7NAg` (`H5IRLp8q2pM` exclusion hit) |
| "satisfying giant bubble wand short" | 10 | 4 | 4 — `V_7iPzAnUIo`, `0kKFGwUABcQ`, `_PqwCb42Qnk`, `hRWBML7qGM4` |
| "amazing skateboard kickflip trick short" | 10 | 4 | 3 — `-rj1cjo3Wlg`, `HTtPOnzanxA`, `O-7Ved74ghI` (`Lq2L3KGVzkY` exclusion hit) |
| "incredible acrobat human pyramid short" | 10 | 2 | 2 — `F00gXJ-xyZg`, `Cv8LJasEtPI` |
| "mesmerizing comet night sky timelapse short" | 10 | 6 | 6 — `zuf9LkJQrqM`, `xj5miYlbGqk`, `PzzFmGOBpnM`, `KxZnlP-3UIM`, `h_zNlVPQnUw`, `kTAFucrUF08` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p2217_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `iQeGhgn6hGs`
(2,144), `zjngvbz7YRY` (1,887), `V_7iPzAnUIo` (1,258),
`F00gXJ-xyZg` (982), `wKBe5B0JE-A` (927), `KxZnlP-3UIM` (793),
`kTAFucrUF08` (563), `Q-Thza_7NAg` (548), `Vvy_PUZHfwU` (545),
`I5p5TDMkwcw` (435), `zeIKmy--zXE` (292), `hQ5MdFDbMqs` (211),
`0kKFGwUABcQ` (210), `PzzFmGOBpnM` (119), `zuf9LkJQrqM` (107),
`xj5miYlbGqk` (83), `U4zuhgPbJwM` (75), `QUHo0bkuJ9w` (71),
`h_zNlVPQnUw` (66), `yzW0VL6AmGM` (60), `HTtPOnzanxA` (50),
`ifI7QNzkMwU` (48), `Cl3OHBGsmP4` (46), `zDdJ5kOmmdA` (31),
`O-7Ved74ghI` (23), `-rj1cjo3Wlg` (15), `10IA1gjCMJw` (12).
Unrankable (null view_count/uploader, not filed): `tlgl8GMtsvg`
(35s), `ceTVGkJfIFM` (58s), `0vyfo3oZy9M` (43s), `tgWJQfoQOEU`
(38s), `jg3UNCcMl6s` (30s), `XEcbjHDQ_ds` (18s), `vwfVUCYePro`
(21s), `kwmmpzqcaMs` (36s), `h73oBr1FLEg` (32s), `FeDZ53ncOQ8`
(26s), `Ifey1FqVvYg` (44s), `LyxWEVbq1HE` (38s). None is in this
pool's `excluded_ids` except the filed 8 (now added); all remain
eligible next cycle. Exclusion hits this run: 5 — `OKkRF2sdXb8`
(83,274 views), `5hx28CmXe0Q` (unrankable), `OfEaVD7TtXM`
(unrankable), `H5IRLp8q2pM` (360,748 views), `Lq2L3KGVzkY`
(1,416,170 views).

## Exclusion set — 347 unique ids, verified first-hand

Assembled from the 43 pool JSONs on main at `5266f68b`: union of
all candidate ids + all `excluded_ids` fields = 347 ids
(recomputed first-hand this run; full list in
`TASK-P22-17-POOL.json` (`excluded_ids`, 355 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from the
347-set and from each other; all 47 genuinely-fresh shorts-length
ids are likewise disjoint from the 347-set. The S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2217_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `AQLtcEAG9v0` | 0 | 0 | 0 auto / 0 uploaded |
| `fm-XZCi9skQ` | 0 | 0 | 0 auto / 0 uploaded |
| `3ZkhmoULgNQ` | 0 | 0 | 0 auto / 0 uploaded |
| `_PqwCb42Qnk` | 157 | 0 | 157 auto / 0 uploaded |
| `2SswHtpjMCw` | 0 | 0 | 0 auto / 0 uploaded |
| `hRWBML7qGM4` | 157 | 0 | 157 auto / 0 uploaded |
| `HL2Ta3lyBLk` | 0 | 0 | 0 auto / 0 uploaded |
| `Cv8LJasEtPI` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts are unique language codes in
each section, column-header rows excluded). Reading note (same as
all prior pool runs): the 157 figure is YouTube's auto-caption +
auto-translation list for the video (auto-generated captions
present); it is not authored caption files. No caption-count pass
threshold exists in the acceptance, so counts are filed as
measured data for the audition, not as pass/fail. Control: the
same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0
uploaded — identical to all prior control results; the method is
not returning canned output. The top-8 titles, durations, view
counts and uploaders were verified against the raw search JSON on
S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
Same served-session limitation as runs 10–13 (storyboard formats
only; the licence field cannot be read from the served session);
it stays PENDING for the audition. No download was attempted at
any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from run 8's first-hand re-probe on the same server with
the same yt-dlp (VYR-056 proof command, rc 1, no media file
created), not newly measured. Licence PENDING; loop OFF,
uploader paused, renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 200 rows, 47 fresh shorts-length,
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

— Muse 9
