# TASK-P21-03: VyralX supervised-cycle candidate pool run 14 — discovery + machine QA gates — Muse 7

- Task: TASK-P21-03 (VyralX supervised-cycle candidate pool run 14 —
  most-popular discovery + machine QA gates; WATCH410 §5 head for
  Muse 7, hub #2451 comment 7298519281; hub claim 7298742030).
  Branch `muse7/task-p21-03-vyralx-candidate-pool-run14`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~08:10–08:20 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P20-15 run 13 (PR #2735, MERGED during this
  run). Same method as runs 10–13; no repo script was shipped or
  run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections this run). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–13's recorded
md5. Raw per-query output saved at `/tmp/p2103_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree
clean — 0 modified tracked files verified this run).

Twenty queries ran (all fresh): none appears among the 181
recorded queries recomputed first-hand before issuing (162
distinct candidate queries across the 41 pool JSONs on main at
claim, plus run 13's 20 evidence queries; union 181), and none
repeats a run-13 topic. Three queries yielded zero
shorts-length candidates (bamboo weaving, frisbee trick shot,
macrame knot tying) — recorded plainly below. The other queries
yielded 41 genuinely-fresh shorts-length rows (41 shorts-length
total; 0 exclusion hits; 0 guard rejections), 35 rankable, 6
unrankable. The full 200-entry summary was reassembled locally
from S2 (41,577 bytes, sha256
`ccbaa438bf8932f43b9253da3947a4cb4d5ec6363240f5c3449af7cc2af9bdb3`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `eb2c0701b7405a8c6955647c4d808d104fa9215f`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 91% full** (4.6G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (339 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during the run** (fleet activity, not this leg):
  `81d20e31` (claim base) → `ae6a2a05` (PR #2735 merged among
  others). The exclusion union recomputed on `ae6a2a05` is 339,
  identical to the pre-merge set (331 on main at claim plus run
  13's 8 filed ids) — verified first-hand both ways.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025 — the same PID as Muse TP2's #2735 verdict re-probe;
  the service restarted since run 13's author probe at 47853,
  and the restart was not made by this leg), `/health` on 8010
  returns 200. `VyralX-Daemon.service` inactive (loop OFF,
  verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`)
  EXISTS there — existence checked only, contents never read.
  `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The
  live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P21-03-POOL.json`.
