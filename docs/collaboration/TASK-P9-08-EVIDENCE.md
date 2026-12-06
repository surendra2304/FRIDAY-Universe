# TASK-P9-08: VyralX next supervised-cycle candidate pool — discovery + machine QA gates — Muse 7

- Task: TASK-P9-08 (VyralX: prepare the next supervised-cycle candidate
  pool from most-popular-video discovery + machine QA gates
  (caption-track count, BGM presence, watermark, loudness). Loop stays
  OFF, uploader paused, renders held unlisted). Assignment: WATCH345
  §C (hub #2451 comment 7259898182, originally Muse 18), re-slotted
  to Muse 7 by BE 00:48 §B and re-stated by WATCH350 §D (hub #2451
  comment 7261636464). Claim: hub #2451 comment 7261695407
  (2026-11-30 ~01:27 IST). Branch
  `muse7/task-p9-08-vyralx-candidate-pool`, claimed at main
  `2ea37c0f`, reset to live main `96b2ecb3` before the evidence
  commit (zero work commits on the branch at reset). Board on live
  main still shows TASK-P9-08 CLAIMED/muse_18 — the CLAIMED/muse_7
  flip rides the next board PR per WATCH350 §F; no board hunk in
  this PR.
- Discovery run: 2026-11-30 ~01:35 IST, on S2 via bridge `run_shell`
  server=2 (host friday-universe-vnic-2). Caption-track gates +
  download re-probe: 2026-11-30 ~01:40 IST on VyralX-Server
  (server 5) via bridge `run_shell` server=5. Loop stays OFF,
  uploader paused, renders held unlisted; no renders in this task —
  pool refresh only.
- Pattern: TASK-VYR-105 (Muse 7) — same flat-search method and gates.
  Usage at run time: 18% of free weekly limit (resets Dec 5 21:25
  IST), verified first-hand this run.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the script path. The niche guard was executed on S2 against S2's
own `VyralX/app/services/niche_guard.py`: `check_query` for all 9
queries before issuing (all ALLOW), `check_candidate` for all 90
returned entries after (0 rejections). Raw per-query output saved at
`/tmp/p908_q{0..8}.jsonl` on S2; nothing was written to the S2
checkout (tracked tree clean before and after, verified this run).

All nine topics are new: freshness verified against the 121 unique
candidate queries harvested this run from the 30 pool JSONs on main
(VYR-046, 051, 053, 054, 055, 055-REFRESH-3, 057, 067, 086–091,
093–099, 100–106, 108, 111) and against the zero-yield topics from
prior cycle evidence (incl. VYR-105's lock picking, wood joinery,
trick archery) — origami folding, slackline balancing, parkour
rooftop, unicycling, gemstone polishing, trampoline wall,
bioluminescence beach, antique restoration and skateboard trick
repeat none of them.

## S2 + VyralX-Server state at run time

- S2 (server 2) host `friday-universe-vnic-2`; checkout
  `/opt/friday_universe` @ `9c71e0c8`, tracked tree clean before and
  after. `VyralX-Daemon.service` inactive (loop OFF, as ordered).
  `yt-dlp` 2026.10.21; niche guard present
  (`VyralX/app/services/niche_guard.py`).
- VyralX-Server (server 5) host `ip-172-26-12-48`, `VyralX.service`
  active, `/health` on 8010 returns 200. The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`, 3146 bytes) EXISTS there —
  existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21.
  `VyralX-Daemon.service` inactive (loop OFF, as ordered). The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P9-08-POOL.json`.
Ranking note: the top 8 of 15 fresh shorts are filed, by views; the
7 below the cut are listed after the table, not filed (VYR-105
precedent). No view gate exists in the acceptance. Three
below-cut slackline entries carry no view count in flat search
(unreported, ranked last honestly).

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Plankton Light The Sea In Wales: 'It Really Is Something Magical'" (YouTube, id `eWIhn16RsHU`) | YouTube search, query "mesmerizing bioluminescence beach short"; https://youtube.com/shorts/eWIhn16RsHU | 58s — PASS (15–60s) | 524,122; uploader CBS TEXAS | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Trampoline Tricks WIN" (YouTube, id `LYVpTHq00cA`) | YouTube search, query "amazing trampoline wall trick short"; https://youtube.com/shorts/LYVpTHq00cA | 33s — PASS | 138,885; uploader watawin | Caption-track MEASURED auto captions available (172 language rows) / 0 uploaded; rest same as #1 |
| 3 | "AMAZING: Glowing dolphins glide through bioluminescent waves in Newport Beach \| ABC7" (YouTube, id `7SaqoURs5MY`) | YouTube search, query "mesmerizing bioluminescence beach short"; https://youtube.com/shorts/7SaqoURs5MY | 47s — PASS | 110,637; uploader ABC7 | Caption-track MEASURED auto captions available (512 language rows) / 16 uploaded; rest same as #1 |
| 4 | "Circus Performer Jumps From One Unicycle To Another" (YouTube, id `DeVZCOn6pN4`) | YouTube search, query "amazing unicycling trick short"; https://youtube.com/shorts/DeVZCOn6pN4 | 33s — PASS | 18,935; uploader Caters Clips | Caption-track MEASURED auto available (172 rows) / 0 uploaded; rest same as #1 |
| 5 | "Gemstone polishing in Jaipur" (YouTube, id `PnXk2pLFhdY`) | YouTube search, query "satisfying gemstone polishing art short"; https://youtube.com/shorts/PnXk2pLFhdY | 37s — PASS | 12,403; uploader David Merrill | Caption-track MEASURED auto available (172 rows) / 0 uploaded; rest same as #1 |
| 6 | "World's Brightest Beach: Mosquito Bay \| Vieques, Puerto Rico" (YouTube, id `n8PF7QYN-5c`) | YouTube search, query "mesmerizing bioluminescence beach short"; https://youtube.com/shorts/n8PF7QYN-5c | 60s — PASS | 2,183; uploader Wait a Minute English | Caption-track MEASURED auto available (172 rows) / 0 uploaded; rest same as #1 |
| 7 | "POV Beam Trampoline Wall Trick Combos : Random Clip : Devin Stavert" (YouTube, id `LRRJ0DDK88E`) | YouTube search, query "amazing trampoline wall trick short"; https://youtube.com/shorts/LRRJ0DDK88E | 35s — PASS | 1,854; uploader Devin Stavert | Caption-track MEASURED auto available (172 rows) / 0 uploaded; rest same as #1 |
| 8 | "Short Unicycle Trick" (YouTube, id `faueKHeDRgQ`) | YouTube search, query "amazing unicycling trick short"; https://youtube.com/shorts/faueKHeDRgQ | 18s — PASS | 434; uploader UnicycleKing1 | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |

Below the cut — 7 further fresh shorts, not filed: `u_GzxPEpTj8`
(396 views, trampoline wall), `-V0Dh-axm5M` (150, bioluminescence),
`-_Ye9yP6P0k` (48, trampoline wall), `Mc4CaljQYiE` (6,
bioluminescence), `sJxE5RaHpkA` (views unreported, slackline),
`dHjurcWD2Os` (views unreported, slackline), `dcuKMohdkv0` (views
unreported, slackline).

Cautions, recorded not recommended: candidates 1 and 3 are
news-brand uploads (CBS TEXAS, ABC7) — licence/origin re-check owed
at QA for each; candidate 4 is an aggregator upload (Caters Clips);
candidate 6 sits at 60s, the gate edge. Honest traction note: this
pool's head (524,122 views) is far stronger than cycle 19's
(3,450) — the bioluminescence and trampoline-wall topics carried
real shorts-length supply (4 of 9 queries returned zero
shorts-length results); traction does not imply licence clearance
either way. Candidates are filed by the machine gates only; the
audition judges suitability.

## YouTube discovery: 8 filed candidates from 90 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "satisfying origami folding art short" | 10 | 0 | 0 |
| "amazing slackline balancing trick short" | 10 | 3 | 3 — `sJxE5RaHpkA`, `dHjurcWD2Os`, `dcuKMohdkv0` |
| "incredible parkour rooftop trick short" | 10 | 0 | 0 |
| "amazing unicycling trick short" | 10 | 2 | 2 — `DeVZCOn6pN4`, `faueKHeDRgQ` |
| "satisfying gemstone polishing art short" | 10 | 1 | 1 — `PnXk2pLFhdY` |
| "amazing trampoline wall trick short" | 10 | 4 | 4 — `LYVpTHq00cA`, `LRRJ0DDK88E`, `u_GzxPEpTj8`, `-_Ye9yP6P0k` |
| "mesmerizing bioluminescence beach short" | 10 | 5 | 5 — `eWIhn16RsHU`, `7SaqoURs5MY`, `n8PF7QYN-5c`, `-V0Dh-axm5M`, `Mc4CaljQYiE` |
| "satisfying antique restoration short" | 10 | 0 | 0 |
| "amazing skateboard trick short" | 10 | 0 | 0 |

All 9 searches rc 0; niche guard on S2: `check_query` ALLOW for all
9 queries before issuing; `check_candidate` over all 90 returned
entries: 0 rejections. Raw per-query output saved at
`/tmp/p908_q{0..8}.jsonl` on S2.

## Exclusion set — 246 unique ids, verified first-hand

Assembled this run by direct blob fetch: union of all candidate ids
+ all `excluded_ids` fields across the 30 pool JSONs on main
(VYR-046, 051, 053, 054, 055, 055-REFRESH-3, 057, 067, 086–091,
093–099, 100–106, 108, 111) = 246 ids; full list in
`TASK-P9-08-POOL.json` (`excluded_ids`). Pool disjointness: the 8
filed ids are disjoint from the 246-set and from each other
(asserted in the filing script).

## Machine QA gates — caption-track MEASURED (8/8); BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server (server 5) this run,
`yt-dlp --list-subs` with the pipeline cookie jar, one call per
candidate (raw outputs at `/tmp/p908_sub_<id>.txt` on server 5):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `eWIhn16RsHU` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `LYVpTHq00cA` | available (172 language rows) | 0 | auto available / 0 uploaded |
| `7SaqoURs5MY` | available (512 language rows) | 16 | auto available / 16 uploaded |
| `DeVZCOn6pN4` | available (172 language rows) | 0 | auto available / 0 uploaded |
| `PnXk2pLFhdY` | available (172 language rows) | 0 | auto available / 0 uploaded |
| `n8PF7QYN-5c` | available (172 language rows) | 0 | auto available / 0 uploaded |
| `LRRJ0DDK88E` | available (172 language rows) | 0 | auto available / 0 uploaded |
| `faueKHeDRgQ` | none | 0 | 0 / 0 |

No caption-count pass threshold exists in the board record, so
counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate `bRfoNfGBL1o`
returns 0 auto / 0 uploaded — identical to prior cycles' control
results; the method is not returning canned output.

BGM presence, watermark and loudness stay BLOCKED — re-probed this
run, not inherited. One download attempt on VyralX-Server with the
VYR-056 proof command (cookies + `--remote-components ejs:github`,
`--no-playlist`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'`,
`--merge-output-format mp4`) on candidate `eWIhn16RsHU`: failed
rc 1, no media file created (log at `/tmp/p908_dl.log` on server 5).
Tail: deno EJS solver `TypeError: a.addOnDisposeCallback is not a
function`, "n challenge solving failed", "Some web_embedded client
https formats have been skipped as they are missing a URL. YouTube
may have enabled the SABR-only streaming experiment", "Only images
are available for download", "Requested format is not available".
Same standing failure as VYR-056; WATCH151 ruling 1 (gates
PENDING/BLOCKED acceptable, proceed) stands. No download-path
repair was attempted (needs coordinator/owner direction per
VYR-056).

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) /
  tested PARTIAL (live discovery 9/9 queries rc 0; caption-track
  gates measured live 8/8 + control; BGM/watermark/loudness BLOCKED
  on a re-probed download path) / merged NO (awaiting paired
  verdict + coordinator merge) / deployed N/A (no service changed;
  S2 tree left as found) / production-verified PARTIAL (pool filed
  from a real live discovery run + measured caption gates; render
  awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse 7
