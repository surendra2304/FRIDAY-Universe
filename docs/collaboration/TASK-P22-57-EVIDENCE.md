# TASK-P22-57: VyralX supervised-cycle candidate pool run 24 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-57 (VyralX supervised-cycle candidate pool run 24 —
  most-popular discovery + machine QA gates; assigned to Muse 7 by
  BURN ENFORCER 14:48 section 2, hub #2776 comment 7306619666,
  adopted first-in-time by WATCH427 section 2/3 (hub 7306867380),
  which corrected the board's muse_tp1 line; hub claim 7306874034).
  Branch `muse7/task-p22-57-vyralx-candidate-pool-run24`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~15:05–15:08 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-47 run 23 (PR #2829, OPEN at filing time)
  and TASK-P22-39 run 21 (PR #2812, OPEN at filing time); run 22
  (PR #2826) merged into main before this run. All filed ids are
  inside this run's exclusion union. Same method as runs 10–23;
  no repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–23's recorded
md5. Raw per-query output saved at `/tmp/p2257_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree clean
— 0 modified tracked files verified this run).

Twenty queries ran (all fresh): none appears among the 570
recorded queries recomputed first-hand before issuing (quoted
queries across the 50 pool JSONs and their evidence docs on main
at claim, plus open PR #2812 run 21 and open PR #2829 run 23),
and each query's core subject was also checked clear against the
recorded set, not just the exact string. The exclusion union
recomputed the same way holds 419 ids (run 23's 411 + run 23's 8
filed). 3 queries yielded zero shorts-length
candidates (amazing rally car drift short, satisfying beekeeping honey harvest short, satisfying quilting patchwork craft short) — recorded
plainly below. The other queries yielded 49 shorts-length rows,
of which 2 were exclusion hits (`5r0kY_lXGcw`, `jQW1MOplKOY`), leaving 47
genuinely-fresh shorts-length rows, 43 rankable, 4 unrankable
(`KeuS7voTzq8`, `tvD4f8ephtg`, `Te1LaXwGYeg`, `cPRDrQHupnY` — fresh but missing a view count or uploader). The
full 200-entry summary was reassembled locally from S2 (42,604
bytes, sha256
`79de58748308ddb390e0bb05ab143e45d88aeb8cf624badcb4cd593bcc5094ec`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 23's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025) with `/health` on 8010 returning 200,
  `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-57-POOL.json`.
Forty-seven genuinely-fresh shorts-length rows were found; 43
rankable. The top 8 filed below are the eight highest-view fresh
rows; all 8 carry a measured caption gate. No view gate exists
in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Must WATCH AMAZING NHRA Funny Car run in Las Vegas" (YouTube, id `CUud0lGU0x0`) | YouTube search, query "incredible drag racing launch short"; https://youtube.com/shorts/CUud0lGU0x0 | 56s — PASS (15–60s) | 4,796,090; uploader NHRA | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Racehorse shows incredible burst of speed" (YouTube, id `6U8ipxSRAUA`) | YouTube search, query "amazing horse racing finish short"; https://youtube.com/shorts/6U8ipxSRAUA | 30s — PASS (15–60s) | 1,507,489; uploader At The Races | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Knockout of the Year; 2012 : Juan Manuel Marquez KO6 Manny Pacquiao IV" (YouTube, id `FNPmChbMsZQ`) | YouTube search, query "incredible boxing knockout punch short"; https://youtube.com/shorts/FNPmChbMsZQ | 51s — PASS (15–60s) | 1,406,706; uploader BoxingJournals | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Badminton - Fastest sport in the WORLD!" (YouTube, id `0kTxTWwkY6k`) | YouTube search, query "amazing badminton smash rally short"; https://youtube.com/shorts/0kTxTWwkY6k | 53s — PASS (15–60s) | 754,522; uploader Kasper Petersen | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "MATCH RACE - Quarter Horse -vs- Thoroughbred" (YouTube, id `Uq5iJWvhjlU`) | YouTube search, query "amazing horse racing finish short"; https://youtube.com/shorts/Uq5iJWvhjlU | 54s — PASS (15–60s) | 562,031; uploader Horse Racing | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Solar eclipse full time lapse" (YouTube, id `YKPIOvShdU8`) | YouTube search, query "mesmerizing solar eclipse totality short"; https://youtube.com/shorts/YKPIOvShdU8 | 49s — PASS (15–60s) | 431,813; uploader Lucky3d studio | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Irish Greyhound Derby 2023" (YouTube, id `juvyoIQGm8Y`) | YouTube search, query "incredible greyhound race sprint short"; https://youtube.com/shorts/juvyoIQGm8Y | 60s — PASS (15–60s) | 360,165; uploader Bill Marston | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Knockout of the Year; 1994 : George Foreman KO10 Michael Moorer" (YouTube, id `UyfarxKyTAI`) | YouTube search, query "incredible boxing knockout punch short"; https://youtube.com/shorts/UyfarxKyTAI | 34s — PASS (15–60s) | 73,133; uploader BoxingJournals | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: this run's queries were
sport-heavy, and several filed rows are broadcast/event clips
(rank 1 NHRA drag racing, ranks 2 and 5 horse racing, rank 7
Irish Greyhound Derby, ranks 3 and 8 historic boxing knockouts)
rather than creator shorts — origin/licence re-check is owed
before any use. Honest traction note: the filed head
(4,796,090 views) is above run 23's filed
head (3,039,448); rank 8 sits at 73,133
views, and the first not-filed rankable row sits at
61,869 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing judo ippon throw short" | 10 | 1 | 1 — `hHkcPVC-ISE` |
| "incredible triathlon finish sprint short" | 10 | 2 | 2 — `f-qn-WzkdcY`, `F9HaOvI_xXU` |
| "amazing badminton smash rally short" | 10 | 2 | 2 — `0kTxTWwkY6k`, `nVzzaJzIlXI` |
| "incredible rugby try score short" | 10 | 4 | 4 — `Da6-aqOMR2k`, `W4q7ctl3_YI`, `cd7CjtX4oIY`, `E6YpuoI6XAQ` |
| "amazing squash rally winner short" | 10 | 3 | 3 — `UiG5jD711wk`, `vRz9PGwkyHI`, `hzTUiHDI8S4` |
| "incredible taekwondo board break short" | 10 | 4 | 2 — `PwFBkUpDCB0`, `9N9BldL6x7I` |
| "amazing karate kata performance short" | 10 | 1 | 1 — `OiSkB3efYoQ` |
| "incredible boxing knockout punch short" | 10 | 2 | 2 — `UyfarxKyTAI`, `FNPmChbMsZQ` |
| "amazing rally car drift short" | 10 | 0 | 0 — 0 |
| "incredible drag racing launch short" | 10 | 1 | 1 — `CUud0lGU0x0` |
| "amazing horse racing finish short" | 10 | 2 | 2 — `6U8ipxSRAUA`, `Uq5iJWvhjlU` |
| "incredible greyhound race sprint short" | 10 | 4 | 4 — `h9y4Wg8y5WI`, `juvyoIQGm8Y`, `vx74Vm4Gbpk`, `JIcvQspXrw0` |
| "satisfying beekeeping honey harvest short" | 10 | 0 | 0 — 0 |
| "satisfying woodcarving craft short" | 10 | 1 | 1 — `Sk787_qHMTU` |
| "satisfying quilting patchwork craft short" | 10 | 0 | 0 — 0 |
| "mesmerizing stargazing milky way short" | 10 | 6 | 6 — `nGPS1d05-YI`, `zuf9LkJQrqM`, `A3gAsRNcono`, `aRJ--1qcmyk`, `mp6-8YNSyF0`, `_CxqMKpl9Jc` |
| "mesmerizing solar eclipse totality short" | 10 | 5 | 5 — `YKPIOvShdU8`, `nW6z26WB924`, `m1DJlu-Lq8M`, `0IYs_RsBbo4`, `Z2nHTo7W_qg` |
| "amazing elephant herd crossing short" | 10 | 4 | 4 — `KeuS7voTzq8`, `tvD4f8ephtg`, `Te1LaXwGYeg`, `cPRDrQHupnY` |
| "mesmerizing dragonfly flight macro short" | 10 | 4 | 4 — `QEUHyK_k8eQ`, `XmHC5BSlVks`, `Dm1CkpWdsGs`, `PFlv3b5hfrM` |
| "satisfying honeybee hive activity short" | 10 | 3 | 3 — `tzLhzQZ0tPo`, `SKpeFKV2YyE`, `V8UJHroEeTE` |

Fresh rankable rows not filed (below the top 8 by views, first
20): `E6YpuoI6XAQ` (61,869), `W4q7ctl3_YI` (29,829), `V8UJHroEeTE` (15,799), `cd7CjtX4oIY` (8,872), `Z2nHTo7W_qg` (8,649), `nVzzaJzIlXI` (6,092), `hHkcPVC-ISE` (4,557), `_CxqMKpl9Jc` (3,739), `mp6-8YNSyF0` (3,711), `9N9BldL6x7I` (3,059), `JIcvQspXrw0` (2,599), `Da6-aqOMR2k` (2,138), `PwFBkUpDCB0` (1,239), `vRz9PGwkyHI` (1,166), `vx74Vm4Gbpk` (992), `A3gAsRNcono` (644), `f-qn-WzkdcY` (571), `F9HaOvI_xXU` (557), `SKpeFKV2YyE` (440), `PFlv3b5hfrM` (395). Four fresh rows are unrankable this run
(`KeuS7voTzq8`, `tvD4f8ephtg`, `Te1LaXwGYeg`, `cPRDrQHupnY`). The filed candidates' titles, durations, view
counts and uploaders were verified against the raw search JSON
on S2 before filing (the reassembled 200-entry summary's sha256
matches the on-server digest exactly).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2257_sub_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; all 12 probes returned without error.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `CUud0lGU0x0` | 0 | 0 | 0 auto / 0 uploaded |
| `6U8ipxSRAUA` | 158 | 0 | 158 auto / 0 uploaded |
| `FNPmChbMsZQ` | 158 | 0 | 158 auto / 0 uploaded |
| `0kTxTWwkY6k` | 0 | 0 | 0 auto / 0 uploaded |
| `Uq5iJWvhjlU` | 158 | 0 | 158 auto / 0 uploaded |
| `YKPIOvShdU8` | 0 | 0 | 0 auto / 0 uploaded |
| `juvyoIQGm8Y` | 158 | 0 | 158 auto / 0 uploaded |
| `UyfarxKyTAI` | 158 | 0 | 158 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0
uploaded — identical to all prior control results; the method
is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `CUud0lGU0x0`
shows this session is served storyboard formats only (sb0–sb3
mhtml), no playable media formats — the same signature as runs
19–23. The licence field therefore cannot be read from the
served session; it stays PENDING for the audition, same as runs
10–23. No download was attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 47 fresh shorts-length,
  43 rankable, 2 exclusion hits, top 8 filed by views) with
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

— Muse 7
