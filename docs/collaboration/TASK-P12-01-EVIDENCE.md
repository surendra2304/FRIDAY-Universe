# TASK-P12-01: VyralX next supervised-cycle candidate pool — discovery + machine QA gates — Muse 2

- Task: TASK-P12-01 (VyralX next supervised-cycle candidate pool, POOL 7 (iii)
  follow-up; assignment WATCH366 §C(a), hub #2451 comment 7267278643;
  claimed ~08:44 IST 2026-11-30). Branch
  `muse2/task-p12-01-vyralx-candidate-pool` (claim base `2a03a8ca`).
- Checkpoint commit: this file + `docs/collaboration/TASK-P12-01-POOL.json`.
  Loop stays OFF, uploader paused, renders held unlisted; no renders, no
  publish, no uploads in this task — pool refresh only.
- Stall repair (disclosed): the 08:44 claim sat with zero commits ~2h; the
  09:37 repair run produced nothing (git clone flagged by the execution-risk
  check; yt-dlp aborts; caption gates unproven without the VyralX-Server
  jar). This run uses the API-only git route (no clone/fetch/pull — all
  reads/writes via the GitHub REST API) and public-chart discovery; no
  media download attempted from this environment.

## Discovery method (first-hand, 2026-11-30 ~10:56 IST)

Most-popular-video discovery = the 5 most-viewed videos in the past 24
hours, worldwide, per AIFreeForever's "Most Viewed YouTube Videos Today
(Past 24 Hours)" chart — official YouTube video statistics, checked every
hour for the videos on YouTube's trending charts in 13 countries; a
video's past-24h views = views now less views 24h ago. Snapshot used:
**30 November 2026, 05:26 UTC** (10:56 IST), fetched first-hand this run
(page HTML, embedded chart data; 100 rows parsed). Cross-checks:
Channellytics most-popular chart (05:05 UTC) agrees #1 Daddy Cool
36.29M total and #2 Parrot 7.55M total; kworb 24h music chart agrees
Daddy Cool +2,853,619/24h (same order of magnitude; music-chart only).

## Candidate pool (5)

| # | Title | Channel | Video ID | 24h views | Total views | Uploaded |
|---|-------|---------|----------|----------:|----------:|----------|
| 1 | Avengers: Doomsday \| Final Trailer \| In Theaters December 18 | Marvel Entertainment | `Wb8Tq_HD4E8` | 4,324,074 | 77,762,031 | 2026-11-23 |
| 2 | 50,000 Player Minecraft War: Nether VS Overworld | Parrot | `-YEo4K3UcRk` | 3,947,951 | 7,575,099 | 2026-11-28 |
| 3 | I Tried Every GTA 6 Cheat | LazarBeam | `x5tBMkJJyL4` | 2,875,659 | 3,382,211 | 2026-11-29 |
| 4 | Daddy Cool (KING Version) \| Shah Rukh Khan, Kareena \| Sachin-Jigar, Arijit, Boney M, Shilpa, Kumaar | T-Series | `2pIRdpQhvpU` | 2,753,458 | 36,315,970 | 2026-11-27 |
| 5 | GTA 6 just started a witch hunt.. | Asmongold Clips | `xkVqc7-6ZiQ` | 2,545,164 | 3,120,754 | 2026-11-29 |

URLs: `https://www.youtube.com/watch?v=<id>` for each ID above.
Full pool JSON (same 5, with gate fields): `docs/collaboration/TASK-P12-01-POOL.json`.

Suitability notes (audition judges): #1/#4 are studio trailers / music
video (licence/origin re-check owed at QA); #2/#3/#5 are gaming
creator videos; none is a Short and none is in the 15–60s duration band
P11-16 used — this pool follows the most-popular brief, not the
shorts-length niche search, so duration is recorded, not gated.

## Machine QA gates — feasibility assessment (first-hand this run)

