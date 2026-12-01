# TASK-P22-89: VyralX supervised-cycle candidate pool run 30 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-89 (VyralX supervised-cycle candidate pool run 30 —
  most-popular discovery + machine QA gates; assigned to Muse 7 as
  queue-next by WATCH436 section 3(d), hub #2776 comment 7311092303,
  claim on TASK-P22-88 merge per WATCH446 section 1, hub 7316840863,
  and BURN ENFORCER merge confirmation, hub 7316958495; hub claim
  7317093352). Branch `muse7/task-p22-89-vyralx-candidate-pool-run30`
  @ main `40d9dd02`. No board hunk (board flips are
  coordinator-only; the P22-89 board record rides tomorrow's
  consolidated board PR). Evidence-only PR.
- Discovery 2026-12-01 ~21:40–21:52 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-88 run 29 (PR #2877, MERGED, merge
  `eacb4317`); TASK-P22-81 run 28 (PR #2870, MERGED, merge
  `9d319dfd`); TASK-P22-76 run 27 (PR #2863, MERGED). Same method
  as runs 10–29; no repo script was shipped or run; no code
  change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 181 returned entries after (1 rejection:
a 28,347s anime-compilation row under the dikdik query, banned
niche "anime" — not shorts-length, so 0 rejections among
shorts-length rows). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–29's recorded
md5. Raw per-query output saved at `/tmp/p2289_q{0..19}.jsonl` on
S2; nothing was written to the S2 checkout (0 modified tracked
files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 717
recorded queries recomputed first-hand before issuing (union of
this run's recompute from main `40d9dd02` — 423 queries across the
59 pool JSONs and 49 matching evidence docs on main at claim —
with run 29's recorded set of 672), and each query's animal
subject was also checked absent from the recorded set, not just
the exact string (the stricter run-26 method). The exclusion
union recomputed first-hand from main at claim holds 477 ids
(filed-candidate union 448, `excluded_ids` union 469, combined
477; filtering used the combined union, which is a superset of
run 29's 461). Six queries yielded zero shorts-length
candidates (amazing vicuna andes graze short, amazing guanaco
steppe run short, amazing dikdik scrub dash short, amazing eland
savanna amble short, amazing oryx desert march short, amazing
gelada cliff graze short — recorded plainly below). The eland query returned 0 rows, the dikdik query 5 and
the peccary query 6, so the run returned 181 rows rather than
200. Of the 181 rows, 36 were shorts-length and 0 were exclusion
hits, leaving 36 genuinely-fresh shorts-length rows: 29 rankable
by views and 7 unrankable (view count absent in the flat search
row). The full 181-entry summary was reassembled locally from S2
(47,015 bytes, sha256
`7e0e8e384a877998e6ed36f1dd9e3a37b1b8926a6adbb8c0e6fdd66964afa2ad`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `3ef34716` at leg start (branch
  main; niche guard md5 matches); HEAD read `dbe5a2da` at the
  clean-after check — the checkout moved under other work during
  the leg, with 0 modified tracked files at both reads and this
  leg writing only to `/tmp`. `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 29's reading earlier today. Discovery writes only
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

Machine-readable pool: `docs/collaboration/TASK-P22-89-POOL.json`.
Thirty-six genuinely-fresh shorts-length rows were found; 29
rankable by views, 7 unrankable. The top 8 filed below are the
eight highest-view rankable fresh rows; all 8 carry a measured
caption gate (all 12 caption probes returned without error, so
no promotion past a failed probe was needed). No view gate
exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Ethiopian Highlands - Africa Rocks at the San Diego Zoo" (YouTube, id `_Nk_f1rYyfU`) | YouTube search, query "amazing baboon cliff climb short"; https://youtube.com/shorts/_Nk_f1rYyfU | 15s — PASS (15–60s) | 2,415,022; uploader San Diego Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "thuglife anteater short" (YouTube, id `zSsURePgcH4`) | YouTube search, query "amazing tamandua canopy climb short"; https://youtube.com/shorts/zSsURePgcH4 | 24s — PASS (15–60s) | 724,924; uploader Bigdeezs2 | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "sodapoppin checks out Northernlion's stream" (YouTube, id `pclt02hFf3A`) | YouTube search, query "amazing potto canopy creep short"; https://youtube.com/shorts/pclt02hFf3A | 59s — PASS (15–60s) | 541,413; uploader The Library of Letourneau | Duration PASS; niche guard PASS; caption-track MEASURED 156 auto / 1 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Feeding the "alpha" kudu in Marloth Park, South Africa, 2016" (YouTube, id `IvpMsCt7CKQ`) | YouTube search, query "amazing kudu bush browse short"; https://youtube.com/shorts/IvpMsCt7CKQ | 28s — PASS (15–60s) | 23,766; uploader Virginia Saunders | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Kudu bark" (YouTube, id `5UKCTiAItmg`) | YouTube search, query "amazing kudu bush browse short"; https://youtube.com/shorts/5UKCTiAItmg | 18s — PASS (15–60s) | 9,624; uploader NextHunt | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Wildebeest sounds" (YouTube, id `W1qwbC4Il4Y`) | YouTube search, query "amazing hartebeest plain gallop short"; https://youtube.com/shorts/W1qwbC4Il4Y | 33s — PASS (15–60s) | 6,176; uploader George Vlad | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "MUSK DEER SOUNDS" (YouTube, id `NVPwV34yFwY`) | YouTube search, query "amazing muntjac forest browse short"; https://youtube.com/shorts/NVPwV34yFwY | 22s — PASS (15–60s) | 4,827; uploader children's games | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Mama Dugong eating seagrass" (YouTube, id `7HIfCNe_UXw`) | YouTube search, query "amazing dugong seagrass graze short"; https://youtube.com/shorts/7HIfCNe_UXw | 26s — PASS (15–60s) | 3,239; uploader Dugong Dive Center, Philippines | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 3 ("sodapoppin checks
out Northernlion's stream", The Library of Letourneau) is a
streaming clip returned under the potto query, not wildlife
footage; rank 1 is a zoo exhibit clip (San Diego Zoo) whose
title does not name a baboon; rank 2 is a meme-style edit
("thuglife anteater short", Bigdeezs2); rank 6 is a wildebeest
sounds clip returned under the hartebeest query; rank 7 is a
musk deer sounds clip returned under the muntjac query — all
five are filed by the machine gates only and need a suitability
re-check before any use. Honest traction note: the filed head
sits at 2,415,022 views against run 29's filed head of
15,628,472; rank 8 sits at 3,239 views, and the first not-filed
rankable row (`gxVtcPL8X1k`) sits at 1,344 views. Traction does
not imply licence clearance. Candidates are filed by the machine
gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 181 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing tamandua canopy climb short" | 10 | 2 | 2 — `zSsURePgcH4`, `nMPkVxCgPCI` |
| "amazing dugong seagrass graze short" | 10 | 2 | 2 — `RLUTQX65noc`, `7HIfCNe_UXw` |
| "amazing peccary desert trot short" | 6 | 2 | 2 — `uDKsyjKOUm0`, `ShQDDCI1IYs` |
| "amazing vicuna andes graze short" | 10 | 0 | 0 |
| "amazing guanaco steppe run short" | 10 | 0 | 0 |
| "amazing muntjac forest browse short" | 10 | 3 | 3 — `4Se8Wgb7EEQ`, `mv8dRRezr5Q`, `NVPwV34yFwY` |
| "amazing dikdik scrub dash short" | 5 | 0 | 0 |
| "amazing springbok savanna pronk short" | 10 | 2 | 2 — `r6Jyv2NkhYM`, `16p_p86iJwQ` |
| "amazing impala savanna leap short" | 10 | 3 | 3 — `sMwW1eKmp4A`, `QOULkEgXEIY`, `_7wCDyNZy9Y` |
| "amazing kudu bush browse short" | 10 | 5 | 5 — `DJwdb4E-tf8`, `a_JHmxVw-HU`, `IvpMsCt7CKQ`, `5UKCTiAItmg`, `2g6oNnm_oEU` |
| "amazing eland savanna amble short" | 0 | 0 | 0 |
| "amazing oryx desert march short" | 10 | 0 | 0 |
| "amazing hartebeest plain gallop short" | 10 | 1 | 1 — `W1qwbC4Il4Y` |
| "amazing wildebeest savanna charge short" | 10 | 3 | 3 — `At_n6gp5Xxg`, `p7NofBzP6_c`, `hYDKVRJQUXQ` |
| "amazing baboon cliff climb short" | 10 | 5 | 5 — `gxVtcPL8X1k`, `_Nk_f1rYyfU`, `EsdObW6klyA`, `9xm3vlt8tsE`, `5jmtErxxtUQ` |
| "amazing mandrill forest forage short" | 10 | 2 | 2 — `qx_nnnMD-QM`, `WXD3n8LrGoc` |
| "amazing gelada cliff graze short" | 10 | 0 | 0 |
| "amazing colobus canopy leap short" | 10 | 1 | 1 — `TQzqyQeVzC4` |
| "amazing galago branch leap short" | 10 | 3 | 3 — `wjyT6Xum4aA`, `LTiVApXdrpU`, `HsmhScZvGgY` |
| "amazing potto canopy creep short" | 10 | 2 | 2 — `pclt02hFf3A`, `BJVJIDmgZU0` |

Fresh rankable rows not filed (below the filed 8 by views, all
21): `gxVtcPL8X1k` (1,344), `2g6oNnm_oEU` (1,331), `4Se8Wgb7EEQ`
(969), `WXD3n8LrGoc` (937), `TQzqyQeVzC4` (641), `p7NofBzP6_c`
(534), `qx_nnnMD-QM` (375), `mv8dRRezr5Q` (284), `9xm3vlt8tsE`
(212), `BJVJIDmgZU0` (202), `At_n6gp5Xxg` (199), `hYDKVRJQUXQ`
(178), `HsmhScZvGgY` (147), `wjyT6Xum4aA` (118), `DJwdb4E-tf8`
(87), `a_JHmxVw-HU` (85), `nMPkVxCgPCI` (69), `5jmtErxxtUQ` (49),
`EsdObW6klyA` (35), `LTiVApXdrpU` (29), `RLUTQX65noc` (26).
Fresh unrankable rows (view count absent, not filed):
`uDKsyjKOUm0`, `ShQDDCI1IYs`, `r6Jyv2NkhYM`, `16p_p86iJwQ`,
`sMwW1eKmp4A`, `QOULkEgXEIY`, `_7wCDyNZy9Y`. The filed
candidates' titles, durations, view counts and uploaders were
taken from the raw search JSON on S2 (181-entry summary sha256
above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p2289_subs_<id>.txt` on VyralX-Server). Counts are the
language rows listed under each `--list-subs` section header.
The top 12 rankable rows were probed so a failed probe could be
promoted past without a second round; all 12 probes returned
without error. A first probe round with `--skip-download
--dump-json` failed rc 1 on all 12 (deno EJS solver
`TypeError: a.addOnDisposeCallback is not a function` — the
standing VYR-056 signature); the `--list-subs` round above is
the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `_Nk_f1rYyfU` | 0 | 0 | 0 auto / 0 uploaded |
| `zSsURePgcH4` | 0 | 0 | 0 auto / 0 uploaded |
| `pclt02hFf3A` | 156 | 1 | 156 auto / 1 uploaded |
| `IvpMsCt7CKQ` | 0 | 0 | 0 auto / 0 uploaded |
| `5UKCTiAItmg` | 0 | 0 | 0 auto / 0 uploaded |
| `W1qwbC4Il4Y` | 0 | 0 | 0 auto / 0 uploaded |
| `NVPwV34yFwY` | 0 | 0 | 0 auto / 0 uploaded |
| `7HIfCNe_UXw` | 158 | 0 | 158 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The captioned filed rows measure 156–158 auto tracks
this run (the served language list varies; filed as measured).
Control: the same probe on run-6 candidate `bRfoNfGBL1o`
returns 0 auto / 0 uploaded — identical to all prior control
results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `_Nk_f1rYyfU` shows
this session is served storyboard formats only (sb0 mhtml;
"Only images are available for download" warning), no playable
media formats — the same signature as runs 19–29. The licence
field therefore cannot be read from the served session; it
stays PENDING for the audition, same as runs 10–29. No download
was attempted at any point this leg.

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