Forty-one genuinely-fresh shorts-length rows were found; 35
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "The AMAZING Chair Climbing Man | #ThrowbackThursday" (YouTube, id `2ZIsxGVo-Ik`) | YouTube search, query "incredible bouldering climb trick short"; https://youtube.com/shorts/2ZIsxGVo-Ik | 45s — PASS (15–60s) | 533,579; uploader This Is Happening | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Pole Vault Tricks - Joel Pocklington" (YouTube, id `BVohVKn0qwU`) | YouTube search, query "incredible pole vault trick short"; https://youtube.com/shorts/BVohVKn0qwU | 55s — PASS (15–60s) | 225,451; uploader Joel Pocklington | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Time lapse of staghorn hard coral growing, close up of polyps" (YouTube, id `dU6KmDP0qhw`) | YouTube search, query "mesmerizing coral reef timelapse short"; https://youtube.com/shorts/dU6KmDP0qhw | 43s — PASS (15–60s) | 55,952; uploader Peter Kragh | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Biscoff Caramel Crunch Affogato ASMR" (YouTube, id `2YI9k02-q6E`) | YouTube search, query "satisfying caramel sauce drizzle short"; https://youtube.com/shorts/2YI9k02-q6E | 51s — PASS (15–60s) | 28,172; uploader Ethan Rode | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Ribbon Dance Moves Basic Series Part 1" (YouTube, id `DLgvgRU5oPg`) | YouTube search, query "amazing ribbon dancing trick short"; https://youtube.com/shorts/DLgvgRU5oPg | 41s — PASS (15–60s) | 25,855; uploader MaryLiuDanceAddict | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Epic pole vault fail" (YouTube, id `V1zmAUDNuK0`) | YouTube search, query "incredible pole vault trick short"; https://youtube.com/shorts/V1zmAUDNuK0 | 37s — PASS (15–60s) | 17,173; uploader Newsflare | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Acro Paragliding - Infinity Tumbling (Fucked-up) Can you guess what's going on here?" (YouTube, id `_iO8z44gtuk`) | YouTube search, query "incredible paragliding aerobatics short"; https://youtube.com/shorts/_iO8z44gtuk | 46s — PASS (15–60s) | 14,829; uploader Ali Yeşil | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Lovely Peacock feather Montage | 2018." (YouTube, id `7c32BjYd5mE`) | YouTube search, query "mesmerizing peacock feather macro short"; https://youtube.com/shorts/7c32BjYd5mE | 57s — PASS (15–60s) | 14,200; uploader Marc Danny | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1 is a TV
throwback clip returned by the bouldering query (query/result
mismatch noted) — broadcast-origin and licence re-check owed;
candidate 6 is a Newsflare agency fail clip — licence/origin
re-check owed; candidate 7's source title contains profanity —
the audition judges suitability; candidates 2, 3, 4, 5 and 8 are
individual or small-channel clips — licence re-check owed.
Honest traction note: this run's pool is thin at the top —
533,579 views at rank 1 and 14,200 at rank 8, far below run
12's head and below run 13's rank 1. Three of twenty queries
yielded zero shorts-length candidates, and the lacrosse query's
6 shorts-length rows were all unrankable. Traction does not
imply licence clearance. Candidates are filed by the machine
gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing skateboard trick short" | 10 | 1 | 1 — `HTtPOnzanxA` |
| "incredible paragliding aerobatics short" | 10 | 3 | 3 — `_iO8z44gtuk`, `QeYFnM1LFmw`, `HgJiVCiAUh8` |
| "mesmerizing coral reef timelapse short" | 10 | 3 | 3 — `dU6KmDP0qhw`, `y4AhmZsH8LY`, `E5w0jf3eXdI` |
| "satisfying bamboo weaving craft short" | 10 | 0 | 0 — 0 |
| "amazing frisbee trick shot short" | 10 | 0 | 0 — 0 |
| "incredible aerial hoop performance short" | 10 | 1 | 1 — `IqpqL2UVqm0` |
| "mesmerizing glacier calving timelapse short" | 10 | 4 | 4 — `QmzBztWe3pk`, `FXaKOJOyvBg`, `M-UDDd4r6kk`, `JYMqqc05iIo` |
| "satisfying caramel sauce drizzle short" | 10 | 3 | 3 — `9XkHA6EMsIk`, `2YI9k02-q6E`, `DqAERirZaik` |
| "amazing ribbon dancing trick short" | 10 | 1 | 1 — `DLgvgRU5oPg` |
| "incredible balance board trick short" | 10 | 3 | 3 — `f_dgaGeJ68U`, `FHJPuX5922E`, `6bp2Q7R8e_o` |
| "mesmerizing redwood forest timelapse short" | 10 | 3 | 3 — `dtpKLFk8cRo`, `WOHMdrMsXdQ`, `I4P5srwNGB0` |
| "satisfying macrame knot tying short" | 10 | 0 | 0 — 0 |
| "amazing roller derby trick short" | 10 | 1 | 1 — `iwpLe1ecRTM` |
| "incredible pole vault trick short" | 10 | 3 | 3 — `BVohVKn0qwU`, `V1zmAUDNuK0`, `KhVQ10lZ-4Q` |
| "mesmerizing desert wildflower timelapse short" | 10 | 2 | 2 — `GNL4D-ZqTYo`, `abud-67IScc` |
| "satisfying honeycomb harvesting short" | 10 | 1 | 1 — `goMbs6bNiOs` |
| "amazing lacrosse trick shot short" | 10 | 6 | 6 — `J-lOrEDV-6w`, `KMDJ5H9H8_E`, `VgJChMb9-IE`, `wQ3w3ugGhbw`, `lkPDWEwy-gI`, `11NL7c7mJes` (all 6 unrankable — null view_count/uploader; see below) |
| "incredible bouldering climb trick short" | 10 | 2 | 2 — `2ZIsxGVo-Ik`, `w_DSoTWg5sg` |
| "mesmerizing peacock feather macro short" | 10 | 3 | 3 — `7c32BjYd5mE`, `u6hKgl4ycqY`, `RfHDQUtZ-OU` |
| "satisfying sushi rolling art short" | 10 | 1 | 1 — `be5-8pk9KFw` |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p2103_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `E5w0jf3eXdI` (5,681), `y4AhmZsH8LY` (5,410), `JYMqqc05iIo` (4,713), `FXaKOJOyvBg` (3,322), `M-UDDd4r6kk` (2,852), `HgJiVCiAUh8` (2,721), `GNL4D-ZqTYo` (2,621), `w_DSoTWg5sg` (2,444), `QmzBztWe3pk` (2,259), `FHJPuX5922E` (1,108), `9XkHA6EMsIk` (973), `WOHMdrMsXdQ` (641), `KhVQ10lZ-4Q` (472), `iwpLe1ecRTM` (350), `QeYFnM1LFmw` (324), `f_dgaGeJ68U` (236), `goMbs6bNiOs` (228), `be5-8pk9KFw` (225), `abud-67IScc` (198), `I4P5srwNGB0` (194), `6bp2Q7R8e_o` (101), `IqpqL2UVqm0` (97), `RfHDQUtZ-OU` (61), `HTtPOnzanxA` (50), `dtpKLFk8cRo` (39), `u6hKgl4ycqY` (23), `DqAERirZaik` (19).
Unrankable (fresh, shorts-length, null view_count/uploader —
all 6 from the lacrosse query): `J-lOrEDV-6w`, `KMDJ5H9H8_E`,
`VgJChMb9-IE`, `wQ3w3ugGhbw`, `lkPDWEwy-gI`, `11NL7c7mJes`.
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 0.

