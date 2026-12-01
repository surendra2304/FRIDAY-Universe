# TASK-P22-13: VyralX supervised-cycle candidate pool run 16 — discovery + machine QA gates — Muse 4

- Task: TASK-P22-13 (VyralX supervised-cycle candidate pool run 16 —
  most-popular discovery + machine QA gates; WATCH418 §4 + R1 head for
  Muse 4, hub #2776 comment 7302913762, re-slot from Muse 14, who missed
  the 12:00 IST start bar with no branch/PR/checkpoint; hub claim
  7303216559).
  Branch `muse4/task-p22-13-vyralx-candidate-pool-run16`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~12:20–12:25 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P22-07 run 15 (PR #2771, VERIFIED then MERGED
  during this run's setup — live main moved `dc576f50` → `867a9cce`
  before discovery; the exclusion union was recomputed first-hand
  on `867a9cce`, which already contains run 15's pool JSON, so run
  15's 8 filed ids are inside the union, not added separately).
  Same method as runs 10–15; no repo script was shipped or run; no
  code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections this run). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–15's recorded
md5. Raw per-query output saved at `/tmp/p2213_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree
clean — 0 modified tracked files verified this run; only
pre-existing untracked files).

Twenty queries ran (all fresh): none appears among the 419
recorded queries recomputed first-hand before issuing (candidate
queries across the 45 pool JSONs on main at `867a9cce` plus the
query tables in the 512 evidence docs on main; the set is a
superset of run 15's 409 — it also catches earlier runs'
evidence queries), and none repeats a run-15 topic. Seven queries
yielded zero fresh shorts-length candidates (parkour rooftop
jump, freestyle scooter, contact juggling, aerial silks,
calligraphy, slime, candle making) — recorded plainly below.
The other queries yielded 24 genuinely-fresh shorts-length rows
(32 shorts-length total; 8 exclusion hits; 0 guard rejections),
all 24 rankable, 0 unrankable. The full 200-entry summary was
reassembled locally from S2 (412,659 bytes, combined
digest-of-digests sha256
`367182a00ebeb5eab0fae52b6c4cc53b9d171a7fea8301d47c41c0b2a4bb50ae`;
the 20 per-file sha256 digests were re-fetched from S2 and match
the discovery-run digests 20/20).

Two ids were returned by two queries each (`PtJcd18RQo0`, 118s;
`0ntWTrOrN3U`, 266s) — 200 rows, 198 unique ids; both sit
outside the 15–60s gate, so neither affects the fresh count.
No run-15 fresh row re-appears this run (0 overlap with run 15's
41 fresh ids); run 15's non-filed rows remain eligible next cycle
per the precedent rule, they simply did not surface in this
run's 20 searches.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf` (branch main; behind live
  main `867a9cce` at probe time — discovery does not depend on the
  S2 checkout; the exclusion union was computed from GitHub main,
  not S2). `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 73% full** (14G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (363 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during setup** (fleet activity, not this leg):
  `dc576f50` (claim base) → `867a9cce` (PR #2771, run 15's pool,
  merged among others). The branch content is filed on top of
  `867a9cce`; the exclusion union recomputed on `867a9cce` is 363
  (347 pre-run-15 + run 15's 8 filed + 8 further ids from pools
  merged in the same window — the union was recomputed
  first-hand on the new main before issuing, so no pool merged
  between the union computation and the filing is unaccounted
  for).
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active,
  `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The
  live VyralX service was not touched on either host.
  Note: `/opt/friday_universe` on VyralX-Server is not a git
  checkout (`git rev-parse` fails there), so no checkout SHA is
  recorded for that host; service state was verified live
  instead.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-13-POOL.json`.
Twenty-four genuinely-fresh shorts-length rows were found; all 24
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "World’s Fastest Rubik’s Cube Robot – 0.103 Seconds" (YouTube, id `MWZGSwdy2BA`) | YouTube search, query "amazing speedcubing solve short"; https://youtube.com/shorts/MWZGSwdy2BA | 33s — PASS (15–60s) | 5,384,455; uploader Matthew Patrohay | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Girl Jumps off High Dive and Into Pool" (YouTube, id `SlFybM0x4_M`) | YouTube search, query "incredible high diving short"; https://youtube.com/shorts/SlFybM0x4_M | 15s — PASS (15–60s, gate edge) | 498,394; uploader The Pet Collective Too | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "POV 27 meter high dive in the Utah Olympic Park!!!" (YouTube, id `-xCqC42pyW8`) | YouTube search, query "incredible high diving short"; https://youtube.com/shorts/-xCqC42pyW8 | 23s — PASS (15–60s) | 386,843; uploader owen weymouth | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "INSANE 75FT CLIFF JUMP IN THE BAHAMAS" (YouTube, id `WAz1406SjVw`) | YouTube search, query "incredible cliff diving short"; https://youtube.com/shorts/WAz1406SjVw | 17s — PASS (15–60s) | 337,331; uploader owen weymouth | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "[cinematic] High Dive in Polignano a Mare \| Morgane Herculano" (YouTube, id `X1H9ditCfTI`) | YouTube search, query "incredible high diving short"; https://youtube.com/shorts/X1H9ditCfTI | 36s — PASS (15–60s) | 120,037; uploader Morgane Herculano | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "BEST BMX TRICK EVER !!" (YouTube, id `ss98bTCMx5U`) | YouTube search, query "amazing BMX flatland trick short"; https://youtube.com/shorts/ss98bTCMx5U | 32s — PASS (15–60s) | 44,624; uploader gootube121 | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Talented teen diver makes a splash with an incredible 15m (50ft) dive from a springboard \| SWNS" (YouTube, id `5rM83ftMCfE`) | YouTube search, query "incredible high diving short"; https://youtube.com/shorts/5rM83ftMCfE | 17s — PASS (15–60s) | 22,029; uploader SWNS | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Young Girl Freediving \| Dive Without Fins \| Underwater \| Being Diver \|" (YouTube, id `TCa-dcVanek`) | YouTube search, query "incredible freediving deep short"; https://youtube.com/shorts/TCa-dcVanek | 25s — PASS (15–60s) | 15,808; uploader Being Diver | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1 is a robot
solving a cube, not a human trick, and its title claims a record
("0.103 Seconds") — audition judges suitability; candidate 2 is
at the 15s gate edge and its uploader The Pet Collective Too is
a clip aggregator — licence/origin re-check owed; candidates 3
and 4 share one uploader (owen weymouth) — two of the top 8 from
a single creator; candidate 5 is a professional Red Bull
cliff-diving athlete (Morgane Herculano) — sports-broadcast
framing, licence/origin re-check owed; candidate 6's title is
clickbait-framed ("BEST BMX TRICK EVER !!"); candidate 7's
uploader SWNS is a news agency — broadcast/news-origin,
licence/origin re-check owed; candidate 8's title describes a
young girl freediving (a minor in the clip) — audition judges
suitability with care, licence/origin re-check owed. Honest
traction note: this run's pool is head-heavy and thin below the
head — 5,384,455 views at rank 1 (a robot-cube clip, the highest
rank-1 since run 11's 1,416,015), then 498,394 at rank 2 and
15,808 at rank 8; four of the top 8 are diving clips (ranks 2,
3, 5, 7 — the high-diving query dominated the top). Seven of
twenty queries yielded zero fresh shorts-length candidates.
Traction does not imply licence clearance. Candidates are filed
by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing freestyle football juggling short" | 10 | 1 | 1 — `pfM790qruJk` |
| "amazing parkour rooftop jump short" | 10 | 0 | 0 — 0 |
| "amazing BMX flatland trick short" | 10 | 3 | 2 — `zZv9HwAgnlo`, `ss98bTCMx5U` |
| "amazing speedcubing solve short" | 10 | 2 | 2 — `MWZGSwdy2BA`, `RapWPOy5phM` |
| "amazing freestyle scooter trick short" | 10 | 0 | 0 — 0 |
| "amazing contact juggling performance short" | 10 | 1 | 0 — 0 (only shorts row is excluded run-6 candidate `bRfoNfGBL1o`) |
| "incredible cliff diving short" | 10 | 1 | 1 — `WAz1406SjVw` |
| "incredible aerial silks performance short" | 10 | 1 | 0 — 0 (only shorts row is excluded `3v8GpShSW-k`, Britain's Got Talent) |
| "incredible trampoline trick short" | 10 | 1 | 1 — `hnJQhhym47w` |
| "incredible breakdancing power move short" | 10 | 1 | 1 — `Ws_jQOCJkIY` |
| "incredible unicycle trick short" | 10 | 2 | 1 — `hBugrWZIm7s` |
| "incredible slackline yoga short" | 10 | 2 | 2 — `TfN1MOC_hF4`, `uhx0NOz7xWs` |
| "incredible freediving deep short" | 10 | 1 | 1 — `TCa-dcVanek` |
| "mesmerizing blacksmith forging short" | 10 | 4 | 4 — `98ltX7yHaVc`, `fQ0cSQhJy7I`, `kNNMxI14bzw`, `U0NSyItahic` |
| "mesmerizing murmuration starling short" | 10 | 5 | 2 — `L5Q1v75gCGM`, `F0i-_BC2rzg` |
| "satisfying woodturning art short" | 10 | 3 | 2 — `E00hWn3087E`, `37F_-KvfC68` |
| "satisfying calligraphy art short" | 10 | 0 | 0 — 0 |
| "satisfying slime art short" | 10 | 0 | 0 — 0 |
| "satisfying candle making art short" | 10 | 0 | 0 — 0 |
| "incredible high diving short" | 10 | 4 | 4 — `-xCqC42pyW8`, `X1H9ditCfTI`, `SlFybM0x4_M`, `5rM83ftMCfE` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p2213_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `Ws_jQOCJkIY`
(4,994), `U0NSyItahic` (3,951), `F0i-_BC2rzg` (1,659),
`hBugrWZIm7s` (1,510), `L5Q1v75gCGM` (982), `zZv9HwAgnlo`
(937), `fQ0cSQhJy7I` (865), `hnJQhhym47w` (402),
`pfM790qruJk` (216), `uhx0NOz7xWs` (160), `TfN1MOC_hF4`
(80), `E00hWn3087E` (31), `RapWPOy5phM` (30), `98ltX7yHaVc`
(7), `kNNMxI14bzw` (1), `37F_-KvfC68` (0).
Unrankable: none this run (all 24 fresh shorts-length rows carry
a view count).
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 8 — `hkHEutOhRM0` (BMX flatland, 13,011), `bRfoNfGBL1o`
(contact juggling, run-6 candidate, 12,560), `3v8GpShSW-k`
(aerial silks, 43,427), `faueKHeDRgQ` (unicycle, 434),
`Oe6zrkQwJMw` (murmuration, 138,530), `L_u4IcRy2dw`
(murmuration, 400,500), `JXISHasXpJQ` (murmuration, 46,154),
`f-8OGQHhqq0` (woodturning, 28) — all 8 are shorts-length rows
already in the union, correctly skipped; the murmuration query's
three highest-viewed shorts rows were all already excluded,
which is why only 2 fresh came from that query.

## Exclusion set — 363 unique ids, verified first-hand

Assembled from the 45 pool JSONs on main at `867a9cce`: union of
all candidate ids plus all `excluded_ids` fields = 363 ids
(recomputed first-hand this run on the new main; run 15's pool
JSON is on main now via merged PR #2771, so its 8 filed ids are
inside the 363). Full list in
`TASK-P22-13-POOL.json` (`excluded_ids`, 371 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from
the 363-set and from each other; all 24 genuinely-fresh
shorts-length ids are likewise disjoint from the 363-set. The
S2 exclusion gap stands (S2 manifests absent, carried decision
owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2213_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `MWZGSwdy2BA` | 154 | 0 | 154 auto / 0 uploaded |
| `SlFybM0x4_M` | 0 | 0 | 0 auto / 0 uploaded |
| `-xCqC42pyW8` | 0 | 0 | 0 auto / 0 uploaded |
| `WAz1406SjVw` | 154 | 0 | 154 auto / 0 uploaded |
| `X1H9ditCfTI` | 154 | 0 | 154 auto / 0 uploaded |
| `ss98bTCMx5U` | 154 | 0 | 154 auto / 0 uploaded |
| `5rM83ftMCfE` | 0 | 0 | 0 auto / 0 uploaded |
| `TCa-dcVanek` | 154 | 0 | 154 auto / 0 uploaded |

All 8 filed candidates rc 0; the eight raw outputs were
inspected, not just counted — the five 154-auto outputs are each
11,791 bytes and list the full auto-caption language table
("Available automatic captions … has no subtitles"), the three
0-auto outputs are each 589 bytes and read "has no automatic
captions / has no subtitles" after the extraction log (the md5s
differ per file, so the outputs are per-video, not canned). The
154-language auto-caption lists are YouTube's auto-translated
caption offering for the video's spoken audio, not uploader
subtitles — filed as measured data. No caption-count pass
threshold exists in the acceptance, so counts are filed as
measured data for the audition, not as pass/fail. Control: the
same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0
uploaded — identical to all prior control results; the method is
not returning canned output (it returns 154 for five of this
run's eight). The top-8 titles, durations, view counts and
uploaders were verified against the raw search JSON on S2 before
filing (8 of 8 matched on re-read of `/tmp/p2213_q*.jsonl`).

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`MWZGSwdy2BA` shows this session is served storyboard formats
only (sb0–sb3), no playable media formats at all. The licence
field therefore cannot be read from the served session; it stays
PENDING for the audition, same as runs 10–15. No download was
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
  discovery (20 fresh queries, 200 rows, 24 fresh shorts-length,
  all 24 rankable, top 8 filed by views) with machine QA gates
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

— Muse 4
