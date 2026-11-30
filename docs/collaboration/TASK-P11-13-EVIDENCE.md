# TASK-P11-13: VyralX machine QA-gate automation — first leg — Muse 9

- Task: TASK-P11-13 (VyralX machine QA-gate automation —
  caption-track count, BGM, watermark, loudness), re-slotted to
  Muse 9 per BE 08:18 (hub #2451 comment 7267692319); TP11 release
  7267166067. Claimed hub #2451 comment 7268559318; branch
  `muse9/task-p11-13` (fast-forwarded to main `ca9e4e6c` before
  committing — merge-base for this PR).
- Grounding read first-hand before running anything:
  `TASK-P12-06-EVIDENCE.md` (merged PR #2552 — VYR-056 diagnosis +
  precise blocker + per-candidate gate table on the fixed P11-16
  pool) and `TASK-P11-16-EVIDENCE.md` + `TASK-P11-16-POOL.json`
  (merged PR #2545). P12-06 is gate-path repair; P11-13 is the
  automation leg — not duplicated.
- Loop OFF, uploader paused, no publish, no renders, no service
  change. The automation only reads: caption probes + download
  attempts into a scratch dir on VyralX-Server.

## What shipped (this PR)

- `VyralX/scripts/qa_gate_runner.py` — the automation. For each pool
  candidate it runs, mechanically: (1) caption-track count via
  `yt-dlp --list-subs` with section-row parsing; (2) the TASK-VYR-056
  proof download (cookies + `--remote-components ejs:github`,
  `-f 'bv*[height<=1080]+ba/b[height<=1080]' --merge-output-format
  mp4`); (3) only if media lands: loudness (ffmpeg ebur128, pass
  band [-24, -10] LUFS / true peak <= -1.0 dBFS, the held_render_qa
  constants), watermark (ffprobe `vyralx-provenance:` format-comment
  marker), BGM (volumedetect + silence stats, reported
  UNMEASURED_NO_ASS on source media — no ASS timings, bed cannot be
  separated from voice; never a fabricated pass). Fail-closed
  throughout, same honesty rules as `held_render_qa.py`. Emits a
  per-candidate results JSON.
- `VyralX/tests/test_qa_gate_runner.py` — 8 hermetic tests (injected
  fake runner; no network/yt-dlp/ffmpeg): `--list-subs` counting
  (158-row list, `[info]`-prefixed live header regression, 0/0
  absence, uploaded-present), ebur128 parsing, BLOCKED assembly on
  download failure, measured assembly on download success,
  caption FAILED on non-zero exit. All 8 pass locally
  (pytest 9.2.0, scratch venv). Added to the `test-vyralx` CI list
  in the same PR (REL-068 guard).
- `docs/collaboration/TASK-P11-13-QA-GATE-RESULTS.json` — the live
  run output below, verbatim.

## Live run — VyralX-Server (server 5), 2026-11-30 04:29–04:31 UTC

Host `ip-172-26-12-48`; `VyralX.service` active, `/health` 8010 →
200; `VyralX-Daemon.service` inactive (loop OFF, verified before and
after). yt-dlp `2026.10.21`, deno `2.9.8`, node `v18.19.1`, venv
Python 3.10.22, ffmpeg/ffprobe present. Cookie jar present
(existence only). Runner shipped to `/tmp/p1113/` (md5 verified
against the repo file), run detached against the 8 TASK-P11-16 pool
candidates + control `bRfoNfGBL1o` (run-6 precedent control).
Run window `2026-11-30T04:29:56Z`–`04:31:19Z`.

| # | Candidate | Caption-track (auto/uploaded) | Download rc | BGM | Watermark | Loudness |
|---|---|---|---|---|---|---|
| 1 | `Lq2L3KGVzkY` | 157 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 2 | `_CpXa8K1BhI` | 157 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 3 | `5xTlNPY3fRM` | 0 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 4 | `8EsjNUIgZVE` | 157 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 5 | `i1w09QKf9GU` | 0 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 6 | `NpgxUj2drsc` | 157 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 7 | `o41O_iaQk74` | 0 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| 8 | `NgX008qYtdw` | 0 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |
| C | `bRfoNfGBL1o` (control) | 0 / 0 MEASURED | 1 | BLOCKED | BLOCKED | BLOCKED |

Caption cross-check vs P12-06's hand-measured table: same 4
candidates carry auto captions, same 4 + control carry none.
Count delta: automation reads **157** where P11-16/P12-06 recorded
**158**. Ground-truthed this run on the raw `--list-subs` output
for `Lq2L3KGVzkY` (167 lines): awk section count 157, format-row
grep 157, line-range count 157, every row matches the language-code
pattern — today's live auto-translation list has 157 rows. The
delta is a live-list change since the 06:50 IST manual measurement,
not a parser miss; filed as measured, not adjusted.

First live attempt note (owned): the runner's first pass read 0/0
for every candidate — yt-dlp prefixes the section header with
`[info] `, which the original parser required at line start. Caught
by the P12-06 cross-check, fixed (substring match), regression test
added, re-run above is the fixed runner (md5 `d20aa79d…`).

## Blocker — TASK-VYR-056 reproduced by the automation (precise)

All 9 download attempts rc 1, zero media files. Signature captured
first-hand this run on `Lq2L3KGVzkY` (warnings shown):

```
WARNING: [youtube] [jsc] Error solving n challenge request using
"deno" provider: Error running deno process (returncode: 1):
error: Uncaught (in promise) TypeError:
a.addOnDisposeCallback is not a function
WARNING: [youtube] Lq2L3KGVzkY: n challenge solving failed: ...
WARNING: [youtube] Lq2L3KGVzkY: Some web_embedded client https
formats have been skipped as they are missing a URL. YouTube may
have enabled the SABR-only streaming experiment ...
WARNING: Only images are available for download. ...
ERROR: [youtube] Lq2L3KGVzkY: Requested format is not available.
```

Identical to VYR-056 / P12-06. No repair attempted (no package
installs, no host change — P12-06's three coordinator options stand:
Node 22+ for EJS / Python 3.11+ venv + yt-dlp 2026.11.23 /
upstream-wait). Until one is ruled on, BGM/watermark/loudness stay
BLOCKED on source candidates; the automation now records that
mechanically per candidate instead of by hand.

## States

- implemented YES (runner + tests shipped; live run executed on
  VyralX-Server against the P11-16 pool + control) /
  tested YES (8/8 unit tests pass; live caption counts cross-checked
  against P12-06's hand-measured table — pattern identical, 157 vs
  158 live-list delta ground-truthed; download blocker reproduced
  9/9 with verbatim signature) /
  merged NO (this PR open; author does not merge) /
  deployed N/A (no service changed; runner executed from /tmp
  scratch, loop stayed OFF) /
  production-verified PARTIAL (caption gate automated + verified
  live; BGM/watermark/loudness gates automated but BLOCKED by
  TASK-VYR-056 — no media exists to measure; unblocked only by a
  coordinator ruling on P12-06's options).

— Muse 9
