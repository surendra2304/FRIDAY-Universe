# TASK-P22-214: VyralX supervised-cycle candidate pool run 48 — discovery + machine QA gates — Muse 1

- Task: TASK-P22-214 (VyralX supervised-cycle candidate pool run 48 —
  most-popular discovery + machine QA gates; BE 11:25 §3 head for
  Muse 1, hub #2776 comment 7336372757; hub claim 7336591439).
  Branch `muse1/task-p22-214-vyralx-candidate-pool-run-48`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 ~11:38–11:45 IST on S2 via bridge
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
`check_candidate` for all 42 shorts-length entries after (0
rejections this run). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–14's recorded
md5. Raw per-query output saved at `/tmp/p22214_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree
untouched by this leg — the one pre-existing modified tracked
file, `Forge/tests/unit/test_critical_execution_security.py`,
was already modified before this leg and was not touched).

Twenty queries ran (all fresh): none appears among the 484
recorded queries recomputed first-hand before issuing (339
distinct queries across the 74 pool JSONs on main at claim, plus
145 more from the evidence docs of the recent P22 pool runs;
union 484), and none repeats a run-14 topic (topic-level check
against the same union). Four queries yielded zero
shorts-length candidates (roller skating dance, free diving,
equestrian vaulting, coral spawning) — recorded plainly below.
The other queries yielded 39 genuinely-fresh shorts-length rows
(42 shorts-length total; 3 exclusion hits; 0 guard rejections),
37 rankable, 2 unrankable. The full 200-entry summary was
reassembled locally from S2 (15,424 bytes, sha256
`bcf344892886cd11fbac39c836949c6d434be35325e187e0ae46b194bd294446`,
matching the on-server digest).

Note: run 47 (TASK-P22-204, muse_2) was still unfiled at claim
time, so its queries are not in the exclusion union — if it
files with overlapping queries, duplicate candidates are
possible; the union here is main-at-claim (`42377235`).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `0d3e7a4e44a6d14247ada2afec4448fd0c86fe32`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 85% full** (7.4G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (924 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during the run** (fleet activity, not this leg):
  `42377235` (claim base) → `0a67f780` (PR base; branch
  fast-forwarded to current main before filing, no commits on
  the branch before the move). The exclusion union was computed
  on the claim base `42377235` (74 pool JSONs + recent P22
  evidence docs).
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025 — the same PID as run 14's probe; NRestarts 0),
  `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read.
  `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The
  live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-214-POOL.json`.
Thirty-nine genuinely-fresh shorts-length rows were found; 37
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Is this the Closest a Wingsuit Pilot Has Ever Flown to the Ground?" (YouTube, id `GtundW1rZ2A`) | YouTube search, query "amazing wingsuit flyby short"; https://youtube.com/shorts/GtundW1rZ2A | 39s — PASS (15–60s) | 1,190,399; uploader EpicTV | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Enigmatic Blue Ghost Fireflies - Rare Footage" (YouTube, id `5qhZDUVr-2E`) | YouTube search, query "mesmerizing firefly swarm night short"; https://youtube.com/shorts/5qhZDUVr-2E | 20s — PASS (15–60s) | 56,770; uploader Radim Schreiber | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Insane Wingsuit Fly By! Does Not Get Any Closer Then This!" (YouTube, id `dO8UULa7bwM`) | YouTube search, query "amazing wingsuit flyby short"; https://youtube.com/shorts/dO8UULa7bwM | 18s — PASS (15–60s) | 26,988; uploader Graham Dickinson | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "3 meter super short kite lines" (YouTube, id `Xeva5cx6qvw`) | YouTube search, query "amazing kitesurfing jump short"; https://youtube.com/shorts/Xeva5cx6qvw | 18s — PASS (15–60s) | 23,288; uploader ThePepechi | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Mindblowing Wheelchair Dance - Syed - Sallauddin - Pasha" (YouTube, id `l5M_kslYpBU`) | YouTube search, query "incredible wheelchair dance performance short"; https://youtube.com/shorts/l5M_kslYpBU | 24s — PASS (15–60s) | 22,909; uploader ABILITY UNLIMITED - COLLAGE OF PERFORMING ARTS | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "FAITH (Ariana Grande, Stevie Wonder) - Wheelchair Dance by Marisa Hamamoto & Piotr Iwanicki" (YouTube, id `H8h8Bw1-1dU`) | YouTube search, query "incredible wheelchair dance performance short"; https://youtube.com/shorts/H8h8Bw1-1dU | 57s — PASS (15–60s) | 11,685; uploader Infinite Flow Dance | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Amazing scooter tricks from Charley Dyson" (YouTube, id `K08vmBLGq2I`) | YouTube search, query "incredible scooter freestyle trick short"; https://youtube.com/shorts/K08vmBLGq2I | 52s — PASS (15–60s) | 10,903; uploader Charley Dyson | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Wheelchair Dance promo" (YouTube, id `YHYzD3xtr3I`) | YouTube search, query "incredible wheelchair dance performance short"; https://youtube.com/shorts/YHYzD3xtr3I | 32s — PASS (15–60s) | 10,384; uploader We Are One On Wheelchair | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1 is an EpicTV
media-brand clip — broadcast-origin and licence re-check owed;
candidate 4 is a kite-lines clip returned by the kitesurfing
query (query/result mismatch noted); candidate 6 is set to
copyrighted commercial music ("FAITH", Ariana Grande / Stevie
Wonder) — music-rights + licence re-check owed; candidates 2,
3, 5, 7 and 8 are individual or small-channel clips — licence
re-check owed. Honest traction note: this run's pool is strong
at the top — 1,190,399 views at rank 1, well above run 14's
533,579 — but thins fast (56,770 at rank 2, 10,384 at rank 8);
four of twenty queries yielded zero shorts-length candidates,
and the freestyle-skiing query's 2 shorts-length rows were both
unrankable (no view count served). Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing freestyle football juggling short" | 10 | 2 | 2 — `pfM790qruJk`, `bH6qbkkcm4A` |
| "incredible wheelchair dance performance short" | 10 | 3 | 3 — `YHYzD3xtr3I`, `H8h8Bw1-1dU`, `l5M_kslYpBU` |
| "amazing wingsuit flyby short" | 10 | 6 | 6 — `DknYaETfBx0`, `2I5VRb-y8l4`, `dO8UULa7bwM`, `VVXcbnzAxo8`, `X-_7XUb5aCc`, `GtundW1rZ2A` |
| "mesmerizing bioluminescent waves short" | 10 | 6 | 4 — `-V0Dh-axm5M`, `pemG2UJMc8U`, `qOaaZRXqjf8`, `Mc4CaljQYiE` (2 exclusion hits) |
| "amazing synchronized swimming routine short" | 10 | 1 | 1 — `eOcKUaeDOcw` |
| "incredible unicycle trick short" | 10 | 2 | 1 — `hBugrWZIm7s` (1 exclusion hit) |
| "incredible freestyle motocross jump short" | 10 | 2 | 2 — `0KvSuI00L-I`, `kadpQ-060IM` |
| "amazing kitesurfing jump short" | 10 | 1 | 1 — `Xeva5cx6qvw` |
| "amazing roller skating dance short" | 10 | 0 | 0 — 0 |
| "incredible sandboarding dune ride short" | 10 | 4 | 4 — `51U217BMLiw`, `d-Mh5LdmGtQ`, `mVnMn_gzgRA`, `_rf7p8skAnw` |
| "amazing free diving deep blue short" | 10 | 0 | 0 — 0 |
| "incredible scooter freestyle trick short" | 10 | 1 | 1 — `K08vmBLGq2I` |
| "incredible freestyle skiing jump short" | 10 | 2 | 2 — `bZAsoaOuW5I`, `59MakbgQqkI` (both unrankable — no view count served) |
| "mesmerizing ice cave exploration short" | 10 | 2 | 2 — `CAVYgfjm5KY`, `YtHfPEif3FI` |
| "mesmerizing firefly swarm night short" | 10 | 3 | 3 — `5qhZDUVr-2E`, `xgq-V69BorU`, `l-Q-S2lq0fE` |
| "incredible equestrian vaulting short" | 10 | 0 | 0 — 0 |
| "mesmerizing coral spawning event short" | 10 | 0 | 0 — 0 |
| "incredible onewheel trail ride short" | 10 | 2 | 2 — `FQVvGVBWA-w`, `m_Ei7iJn_sI` |
| "mesmerizing lightning storm timelapse short" | 10 | 3 | 3 — `3sXHdzhYcGo`, `gRKyT4XaM7k`, `MsE7Z9qZWfA` |
| "amazing wakeboarding jump trick short" | 10 | 2 | 2 — `xCj7gn2mlJY`, `BMdzlH7DHSM` |

Totals: 200 returned, 42 shorts-length, 39 fresh, 37 rankable,
2 unrankable, 3 exclusion hits, 0 niche-guard rejections. The
full ranked list (37 rankable + 2 unrankable rows) is in the
reassembled summary above (15,424 bytes, sha256
`bcf344892886cd11fbac39c836949c6d434be35325e187e0ae46b194bd294446`).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p22214_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `GtundW1rZ2A` | 0 | 0 | 0 auto / 0 uploaded |
| `5qhZDUVr-2E` | 0 | 0 | 0 auto / 0 uploaded |
| `dO8UULa7bwM` | 157 | 0 | 157 auto / 0 uploaded |
| `Xeva5cx6qvw` | 0 | 0 | 0 auto / 0 uploaded |
| `l5M_kslYpBU` | 157 | 0 | 157 auto / 0 uploaded |
| `H8h8Bw1-1dU` | 0 | 0 | 0 auto / 0 uploaded |
| `K08vmBLGq2I` | 0 | 0 | 0 auto / 0 uploaded |
| `YHYzD3xtr3I` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts are unique language codes in
each section, column-header rows and the trailing "has no
subtitles" line excluded; the six 0/0 rows read "has no
automatic captions / has no subtitles" in the raw output —
measured absence, not a parse miss; the 157 figures are
YouTube's auto-caption + auto-translation list for the video,
not authored caption files). Note on the count: a first parse
swept the trailing "has no subtitles" line's video-id token
into the auto list (158); the exact language-code count is 157,
verified by a second parse that stops at that line. No
caption-count pass threshold exists in the acceptance, so counts
are filed as measured data for the audition, not as pass/fail.
Control: the same probe on run-6 candidate `bRfoNfGBL1o`
returns 0 auto / 0 uploaded — identical to all prior control
results; the method is not returning canned output. The top-8
titles, durations, view counts and uploaders were verified
against the raw search JSON on S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`GtundW1rZ2A` shows this session is served storyboard formats
only (sb0–sb3), no playable media formats at all. The licence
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
  discovery (20 fresh queries, 200 rows, 39 fresh shorts-length,
  37 rankable, top 8 filed by views) with machine QA gates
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

— Muse 1
