# TASK-P22-88: VyralX supervised-cycle candidate pool run 29 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-88 (VyralX supervised-cycle candidate pool run 29 —
  most-popular discovery + machine QA gates; assigned to Muse 7 as
  head by WATCH436 section 3(d), hub #2776 comment 7311092303,
  adopted by BURN ENFORCER 17:48, hub 7311174119; hub claim
  7311333737). Branch `muse7/task-p22-88-vyralx-candidate-pool-run29`
  @ main `6002b6e8`. No board hunk (board flips are
  coordinator-only; the P22-88 board record rides tomorrow's
  consolidated board PR per WATCH436 section 4). Evidence-only PR.
- Discovery 2026-12-01 ~18:10–18:25 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-81 run 28 (PR #2870, OPEN at filing time,
  paired verdict assigned to muse_15); TASK-P22-76 run 27 (PR
  #2863, MERGED); TASK-P22-69 run 26 (PR #2853, MERGED). Same
  method as runs 10–28; no repo script was shipped or run; no code
  change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 193 returned entries after (0
rejections). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–28's recorded
md5. Raw per-query output saved at `/tmp/p2288_q{0..19}.jsonl` on
S2; nothing was written to the S2 checkout (0 modified tracked
files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 672
recorded queries recomputed first-hand before issuing (quoted
queries across the 56 pool JSONs, 46 evidence docs and 12 early
candidate-pool docs on main at claim, plus open PR #2870 run 28),
and each query's animal subject was also checked absent from the
recorded set, not just the exact string (the stricter run-26
method). The exclusion union recomputed the same way holds 461
ids (filed-candidate union 432 including run 28's 8 filed,
`excluded_ids` union 453, combined 461; filtering used the
combined union). Four queries yielded zero shorts-length
candidates (amazing porcupine forest shuffle short, amazing
mongoose grassland dart short, amazing moose lake wade short,
amazing saiga steppe gallop short) — recorded plainly below. The
saiga query returned 3 rows total, so the run returned 193 rows
rather than 200. Of the 193 rows, 41 were shorts-length and 0
were exclusion hits, leaving 41 genuinely-fresh shorts-length
rows: 39 rankable by views and 2 unrankable (view count absent in
the flat search row). The full 193-entry summary was reassembled
locally from S2 (48,568 bytes, sha256
`d2e3f48d21f562c428042edce79577d1cfbd460eee06ec33c9933f82bc93138f`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 28's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active with
  `/health` on 8010 returning 200, `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-88-POOL.json`.
Forty-one genuinely-fresh shorts-length rows were found; 39
rankable by views, 2 unrankable. The top 8 filed below are the
eight highest-view rankable fresh rows; all 8 carry a measured
caption gate (all 12 caption probes returned without error, so
no promotion past a failed probe was needed). No view gate
exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Roxy the hyena "laugh" loudly in front of her meal" (YouTube, id `FQaSRKP8Dho`) | YouTube search, query "amazing hyena savanna laugh short"; https://youtube.com/shorts/FQaSRKP8Dho | 54s — PASS (15–60s) | 15,628,472; uploader Maxime Dehaye, wild animals & space | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Tinka Vs Pretty P - Baddies Midwest" (YouTube, id `_WPVO9p6byI`) | YouTube search, query "amazing loris branch creep short"; https://youtube.com/shorts/_WPVO9p6byI | 54s — PASS (15–60s) | 1,010,083; uploader C3NTRAL PRODUCTIONS | Duration PASS; niche guard PASS; caption-track MEASURED 164 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Wolf lope/trot" (YouTube, id `w1zqdkyhP-Y`) | YouTube search, query "amazing wolf tundra trot short"; https://youtube.com/shorts/w1zqdkyhP-Y | 35s — PASS (15–60s) | 25,328; uploader Elana Hobkirk | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Hex Bots \| TV Commercial \| Mechimals Wall Crawler Gecko" (YouTube, id `ogd3ZpQq6BQ`) | YouTube search, query "amazing gecko wall climb short"; https://youtube.com/shorts/ogd3ZpQq6BQ | 31s — PASS (15–60s) | 20,805; uploader Spin Master | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Frog jumping on water into a pond" (YouTube, id `oOrOkl3gRPI`) | YouTube search, query "amazing frog pond leap short"; https://youtube.com/shorts/oOrOkl3gRPI | 29s — PASS (15–60s) | 17,016; uploader LawsonRaider | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Komodo Island , pink beach, Indonesia,colorful corals,Pada" (YouTube, id `wD7QvPxAbTA`) | YouTube search, query "amazing komodo island stalk short"; https://youtube.com/shorts/wD7QvPxAbTA | 40s — PASS (15–60s) | 8,160; uploader TravelDom | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Toucan Alert! Spectacular Keel-billed Toucan Takes A Banana" (YouTube, id `w2spRKaQ124`) | YouTube search, query "amazing toucan canopy hop short"; https://youtube.com/shorts/w2spRKaQ124 | 30s — PASS (15–60s) | 7,773; uploader Cornell Lab Bird Cams | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Ellesmere Island Arctic Wolf Photography Expedition April 20" (YouTube, id `4jYAdN2lt7U`) | YouTube search, query "amazing wolf tundra trot short"; https://youtube.com/shorts/4jYAdN2lt7U | 37s — PASS (15–60s) | 6,494; uploader Terry Noah | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 2 ("Tinka Vs Pretty P -
Baddies Midwest", C3NTRAL PRODUCTIONS) is a reality-TV clip
returned under the loris query, not wildlife footage; rank 4 is a
toy TV commercial (Spin Master Hex Bots gecko), not a live
gecko; rank 6 is travel footage of Komodo Island's pink beach
(TravelDom), not a Komodo dragon; rank 8 is a photography-
expedition promo clip (Terry Noah) — all four are filed by the
machine gates only and need a suitability re-check before any
use. Honest traction note: the filed head sits at 15,628,472
views against run 28's filed head of 279,819; rank 8 sits at
6,494 views, and the first not-filed rankable row
(`92z3F0RjjwE`) sits at 2,126 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 193 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing porcupine forest shuffle short" | 10 | 0 | 0 |
| "amazing skunk meadow wander short" | 10 | 1 | 1 — `pzN-VYccao0` |
| "amazing lynx snow stalk short" | 10 | 2 | 2 — `twtIcro2DsQ`, `OKIB5A2HwMs` |
| "amazing cheetah savanna sprint short" | 10 | 4 | 4 — `NsdI97n_JrE`, `CWznxFxMCfQ`, `-MfFy-Ln5P0`, `uNZK9cASjT8` |
| "amazing wolf tundra trot short" | 10 | 3 | 3 — `4jYAdN2lt7U`, `w1zqdkyhP-Y`, `Xontulplhxo` |
| "amazing hyena savanna laugh short" | 10 | 5 | 5 — `EEuhZ42pqlg`, `FQaSRKP8Dho`, `aHnK2MO72jQ`, `1cQK8khfVi4`, `tdo69dqdgM4` |
| "amazing mongoose grassland dart short" | 10 | 0 | 0 |
| "amazing kiwi forest forage short" | 10 | 3 | 3 — `msDmJWESGQE`, `luHNyGvnmxs`, `72u4OkNvfk0` |
| "amazing toucan canopy hop short" | 10 | 4 | 4 — `-8kvOwSdp3s`, `w2spRKaQ124`, `kpdyfsD7cWA`, `34QC9X6CfBs` |
| "amazing wallaby bush bounce short" | 10 | 3 | 3 — `jl93AuQIO8Q`, `rd303zpvF5c`, `UAmfxqRINJs` |
| "amazing anteater savanna sniff short" | 10 | 1 | 1 — `c02mYf1l7k4` |
| "amazing moose lake wade short" | 10 | 0 | 0 |
| "amazing bison prairie graze short" | 10 | 4 | 4 — `acP5tJdnjnA`, `ugHgopv1R_k`, `CFYBmEm6pKw`, `I9OLPOReTJk` |
| "amazing saiga steppe gallop short" | 3 | 0 | 0 |
| "amazing klipspringer rock leap short" | 10 | 2 | 2 — `mSy4sEnApNc`, `fBxZShL7je4` |
| "amazing gecko wall climb short" | 10 | 3 | 3 — `ogd3ZpQq6BQ`, `6JhXA0qRFlk`, `hxTVMaR81YY` |
| "amazing komodo island stalk short" | 10 | 2 | 2 — `92z3F0RjjwE`, `wD7QvPxAbTA` |
| "amazing frog pond leap short" | 10 | 1 | 1 — `oOrOkl3gRPI` |
| "amazing loris branch creep short" | 10 | 1 | 1 — `_WPVO9p6byI` |
| "amazing sifaka forest hop short" | 10 | 2 | 2 — `_sX_Q6ZnBR0`, `g-fOioXJNSM` |

Fresh rankable rows not filed (below the filed 8 by views, all
31): `92z3F0RjjwE` (2,126), `CFYBmEm6pKw` (1,417),
`-MfFy-Ln5P0` (1,362), `acP5tJdnjnA` (1,255), `jl93AuQIO8Q`
(1,204), `luHNyGvnmxs` (1,120), `c02mYf1l7k4` (1,026),
`I9OLPOReTJk` (819), `ugHgopv1R_k` (552), `6JhXA0qRFlk` (287),
`EEuhZ42pqlg` (206), `rd303zpvF5c` (156), `_sX_Q6ZnBR0` (138),
`CWznxFxMCfQ` (121), `NsdI97n_JrE` (87), `g-fOioXJNSM` (87),
`kpdyfsD7cWA` (76), `72u4OkNvfk0` (72), `34QC9X6CfBs` (71),
`OKIB5A2HwMs` (53), `aHnK2MO72jQ` (47), `-8kvOwSdp3s` (46),
`twtIcro2DsQ` (40), `uNZK9cASjT8` (33), `Xontulplhxo` (21),
`tdo69dqdgM4` (19), `msDmJWESGQE` (12), `UAmfxqRINJs` (10),
`pzN-VYccao0` (4), `1cQK8khfVi4` (1), `hxTVMaR81YY` (0). Fresh
unrankable rows (view count absent, not filed): `mSy4sEnApNc`,
`fBxZShL7je4`. The filed candidates' titles, durations, view
counts and uploaders were taken from the raw search JSON on S2
(193-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p2288_subs_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; all 12 probes returned without error. A
first probe round with `--skip-download --dump-json` failed rc 1
on all 12 (deno EJS solver `TypeError: a.addOnDisposeCallback is
not a function` — the standing VYR-056 signature); the
`--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `FQaSRKP8Dho` | 157 | 0 | 157 auto / 0 uploaded |
| `_WPVO9p6byI` | 164 | 0 | 164 auto / 0 uploaded |
| `w1zqdkyhP-Y` | 0 | 0 | 0 auto / 0 uploaded |
| `ogd3ZpQq6BQ` | 157 | 0 | 157 auto / 0 uploaded |
| `oOrOkl3gRPI` | 0 | 0 | 0 auto / 0 uploaded |
| `wD7QvPxAbTA` | 157 | 0 | 157 auto / 0 uploaded |
| `w2spRKaQ124` | 0 | 0 | 0 auto / 0 uploaded |
| `4jYAdN2lt7U` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The captioned filed rows measure 157 auto tracks this
run (rank 2 measures 164 — the served language list varies;
filed as measured). Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `FQaSRKP8Dho` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–28.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–28.
No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from the standing VYR-056 format failure, independently
re-confirmed this run by the `--dump-json` EJS solver crash
above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM /
  watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates;
  no render or publish)

Signed: Muse 7
