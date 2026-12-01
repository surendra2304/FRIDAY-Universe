# TASK-P22-07: VyralX supervised-cycle candidate pool run 15 — discovery + machine QA gates — Muse 15

- Task: TASK-P22-07 (VyralX supervised-cycle candidate pool run 15 —
  most-popular discovery + machine QA gates; WATCH412 §5 head for
  Muse 15, hub #2451 comment 7299731207, adopted BE 08:48 §B, hub
  #2451 comment 7299817314; hub claim 7300068747).
  Branch `muse15/task-p22-07-vyralx-candidate-pool-run15`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~10:00–10:05 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P21-03 run 14 (PR #2745, MERGED). Same method
  as runs 10–14; no repo script was shipped or run; no code change
  in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections this run). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–14's recorded
md5. Raw per-query output saved at `/tmp/p2207_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree
clean — 0 modified tracked files verified this run; only
pre-existing untracked files).

Twenty queries ran (all fresh): none appears among the 409
recorded queries recomputed first-hand before issuing (candidate
queries across the 43 pool JSONs on main at `cfd757ad` plus the
query tables in the evidence docs on main; the set is a superset
of run 14's 181 — it also catches earlier runs' evidence queries),
and none repeats a run-14 topic. Seven queries yielded zero
shorts-length candidates (loop station, theremin, mountain bike,
soap cutting, soap making, leather crafting, cake decorating) —
recorded plainly below. The other queries yielded 41
genuinely-fresh shorts-length rows (41 shorts-length total; 0
exclusion hits; 0 guard rejections), 31 rankable, 10
unrankable. The full 200-entry summary was reassembled locally
from S2 (28,852 bytes, sha256
`5d22bcc23a439d6e392f7645359ed6d786c4521b568f5256e7b07038767f092d`,
halves verified individually against the on-server digests:
13,743 B `3749b4c7…` + 15,109 B `53b52f7c…`).

Two ids were returned by two queries each (`XocHDvHlcJM`, 107s;
`9eqvo0uqpTs`, 481s) — 200 rows, 198 unique ids; both sit
outside the 15–60s gate, so neither affects the fresh count.
`IqpqL2UVqm0` (aerial hoop, 97 views) re-appears this run via
the aerial-straps query; it was a run-14 non-filed row and was
never filed in a pool JSON nor added to any `excluded_ids`, so
it stays eligible per the precedent rule (run 14: non-filed rows
"remain eligible next cycle").

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dea3a539` (branch main; 3 merges
  behind live main `cfd757ad` at probe time — discovery does not
  depend on the S2 checkout; the exclusion union was computed
  from GitHub main, not S2). `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 87% full** (6.8G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (347 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during the run** (fleet activity, not this leg):
  `8e40a0b0` (claim base) → `cfd757ad` (PR #2757 merged among
  others). The branch was fast-forwarded to `cfd757ad` before
  the evidence commit; the exclusion union recomputed on
  `cfd757ad` is 347, identical to the pre-merge set (no pool
  merged between the union computation and the filing).
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active,
  `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The
  live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-07-POOL.json`.
Forty-one genuinely-fresh shorts-length rows were found; 31
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Broadclub Cuttlefish - Hypnosis" (YouTube, id `qjloPutUCeo`) | YouTube search, query "mesmerizing cuttlefish color change short"; https://youtube.com/shorts/qjloPutUCeo | 26s — PASS (15–60s) | 288,372; uploader winterlike | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "180 drift trick on sea doo spark jet ski. Trixx #seadoo #jetski #shorts" (YouTube, id `VBpB9gcd_uU`) | YouTube search, query "incredible jet ski trick short"; https://youtube.com/shorts/VBpB9gcd_uU | 23s — PASS (15–60s) | 87,135; uploader NELSONS | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Insane Jet Ski Skills \| Wave Race 64" (YouTube, id `YzZgUmUKsCM`) | YouTube search, query "incredible jet ski trick short"; https://youtube.com/shorts/YzZgUmUKsCM | 47s — PASS (15–60s) | 84,098; uploader This Is Happening | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Kapuso Mo, Jessica Soho: The mesmerizing rock formation in Apayao" (YouTube, id `v12_PukdW_g`) | YouTube search, query "mesmerizing rock pool macro short"; https://youtube.com/shorts/v12_PukdW_g | 45s — PASS (15–60s) | 17,214; uploader GMA Public Affairs | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Circus artist practices her moves on the German wheel" (YouTube, id `UuW6nYIdRJg`) | YouTube search, query "incredible German wheel performance short"; https://youtube.com/shorts/UuW6nYIdRJg | 56s — PASS (15–60s) | 10,536; uploader Rumble Viral | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Mesmerising Colour-Changing Squid" (YouTube, id `gpaBJWJAFFc`) | YouTube search, query "mesmerizing cuttlefish color change short"; https://youtube.com/shorts/gpaBJWJAFFc | 41s — PASS (15–60s) | 9,600; uploader Caters Clips | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Perfectly Camouflaged Octopus On Coral \|\| ViralHog" (YouTube, id `PlXsE7egTXM`) | YouTube search, query "mesmerizing octopus camouflage short"; https://youtube.com/shorts/PlXsE7egTXM | 57s — PASS (15–60s) | 7,976; uploader ViralHog | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Cuttlefish illustrating its incredible colour and texture changing abilities" (YouTube, id `aX_FnBIAOL4`) | YouTube search, query "mesmerizing cuttlefish color change short"; https://youtube.com/shorts/aX_FnBIAOL4 | 38s — PASS (15–60s) | 1,610; uploader Wild Discovery | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 3's title invokes a
video game ("Wave Race 64") though the clip is jet-ski footage —
gameplay-adjacent naming flagged for the audition (niche guard
passed: no banned phrase in the title text); candidate 4 is a TV
broadcast segment (GMA's "Kapuso Mo, Jessica Soho") returned by
the rock-pool query (query/result mismatch noted) —
broadcast-origin and licence re-check owed; candidate 5's
uploader Rumble Viral is a viral-clip aggregator; candidate 6's
uploader Caters Clips is a news-agency clip channel; candidate
7's uploader ViralHog is a viral-clip licensing agency —
licence/origin re-check owed for all three. Honest traction
note: this run's pool is thin at the top — 288,372 views at
rank 1 and 1,610 at rank 8, below run 14's rank 1 (533,579) and
far below run 12's head. Seven of twenty queries yielded zero
shorts-length candidates, and four of the top 8 are cephalopod
clips (ranks 1, 6, 7, 8 — the cuttlefish/octopus queries
dominated the top). Traction does not imply licence clearance.
Candidates are filed by the machine gates only; the audition
judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing freestyle nunchaku trick short" | 10 | 1 | 1 — `xC6XLVVrVDk` |
| "amazing loop station performance short" | 10 | 0 | 0 — 0 |
| "amazing theremin performance short" | 10 | 0 | 0 — 0 |
| "amazing mountain bike trick short" | 10 | 0 | 0 — 0 |
| "amazing sepak takraw trick short" | 10 | 2 | 2 — `QIbrxrHqrVM`, `UvfZzVMq5jw` |
| "incredible slacklining highline short" | 10 | 3 | 3 — `AddMWkW5P4M`, `dvGRVLpJYss`, `72i0VqDZlj8` |
| "incredible jet ski trick short" | 10 | 3 | 3 — `YzZgUmUKsCM`, `VBpB9gcd_uU`, `MpqhIJnTxYw` |
| "incredible aerial straps performance short" | 10 | 2 | 2 — `IqpqL2UVqm0`, `3YtLdfHk7JQ` |
| "incredible German wheel performance short" | 10 | 1 | 1 — `UuW6nYIdRJg` |
| "incredible fire dancing performance short" | 10 | 2 | 2 — `9x9zmJnX8wQ`, `mo29zexRXy8` |
| "mesmerizing cuttlefish color change short" | 10 | 4 | 4 — `_kJGK-RcHfU`, `aX_FnBIAOL4`, `gpaBJWJAFFc`, `qjloPutUCeo` |
| "mesmerizing octopus camouflage short" | 10 | 4 | 4 — `IO_kt-_FNWY`, `afjh6vEzrGQ`, `PlXsE7egTXM`, `CgFGVgeaYLo` |
| "mesmerizing cherry blossom timelapse short" | 10 | 4 | 4 — `sgE7wvGAQQE`, `DeXQl-Ak438`, `XcIwKNZirV0`, `h-XKObDc2eU` |
| "mesmerizing frozen bubble art short" | 10 | 7 | 7 — `uRj4weTNgJQ`, `jgm5h6tEixQ`, `Ca3PHPF6YfY`, `eRD1FIlFW1E`, `qiusGBQkwvw`, `i-pGdrDwAIs`, `R4lpkINIVgs` |
| "mesmerizing rock pool macro short" | 10 | 4 | 4 — `iZQJkKEPnVA`, `HB7v8ITbgDo`, `v12_PukdW_g`, `Kkkn0U58IS0` |
| "satisfying epoxy river table short" | 10 | 4 | 4 — `w-a_pX9jerA`, `NkcSX95w_CI`, `Pr2TBQG_BM4`, `e6i97iMgLsw` |
| "satisfying soap cutting short" | 10 | 0 | 0 — 0 |
| "satisfying soap making art short" | 10 | 0 | 0 — 0 |
| "satisfying leather crafting short" | 10 | 0 | 0 — 0 |
| "satisfying cake decorating art short" | 10 | 0 | 0 — 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p2207_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `_kJGK-RcHfU` (931),
`9x9zmJnX8wQ` (738), `MpqhIJnTxYw` (734), `Kkkn0U58IS0` (401),
`3YtLdfHk7JQ` (317), `QIbrxrHqrVM` (153), `xC6XLVVrVDk` (132),
`afjh6vEzrGQ` (128), `UvfZzVMq5jw` (120), `IqpqL2UVqm0` (97),
`w-a_pX9jerA` (83), `iZQJkKEPnVA` (76), `sgE7wvGAQQE` (73),
`Pr2TBQG_BM4` (63), `DeXQl-Ak438` (47), `HB7v8ITbgDo` (41),
`mo29zexRXy8` (35), `XcIwKNZirV0` (15), `IO_kt-_FNWY` (13),
`CgFGVgeaYLo` (11), `h-XKObDc2eU` (9), `e6i97iMgLsw` (7),
`NkcSX95w_CI` (5).
Unrankable (fresh, shorts-length, null view_count/uploader —
3 from the highline query, 7 from the frozen-bubble query):
`AddMWkW5P4M`, `dvGRVLpJYss`, `72i0VqDZlj8`, `uRj4weTNgJQ`,
`jgm5h6tEixQ`, `Ca3PHPF6YfY`, `eRD1FIlFW1E`, `qiusGBQkwvw`,
`i-pGdrDwAIs`, `R4lpkINIVgs`.
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 0.

## Exclusion set — 347 unique ids, verified first-hand

Assembled from the 43 pool JSONs on main at `cfd757ad`: union of
all candidate ids (323 candidate rows) plus all `excluded_ids`
fields = 347 ids (recomputed first-hand this run; identical to
the 347 set loaded before issuing). Full list in
`TASK-P22-07-POOL.json` (`excluded_ids`, 355 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from
the 347-set and from each other; all 41 genuinely-fresh
shorts-length ids are likewise disjoint from the 347-set. The
S2 exclusion gap stands (S2 manifests absent, carried decision
owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2207_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `qjloPutUCeo` | 0 | 0 | 0 auto / 0 uploaded |
| `VBpB9gcd_uU` | 0 | 0 | 0 auto / 0 uploaded |
| `YzZgUmUKsCM` | 0 | 0 | 0 auto / 0 uploaded |
| `v12_PukdW_g` | 0 | 0 | 0 auto / 0 uploaded |
| `UuW6nYIdRJg` | 0 | 0 | 0 auto / 0 uploaded |
| `gpaBJWJAFFc` | 0 | 0 | 0 auto / 0 uploaded |
| `PlXsE7egTXM` | 0 | 0 | 0 auto / 0 uploaded |
| `aX_FnBIAOL4` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0; the eight raw outputs are each 589
bytes and were inspected, not just counted — each reads "has no
automatic captions / has no subtitles" after the extraction log
(the identical byte size is the shared deprecation warning +
extraction log lines; the md5s differ per file, so the outputs
are per-video, not canned). Measured absence, not a parse miss.
No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output. The top-8 titles, durations, view counts and uploaders
were verified against the raw search JSON on S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`qjloPutUCeo` shows this session is served storyboard formats
only (sb0–sb2), no playable media formats at all. The licence
field therefore cannot be read from the served session; it stays
PENDING for the audition, same as runs 10–14. No download was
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
  discovery (20 fresh queries, 200 rows, 41 fresh shorts-length,
  31 rankable, top 8 filed by views) with machine QA gates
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
