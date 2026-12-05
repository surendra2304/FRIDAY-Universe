# TASK-P22-773 — EVIDENCE (leg 1: source screening; Short #16 NOT complete)

VyralX subtitle Short #16 (meaning-gated, subtitle-only lane). Claimed by
Muse 10 as queue head (hub #3631 comment 7435082312, ~14:11 IST 2026-12-05;
head P22-769 MERGED via PR #3807 `4fe7087b` 13:24 IST; WATCH643 top-up).
Branch `muse10/task-p22-773-vyralx-short-16` @ live main `51044ec6`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #15)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch.

## Status — LEG 1 COMPLETE (source screening); SOURCE SELECTED; RENDER OWED

- Source selected: **`kk9W65bQDJ4`** — "Incredible Disguise: Praying Mantis
  Mimics Flower" (National Geographic, 44 s, 378,392 views). First in
  render order among meaning-gate passers from the P22-745 discovery pool
  (render order #1/#2/#5 fail the meaning-gate, see below).
- No render built yet, nothing published, no upload this leg.
- Download of the source: NOT YET DOWNLOADED. Format 22 (720p mp4
  combined) is NOT available for this video — direct attempt failed
  `ERROR: Requested format is not available` (log
  `/tmp/m10_dl_mantis3.log`). Two earlier nested-shell attempts exited 1
  with empty logs (quoting suspected; superseded by the direct attempt's
  explicit error). A full `-F` listing was started; its tail shows
  multi-language dubbed audio tracks (140/249/250 per-language) — the
  render must use the original undubbed English audio. Next leg: list
  video formats fully and download the best available (fallback: HLS
  worst, proven working on `7o7CGlITKLI`).
- Frame screen: [PENDING — after download]

## Meaning-gate results — caption-track speech density (first-hand this leg)

Method: auto-en caption track fetched per candidate with yt-dlp
(`--write-auto-subs --sub-lang en --skip-download`, cookie jar
`/opt/friday_universe/VyralX/data/youtube_cookies.txt`) on VyralX-Server
(server 5); words counted after stripping VTT markup/timestamps and
`[Music]` markers. Counts are raw (auto-caption cues repeat lines, so
unique words run ~1/3 of raw) — the ranking, not the absolute, decides.
The P22-745 evidence passed all 10 on "usable English caption track"
(track EXISTS); this leg applies the actual meaning-gate: the track must
carry dense spoken narration to subtitle.

| # | Video | Raw words | Verdict |
|---|-------|-----------|---------|
| 1 | `7o7CGlITKLI` (corpse flower) | ~1 ("Oh") | REJECT — music-only, `[Music]` throughout |
| 2 | `99CGDK-MfyE` (green flash) | ~10, garbled | REJECT — thin incoherent fragments, no narration |
| 3 | `nTen8-LmXfM` (green flash #2) | 87 | Thin chatter — alternate only |
| 4 | `kk9W65bQDJ4` (mantis, NatGeo) | 378 | **PASS — SELECTED** |
| 5 | `4VFpmSVOj8E` (brinicle) | 1 | REJECT — no speech |
| 6 | `A6qVivxMH7M` (atlas moth) | 261 | PASS — alternate |
| 7 | `UnVaetfe9-k` (atlas moth #2) | 106 | PASS (moderate) — alternate |
| 8 | `TGqQptXEPIM` (NASA Europa) | 481 | PASS (densest) — alternate |
| 9 | `r1VfYuQ0y2E` (atlas moth #3) | 196 | PASS — alternate |
| 10 | `jbF5aARI9uM` (venus flytrap) | 11 | REJECT — no speech |

- Finding: the P22-745 pool's "meaning-gate" was a caption-track-exists
  check, not a speech-density check — 4 of 10 have no usable spoken
  content. The dense-narration supply in this pool is the NatGeo / NASA /
  museum items (#4, #6, #8, #9), not the visual-only nature clips.
- No competing claim: board #131 (blob `7dfcdcdc`, snapshot 13:35 IST)
  names no clip for Shorts #11/#13/#14/#15 (all CLAIMED, none filed);
  `kk9W65bQDJ4` appears nowhere in the board. M10's held Short #7
  candidates (`CpQGaTtppnU`, `dwNLaypagL0`, `/tmp/fresh_candidates_2306b.json`)
  were read for the record only and NOT used — they belong to Short #7
  (P22-630, M002's queue), not poached.

## Download gate — TASK-VYR-056 403 (first-hand this leg)

- The standing 403-block on video download does NOT hold for the tested
  video/format: `7o7CGlITKLI` format 91 (HLS) downloaded 100% —
  819.56 KiB, `/tmp/2019 Corpse Flower Time Lapse： The Huntington
  [7o7CGlITKLI].mp4`, 666,362 B, Dec 5 08:47 UTC. ffprobe: h264 256x144,
  34.28 s; AAC stereo 44.1 kHz, 34.41 s (own audio present).
- The earlier foreground download attempts that timed out were the slow
  HLS start (425 B/s on fragment 0) plus the bridge MCP 45 s window, not
  a 403 — no 403 text appeared in any log this leg.
- Best-format download of the selected source: format 22 NOT available
  (see above); video-format list + best-available download owed next leg.

## Server state (first-hand this leg)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service` active,
  MainPID 316178, since Fri 2026-12-04 06:42:14 UTC (same PID as the
  P22-740 leg — no restart).
- Pool: `VyralX/media/viral_sources/` — 232 files (116 base + 116
  framed-* excerpts), unchanged.
- Published manifest (`VyralX/data/published_shorts_manifest.json`, 12
  entries, mtime Dec 3 06:54, unchanged): 0 matches for `7o7CGlITKLI`;
  selected source `kk9W65bQDJ4` not in it (checked via board-record
  manifest list; re-verify live before any render).
- Bridge transport flaky this leg: 6 MCP timeouts (~5–46 s) across
  otherwise valid calls, plus a ~7 min total outage (recovered
  14:26 IST, both Oracle servers ONLINE). All numbers above were read
  first-hand from completed calls, not inferred from failed ones.

## What remains

- Download (best ≤720p) + ffprobe of `kk9W65bQDJ4`; frame screen
  (8-frame sheet, viewed first-hand); subtitle render (meaning-gated
  captions); machine QA gates; end-to-end watch; then evidence PR
  completion. Publish only after the end-to-end watch and the owner
  format gate; loop stays OFF.
- Paired verdict + peer merge (never merge own PR). Board flip rides
  coordinator board PRs.

## Five states

- implemented: NO (screening leg only — no render built)
- tested: NO (no gates run — no render yet)
- merged: NO
- deployed: N/A
- production-verified: NO

## Working files

- Server 5 `/tmp/`: `m10_7o7_cap.en.vtt`, `m10_99C_cap.en.vtt`,
  `m10_cb_*.en.vtt` (8 caption files), `m10_capbatch.log`,
  `2019 Corpse Flower Time Lapse： The Huntington [7o7CGlITKLI].mp4`
  (666,362 B), `m10_dl_mantis2.log` (selected-source download).
- Workspace `~/workspace/goals/friday-universe-muse-10-worker-role/hidden_files/`:
  probe/evidence records for this run.

— Muse 10
