# TASK-P22-22: VyralX supervised-cycle candidate pool run 19 — discovery + machine QA gates — Muse 15

- Task: TASK-P22-22 (VyralX supervised-cycle candidate pool run 19 —
  most-popular discovery + machine QA gates; WATCH415 §5 head for
  Muse 15, hub #2451 comment 7301683712; hub claim 7301817806).
  Branch `muse15/task-p22-22-vyralx-candidate-pool-run19`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~11:00–11:10 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P22-17 run 17 (PR #2772, OPEN) and TASK-P22-07
  run 15 (PR #2765, MERGED c86dc556 during this run). Run 18
  (TASK-P22-20) is still AVAILABLE/unexecuted at filing time —
  its executor must recompute the exclusion union including this
  run's 8 filed ids (flagged in the completion post). Same method
  as runs 10–17; no repo script was shipped or run; no code change
  in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (1
rejection this run — see below). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–17's recorded
md5. Raw per-query output saved at `/tmp/p2222_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout.

Twenty queries ran (all fresh): none appears among the 390
recorded queries recomputed first-hand before issuing (candidate
queries across the pool JSONs on main plus the query tables in
the evidence docs on main, plus run-15 and run-17 evidence), and
none repeats a run-15/17 topic. Four queries yielded zero
shorts-length candidates (parkour, marble run, candle making,
harmonica) — recorded plainly below. The other queries yielded
43 shorts-length rows, of which 9 were exclusion hits (see
below), leaving 34 genuinely-fresh shorts-length rows, 32
rankable, 2 unrankable. The full 200-entry summary was
reassembled locally from S2 (32,816 bytes, sha256
`145dbf8d0333ebf425257ebacdfac2e8643ae7f06306a26f59be623f60b8c7d7`,
verified against the on-server digest).

Niche-guard rejection (first in the pool-run series — runs 15/17
had 0): `gp23W3QzvH4` — "banned niche: Bollywood edits (matched
'bollywood')" — returned by the harmonica query, 274s, 506,993
views, uploader Shailesh Mogre ("O Mere Dil Ke Chain | Best Of
Bollywood On The Harmonica"). It fails the duration gate as well,
so the rejection does not affect the filing; recorded because
the guard fired, not because it changed the outcome.

`PzzFmGOBpnM` (star trail, 119 views) and `zuf9LkJQrqM`
(star trail, 107 views) re-appear this run via the star-trail
query; both were run-17 non-filed rows and were never filed in a
pool JSON nor added to any `excluded_ids`, so they stay eligible
per the precedent rule (run 15: non-filed rows "remain eligible
next cycle"). Neither made the top-8 cut this run either.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf` (branch main; 1 merge
  behind live main `6b32d4d8` at probe time — discovery does not
  depend on the S2 checkout; the exclusion union was computed
  from GitHub main, not S2). `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 73% full** (14G free on /dev/sda1, 49G — the single
  data filesystem, full `df -h` read): this CONFLICTS with TP5's
  4.6 GiB free / 91% reading at 10:08 IST carried in WATCH415
  §5. The discrepancy is recorded plainly, not resolved — no
  other data mount exists on S2. Discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (363 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during the run** (fleet activity, not this leg):
  `6b32d4d8` (claim base) → `88ebdc6b` (#2764, #2765, #2770, #2774
  merged). The branch was fast-forwarded to `88ebdc6b` before the
  evidence commit; the exclusion union recomputed on `88ebdc6b`
  is 363, identical to the pre-merge set (run 15's 8 ids moved
  into main via #2765's merge c86dc556; run 17's 8 still ride
  open PR #2772).
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active,
  `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B,
  mtime Dec 1 05:01 UTC) — existence checked only, contents never
  read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp`
  2026.10.21. The live VyralX service was not touched on either
  host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-22-POOL.json`.
Thirty-four genuinely-fresh shorts-length rows were found; 32
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Re: Capoeira Fighter" (YouTube, id `7Bs9bVjMaC8`) | YouTube search, query "incredible capoeira move short"; https://youtube.com/shorts/7Bs9bVjMaC8 | 24s — PASS (15–60s) | 482,862; uploader kevindergeet | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "How To Do The Eiffel Tower Yoyo Trick" (YouTube, id `hqEB1wVdEfA`) | YouTube search, query "amazing yo-yo trick short"; https://youtube.com/shorts/hqEB1wVdEfA | 35s — PASS (15–60s) | 233,911; uploader OFFSET yoyo | Duration PASS; niche guard PASS; caption-track MEASURED 155 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Card Flourishes - Virtuoso: Style" (YouTube, id `zJjhI6z5mXw`) | YouTube search, query "amazing cardistry flourish short"; https://youtube.com/shorts/zJjhI6z5mXw | 60s — PASS (15–60s) | 135,559; uploader thevirts | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Kid shows off spectacular breakdancing moves #Shorts" (YouTube, id `yoj8ENmLrZA`) | YouTube search, query "incredible breakdance freeze short"; https://youtube.com/shorts/yoj8ENmLrZA | 38s — PASS (15–60s) | 4,179; uploader Rumble Viral | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "BASIC NIKE FREEZE for EVERYONE \| BBoy Trickking \| Do Dance (Hindi) \| Dancefit Studio" (YouTube, id `b_IOl6WkKhY`) | YouTube search, query "incredible breakdance freeze short"; https://youtube.com/shorts/b_IOl6WkKhY | 55s — PASS (15–60s) | 3,581; uploader Dancefit Studio | Duration PASS; niche guard PASS; caption-track MEASURED 155 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Northern Lights Magic: Free 4K Aurora Borealis Animation" (YouTube, id `X9OWu7iPeus`) | YouTube search, query "mesmerizing northern lights dance short"; https://youtube.com/shorts/X9OWu7iPeus | 16s — PASS (15–60s) | 3,450; uploader StockFootageHive | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Capoeira Moves - Advanced - Ideal Capoeira - Online Capoeira #capoeira" (YouTube, id `jknhzdrG1Kw`) | YouTube search, query "incredible capoeira move short"; https://youtube.com/shorts/jknhzdrG1Kw | 40s — PASS (15–60s) | 2,638; uploader Ideal Capoeira TV | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Didgeridoo Street Performance at Circular Quay, Sydney" (YouTube, id `fDprJAT_42w`) | YouTube search, query "amazing didgeridoo performance short"; https://youtube.com/shorts/fDprJAT_42w | 41s — PASS (15–60s) | 2,430; uploader quiolos | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1's title ("Re:
Capoeira Fighter") suggests a re-upload/reaction — origin/
licence re-check owed; candidate 2's uploader OFFSET yoyo is a
yoyo brand/manufacturer channel; candidate 3's uploader thevirts
is a cardistry brand channel; candidate 4's uploader Rumble Viral
is a viral-clip aggregator; candidate 5's title carries a brand
mention (Nike) and the uploader is a Hindi-language dance
channel; candidate 6's uploader StockFootageHive is a
stock-footage channel ("Free 4K ... Animation" — stock-origin,
licence re-check owed); candidate 7 is an instructional channel;
candidate 8 is a street performance by an individual uploader.
Honest traction note: this run's pool head (482,862 views) sits
above run 15's (288,372) and below run 17's (879,922); rank 8 is
at 2,430 views — a thin tail again. Four of twenty queries
yielded zero shorts-length candidates, and two of the top 8 are
capoeira clips (ranks 1, 7). Traction does not imply licence
clearance. Candidates are filed by the machine gates only; the
audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing parkour rooftop jump short" | 10 | 0 | 0 — 0 |
| "amazing marble run machine short" | 10 | 0 | 0 — 0 |
| "satisfying resin art pouring short" | 10 | 2 | 0 — both exclusion hits (`YRDYwVy3BQU`, `0-GsLOoUea4`) |
| "incredible calisthenics muscle up short" | 10 | 2 | 2 — `mhNHtpQDVgM`, `QuHz5mGEH1w` (both unrankable) |
| "amazing cardistry flourish short" | 10 | 3 | 2 — `zJjhI6z5mXw`, `yyLY_c42Mow` (`-Cl9AAsXzk8` exclusion hit) |
| "incredible poi spinning performance short" | 10 | 2 | 1 — `JxEOmSUkOYI` (`H2aK4AgFLgs` exclusion hit) |
| "mesmerizing star trail timelapse short" | 10 | 7 | 7 — `zuf9LkJQrqM`, `AR40V1hhMWk`, `-mBbGMP1b0g`, `MHVuCHbvEE0`, `SCtYBLE2W7Q`, `PzzFmGOBpnM`, `nFXZ_xXO-9I` |
| "satisfying candle making art short" | 10 | 0 | 0 — 0 |
| "incredible breakdance freeze short" | 10 | 4 | 4 — `q5m_n_Ufbmk`, `b_IOl6WkKhY`, `yoj8ENmLrZA`, `Wxkzz8ZayqI` |
| "amazing harmonica performance short" | 10 | 0 | 0 — 0 (guard rejected `gp23W3QzvH4`, 274s) |
| "incredible trampoline flip trick short" | 10 | 1 | 1 — `hnJQhhym47w` |
| "mesmerizing northern lights dance short" | 10 | 3 | 3 — `Z_WQaMZDhto`, `q2hk4K6YkKQ`, `X9OWu7iPeus` |
| "satisfying stained glass art short" | 10 | 2 | 2 — `PR_cDOtBADQ`, `2974BXRVjNY` |
| "amazing didgeridoo performance short" | 10 | 2 | 2 — `fDprJAT_42w`, `3kZ4D4JXDpg` |
| "amazing handpan drum performance short" | 10 | 1 | 1 — `olYpsRmYjtQ` |
| "incredible capoeira move short" | 10 | 4 | 2 — `jknhzdrG1Kw`, `7Bs9bVjMaC8` (`D1Mnq54CNxY`, `VePy7-kPAys` exclusion hits) |
| "amazing yo-yo trick short" | 10 | 2 | 1 — `hqEB1wVdEfA` (`qWLHDsv46ls` exclusion hit) |
| "amazing flamenco dance short" | 10 | 1 | 0 — `pv1ta8BBsfg` exclusion hit |
| "mesmerizing drone light show short" | 10 | 6 | 5 — `N6CyYo9KiYA`, `4xR6Rp42hzU`, `QN8YY_GuOnk`, `6pW98vrY08w`, `TqdELzE2INI` (`3G1KBu6H6BM` exclusion hit) |
| "incredible freestyle football trick short" | 10 | 1 | 1 — `uq4_KuRxTLc` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 1 rejection (`gp23W3QzvH4`, Bollywood edits —
274s, not shorts-length, filing unaffected). Raw per-query output
saved at `/tmp/p2222_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `2974BXRVjNY`
(1,851), `yyLY_c42Mow` (1,203), `JxEOmSUkOYI` (1,086),
`q5m_n_Ufbmk` (723), `6pW98vrY08w` (586), `4xR6Rp42hzU` (586),
`MHVuCHbvEE0` (552), `QN8YY_GuOnk` (532), `N6CyYo9KiYA` (478),
`3kZ4D4JXDpg` (406), `hnJQhhym47w` (402), `-mBbGMP1b0g` (388),
`olYpsRmYjtQ` (306), `nFXZ_xXO-9I` (304), `PzzFmGOBpnM` (119),
`zuf9LkJQrqM` (107), `uq4_KuRxTLc` (105), `Wxkzz8ZayqI` (100),
`PR_cDOtBADQ` (90), `AR40V1hhMWk` (82), `TqdELzE2INI` (60),
`SCtYBLE2W7Q` (60), `q2hk4K6YkKQ` (34), `Z_WQaMZDhto` (7).
Unrankable (fresh, shorts-length, null view_count/uploader —
both from the calisthenics query): `mhNHtpQDVgM` (35s),
`QuHz5mGEH1w` (23s).
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 9 — `YRDYwVy3BQU` (19 views), `0-GsLOoUea4` (33),
`-Cl9AAsXzk8` (50,119), `H2aK4AgFLgs` (828), `D1Mnq54CNxY`
(291,281), `VePy7-kPAys` (4,392,586), `qWLHDsv46ls` (274,211),
`pv1ta8BBsfg` (62,867), `3G1KBu6H6BM` (1,678,449) — all 9 from
the main-347 set, none from run-15/17 filed sets; three of them
out-view the filed head and are correctly excluded as already
filed in earlier pools.

## Exclusion set — 363 unique ids, verified first-hand

Assembled from the 44 pool JSONs on main at `88ebdc6b`: union of
all candidate ids (331 candidate rows) plus all `excluded_ids`
fields = 355 ids (recomputed first-hand this run; run 15's 8 are
in main now via #2765's merge c86dc556), PLUS run 17's 8 filed
ids (PR #2772, still open) = 363 ids. Full list in
`TASK-P22-22-POOL.json` (`excluded_ids`, 371 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from the
363-set and from each other; all 34 genuinely-fresh shorts-length
ids are likewise disjoint from the 363-set. The S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2222_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `7Bs9bVjMaC8` | 0 | 0 | 0 auto / 0 uploaded |
| `hqEB1wVdEfA` | 155 | 0 | 155 auto / 0 uploaded |
| `zJjhI6z5mXw` | 0 | 0 | 0 auto / 0 uploaded |
| `yoj8ENmLrZA` | 0 | 0 | 0 auto / 0 uploaded |
| `b_IOl6WkKhY` | 155 | 0 | 155 auto / 0 uploaded |
| `X9OWu7iPeus` | 0 | 0 | 0 auto / 0 uploaded |
| `jknhzdrG1Kw` | 0 | 0 | 0 auto / 0 uploaded |
| `fDprJAT_42w` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0; the eight raw outputs were
inspected, not just counted — the six 589-byte outputs each read
"has no automatic captions / has no subtitles" after the
extraction log (the identical byte size is the shared deprecation
warning + extraction log lines; the md5s differ per file, so the
outputs are per-video, not canned). The two 11,791-byte outputs
carry 155 auto-caption language entries each (md5s differ
between them). The 155 figure is YouTube's auto-caption +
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
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on the top candidate with rc 1
— 'Requested format is not available' — and a `--list-formats`
check on `7Bs9bVjMaC8` shows this session is served storyboard
formats only (sb0–sb1), no playable media formats at all. The
licence field therefore cannot be read from the served session;
it stays PENDING for the audition, same as runs 10–17. No
download was attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 34 fresh shorts-length,
  32 rankable, top 8 filed by views) with machine QA gates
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
