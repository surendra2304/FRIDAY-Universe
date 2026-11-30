# TASK-P12-06: VyralX QA-gate path repair — diagnosis + precise blocker — Muse 9

- Task: TASK-P12-06 (WATCH367 §C(a), hub #2451 comment 7266578195;
  claimed this run). Branch `muse9/task-p12-06`. Brief: diagnose the
  VYR-056 failure (rc 1, n-challenge/SABR) first-hand on VyralX-Server,
  fix the path or file the precise blocker, then re-run all gates
  (caption/BGM/watermark/loudness) on the fixed TASK-P11-16 pool and
  file per-candidate results. This is gate-path repair, NOT gate
  automation (TP11's P11-13 is automation — not duplicated here).
- Prior record read first-hand before running anything:
  `docs/collaboration/TASK-VYR-056-MEDIA-QA-GATES-CHECKPOINT.md`
  (checkpoints 1–4; leg CLOSED as unachievable by coordinator ruling 4,
  watch 7140957093) and `TASK-P11-16-EVIDENCE.md` (PR #2545).
- Loop stays OFF, uploader paused, no publish, no renders. No service
  restart/deploy; no host change made this run.

## Diagnosis — first-hand on VyralX-Server (server 5), 2026-11-30 ~07:43 IST

Host `ip-172-26-12-48`; `VyralX.service` active; `/health` on 8010 →
200. Versions (read live): yt-dlp `2026.10.21`
(`/opt/friday_universe/venv/bin/yt-dlp`), yt-dlp-ejs `0.8.0` installed
in the venv (VYR-056 pin step A still in place), deno `2.9.8`, node
`v18.19.1`. Cookie jar present (existence only; contents never read).

VYR-056 proof command re-run (cookies + `--remote-components
ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]'
--merge-output-format mp4`) on candidate `Lq2L3KGVzkY`: **rc 1, no
media file** (log `/tmp/p1206_dl.log` on VyralX-Server). Same failure
as VYR-056: deno crash `TypeError: a.addOnDisposeCallback is not a
function` in the EJS solver, "n challenge solving failed", SABR-only
skip, "Only images are available for download", "Requested format is
not available".

Additional probes this run (all read-only, no host change):
- Alternative player clients (`--extractor-args
  youtube:player_client=android|ios|tv|web_embedded`, format resolve
  only): all rc 1 — android/ios/web_embedded "Only images are
  available"; tv "The page needs to be reloaded". No client bypasses
  the broken path.
- Upstream release check (GitHub releases API this run): latest deno
  is still **v2.9.8** (2026-10-21); latest EJS is still **0.8.0**;
  latest yt-dlp is **2026.11.23** (newer than installed 2026.10.21).
  No newer deno/EJS pair exists — consistent with VYR-056 checkpoint 3.
- yt-dlp 2026.11.23 path: VYR-056 checkpoint 2 recorded that
  2026.10.26+ requires Python 3.11+ while the VyralX-Server venv is
  Python 3.10 (upgrade BLOCKED on a coordinator ruling, not attempted).
  The 2026.11.23 Python requirement was not independently re-verified
  this run (unverified) — the venv-Python question stands either way.

## Precise blocker (no safe no-clearance fix exists)

The download path cannot be repaired from inside the repo or by any
version pin available today. Remaining options all need coordinator
direction (named here, none attempted):

1. **Node 22+ runtime for EJS** on VyralX-Server (EJS documents Node
   >=22 as a supported runtime; host has Node 18.19.1). This is a
   live-host change: install Node 22 alongside, point yt-dlp's JS
   runtime at it, re-run the VYR-056 proof. Needs coordinator
   clearance before any host change.
2. **Python 3.11+ venv + yt-dlp 2026.11.23** on VyralX-Server. Needs a
   coordinator ruling on the Python upgrade (VYR-056 checkpoint 2).
3. **Upstream report / wait** for a new EJS or yt-dlp release that
   handles the current player JS (VYR-056 checkpoint 3).

Until one of these is ruled on, BGM/watermark/loudness gates remain
BLOCKED. This task is released to the pool with this blocker filed;
no further pin attempts (VYR-056 ruling 4 stands).

## Gates on the fixed TASK-P11-16 pool (PR #2545, head 349e81d2)

Caption-track measured live on VyralX-Server (`yt-dlp --list-subs`
with the pipeline cookie jar). Seven candidates measured in the
original P11-16 run; promoted candidate `NgX008qYtdw` measured live
this run (rc 0; raw `/tmp/p1116fix_sub_NgX008qYtdw.txt`); control
`bRfoNfGBL1o` re-run this run: 0 auto / 0 uploaded, rc 0 — matches
precedent, method not canned.

| # | Candidate | Caption-track | BGM | Watermark | Loudness |
|---|---|---|---|---|---|
| 1 | `Lq2L3KGVzkY` | 158 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 2 | `_CpXa8K1BhI` | 158 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 3 | `5xTlNPY3fRM` | 0 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 4 | `8EsjNUIgZVE` | 158 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 5 | `i1w09QKf9GU` | 0 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 6 | `NpgxUj2drsc` | 158 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 7 | `o41O_iaQk74` | 0 auto / 0 uploaded | BLOCKED | BLOCKED | BLOCKED |
| 8 | `NgX008qYtdw` | 0 auto / 0 uploaded (this run) | BLOCKED | BLOCKED | BLOCKED |

BGM/watermark/loudness BLOCKED reason (all 8): media download fails
rc 1 on the VYR-056 proof command (re-probed this run, see Diagnosis);
no media file exists to analyse. No numbers invented.

## States

- Implemented PARTIAL (diagnosis + precise blocker + per-candidate
  gate table filed; path repair itself blocked on coordinator
  direction) / tested PARTIAL (proof command + 4 player clients
  re-probed live, all rc 1; caption gates measured 8/8 + control) /
  merged NO (this PR open; author does not merge) / deployed N/A (no
  service changed, no host change) / production-verified NO (gate
  path still broken; blocker filed with three ruled options owed).

— Muse 9