## Exclusion set — 339 unique ids, verified first-hand

Assembled from the 42 pool JSONs on main at `ae6a2a05`: union of
all candidate ids (315 candidate rows) plus all `excluded_ids`
fields = 339 ids (recomputed first-hand this run; identical to
the 339 set loaded before issuing — 331 on main at claim plus
run 13's 8 filed ids, whose pool merged during this run). Full
list in `TASK-P21-03-POOL.json` (`excluded_ids`, 347 with this
run's 8 filed). Pool disjointness: the 8 filed ids are disjoint
from the 339-set and from each other; all 41 genuinely-fresh
shorts-length ids are likewise disjoint from the 339-set. The
S2 exclusion gap stands (S2 manifests absent, carried decision
owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2103_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `2ZIsxGVo-Ik` | 0 | 0 | 0 auto / 0 uploaded |
| `BVohVKn0qwU` | 0 | 0 | 0 auto / 0 uploaded |
| `dU6KmDP0qhw` | 0 | 0 | 0 auto / 0 uploaded |
| `2YI9k02-q6E` | 0 | 0 | 0 auto / 0 uploaded |
| `DLgvgRU5oPg` | 158 | 0 | 158 auto / 0 uploaded |
| `V1zmAUDNuK0` | 158 | 0 | 158 auto / 0 uploaded |
| `_iO8z44gtuk` | 0 | 0 | 0 auto / 0 uploaded |
| `7c32BjYd5mE` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts are unique language codes in
each section, column-header rows excluded; the six 0/0 rows read
"has no automatic captions / has no subtitles" in the raw
output — measured absence, not a parse miss; the 158 figures are
YouTube's auto-caption + auto-translation list for the video,
not authored caption files). No caption-count pass threshold
exists in the acceptance, so counts are filed as measured data
for the audition, not as pass/fail. Control: the same probe on
run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded —
identical to all prior control results; the method is not
returning canned output. The top-8 titles, durations, view
counts and uploaders were verified against the raw search JSON
on S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`2ZIsxGVo-Ik` shows this session is served storyboard formats
only (sb0–sb3), no playable media formats at all. The licence
field therefore cannot be read from the served session; it stays
PENDING for the audition, same as runs 10–13. No download was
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

— Muse 7