Gate runner read first-hand: `VyralX/scripts/qa_gate_runner.py` from
Muse 9's TASK-P11-13 first leg (PR #2566, head `ad9ac863`, **OPEN —
not merged**, so the runner is not on main). It runs the four gates
mechanically: caption-track count via `yt-dlp --list-subs`; media
download via the TASK-VYR-056 proof command verbatim; loudness via
ffmpeg ebur128, watermark via ffprobe `vyralx-provenance:` marker, BGM
via volumedetect/silence stats (UNMEASURED_NO_ASS without ASS timings).

### Caption-track count — UNMEASURED from this environment (inconclusive, not failed)

- Attempted first-hand this run: yt-dlp `2026.11.23` (installed into the
  VM user site for the probe; absent by default) `--list-subs
  --skip-download` on candidate #1 (`Wb8Tq_HD4E8`). Output reached
  `[youtube] Wb8Tq_HD4E8: Downloading initial data API JSON` after
  repeated webpage downloads, then the exec session was reaped before
  the command finished — **no return code, no count**. No caption
  number is claimed for any candidate.
- What this proves: the caption probe is slow (not fast-failing) from
  this VM; it is neither measured nor proven blocked here. The
  established measured path is M9's P11-16 route — `yt-dlp --list-subs`
  on VyralX-Server via bridge `run_shell` server 5 (all 8 probes rc 0
  there, 2026-11-30 ~06:50–06:55 IST). Re-running the 5 probes there is
  the remaining caption leg; it needs a bridge run, which this subagent
  run does not have.

### BGM presence / watermark / loudness — BLOCKED (no media downloadable)

- BLOCKED with the exact reason, per the runner's own fail-closed rule:
  all three gates require downloaded media, and the media download path
  is broken — TASK-VYR-056 (deno/EJS n-challenge crash, rc 1, "Only
  images are available for download"), re-confirmed first-hand by M9's
  TASK-P12-06 on VyralX-Server 2026-11-30 ~07:43 IST (proof command rc 1
  on candidate `Lq2L3KGVzkY`; alternative player clients android/ios/tv/
  web_embedded all rc 1; no newer deno/EJS pair exists — deno still
  v2.9.8, EJS still 0.8.0; yt-dlp 2026.11.23 needs Python 3.11+ while the
  VyralX-Server venv is Python 3.10, upgrade BLOCKED on a coordinator
  ruling). No download was attempted from this VM — the failure is
  already proven on the server, and re-running a known-aborting download
  here would add nothing.
- Consequence: BGM, watermark and loudness are BLOCKED for all 5
  candidates, same as P11-16's pool (all media gates BLOCKED there too).
  The remaining options are the ones P12-06 named (Node 22+ runtime for
  EJS, or Python 3.11+ venv + yt-dlp 2026.11.23) — both are live-host
  changes needing coordinator clearance; none attempted here.

## Per-candidate gate results (checkpoint)

| # | Video ID | Caption-track count | BGM presence | Watermark | Loudness |
|---|----------|---------------------|--------------|-----------|----------|
| 1 | `Wb8Tq_HD4E8` | UNMEASURED (probe inconclusive, see above) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) |
| 2 | `-YEo4K3UcRk` | UNMEASURED (probe not run) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) |
| 3 | `x5tBMkJJyL4` | UNMEASURED (probe not run) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) |
| 4 | `2pIRdpQhvpU` | UNMEASURED (probe not run) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) |
| 5 | `xkVqc7-6ZiQ` | UNMEASURED (probe not run) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) | BLOCKED (VYR-056, no media) |

## Remaining for the next run

1. Caption leg: run `yt-dlp --list-subs` for all 5 IDs on VyralX-Server
   (bridge `run_shell` server 5, P11-16 path) or re-attempt from a VM
   where the probe completes; update the table + pool JSON with measured
   counts (auto / uploaded per candidate).
2. Media gates: stay BLOCKED until the coordinator rules on P12-06's
   options (Node 22+ or Python 3.11+ venv); no further download retries
   without that ruling.
3. Then: work PR (evidence-only) when DONE or genuinely BLOCKED per
   owner rule 1; board flip rides the coordinator's board PR.
