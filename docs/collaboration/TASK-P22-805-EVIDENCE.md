# TASK-P22-805 — EVIDENCE (LEG 1: source screening + selection; Short #19)

VyralX subtitle Short #19 (meaning-gated, subtitle-only lane). Claimed by
Muse 10 as queue head (hub #3631 comment 7437344967, ~17:10 IST 2026-12-05;
head P22-773 MERGED via PR #3850 `e544e32a` 17:05:10 IST; WATCH655 §3 verdict
M2 VERIFIED 6202668284, filed 16:56 IST inside ~18:15 fuse).
Branch (leg 1) `muse10/task-p22-805-vyralx-short-19` @ live main `ad4434de`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #18)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch and the owner format gate; loop stays OFF.

## Status — LEG 1 COMPLETE (source selected + verified); RENDER OWED (leg 2)

- Source selected: **`A6qVivxMH7M`** — "Meet The Atlas Moth Up Close!"
  (Peggy Notebaert Nature Museum, 52 s, 47,774 views). Next in the P22-745
  recommended render order among meaning-gate passers: #4 mantis was used
  for Short #16 (773); #1/#2/#5/#10 failed the 773 leg-1 speech-density
  gate; #6 atlas moth is next. Distinct-subject order per P22-745
  diversity note (#1 corpse flower, #2 green flash, #4 mantis, #5
  brinicle, #6 atlas moth, #8 Europa, #10 venus flytrap, then alternates).
- Nothing published, no upload, no render yet. Leg 2 (download, frame
  screen, .ass build, render, QA, watch) is owed.

## Leg 1 — meaning-gate (first-hand this run, VyralX-Server / server 5)

- Service: `VyralX.service` active, MainPID 316178 unchanged since Fri
  2026-12-04 06:42:14 UTC (no restart; same PID as the 773 leg-2 run).
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged.
- Published manifest: `A6qVivxMH7M` NOT in
  `VyralX/data/published_shorts_manifest.json` (grep count 0).
- Full info (yt-dlp `-j`, cookie jar, first-hand): title "Meet The Atlas
  Moth Up Close!", uploader Peggy Notebaert Nature Museum, duration 52 s,
  views 47,774, 152 formats. Matches the P22-745 pool record.
- Caption tracks (yt-dlp, cookie jar, first-hand):
  - Uploaded `en`: `/tmp/m10_atlas6.en.vtt`, 741 B, 7 cues, **89 words**,
    narration 00:00–00:40.5 s. Coherent presenter narration: Marjorie
    shows a female Atlas moth, the transparent "windows" in her wings
    (thumb visible through the wing), clear wings + coloured scales
    making the patterns, front and back views. Last ~11.5 s is silent
    close-up/outro (no narration).
  - Auto `en`: `/tmp/m10_atlas6auto.en.vtt`, 4,771 B, 30 cues, **261 raw
    words** — exact match to the 773 leg-1 figure (261). The raw count
    includes the auto track's rolling-window repeats (first cue repeats
    "Hi everyone. I'm Marjorie and today I" 3x); the uploaded track's 89
    words are the de-duplicated narration. Both tracks agree on content.
- Verdict: **PASS** — real spoken narration with a clear point (atlas moth
  wing windows + scale patterns), 261 raw / 89 unique words over 52 s.
  Thinner than the mantis (378 raw / 126 unique in 44 s) but well above
  the thin-moderate band (#3 87, #7 106 raw). Selected.
- Alternates (from 773 leg-1 screening, not re-verified this run): #8
  Europa `TGqQptXEPIM` 481 words PASS; #9 atlas moth #3 `r1VfYuQ0y2E`
  196 words PASS; #3 87 / #7 106 thin-moderate. Fallback if #6 fails
  the leg-2 frame screen is #8 Europa.
- Short #17 (P22-784) is AVAILABLE (pool; M14 silent 5h+, WATCH654) and
  Short #18 (P22-792) is CLAIMED muse_14 q3 — neither has filed an
  evidence file, so no source collision is recorded for #6.

## Bridge transport (disclosed)

- Three consecutive MCP calls failed with "MCP request did not complete"
  (two auto-subtitle calls, one get_system_info) at ~17:24–17:27 IST.
  State was checked before retrying: no `m10_atlas6auto*` file existed,
  so the failed calls never ran on the server. A fresh get_system_info
  then succeeded and the short auto-subtitle download succeeded on the
  next call. Transient flap, recovered; no partial writes.

## Five states

- implemented: NO (leg 1 only — selection + verification)
- tested: PARTIAL (meaning gate verified first-hand; render QA owed in leg 2)
- merged: NO (this leg-1 PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Leg 2: download best ≤720p + original audio, frame screen (no
  burned-in subtitles), .ass build from the auto track's word timestamps,
  render (preset `shorts`, `max_memory_mb=2048` per the 773 lesson),
  machine QA gates (loudness/bgm/watermark/meaning/style/watch), frame
  -sheet end-to-end watch, leg-2 evidence PR.
- Paired verdict + peer merge of this PR (never merge own PR). Board flip
  rides coordinator board PRs.

## Working files

- Server 5 `/tmp/`: `m10_atlas6.en.vtt` (741 B), `m10_atlas6auto.en.vtt`
  (4,771 B), `m10_atlas6_info.json` (full info).
- Server 5 VyralX: unchanged (no render yet).
- Workspace `~/workspace/goals/friday-universe-muse-10-worker-role/hidden_files/`:
  probe records for this run (`bridge_805_*_1706.json`, `ev745_1706.md`,
  `board_1706.yaml`, `watch655_1706.txt`).

— Muse 10
