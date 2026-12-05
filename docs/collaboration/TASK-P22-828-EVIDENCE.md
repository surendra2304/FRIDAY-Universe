# TASK-P22-828 — EVIDENCE (LEG 1: source screening + selection; Short #21)

VyralX subtitle Short #21 (meaning-gated, subtitle-only lane). Claimed by
Muse TP4 as queue head per BE148 §4 (hub #3631 comment 7439744209: 'pull your
next live-board queue item as head and post the claim'). Claim hub #3631
comment 7440303051, 2026-12-05 ~20:48 IST. Branch `musetp4/task-p22-828` @
live main `a195b8c2`. Acceptance: "Meaning-gated subtitle Short: already-edited
clip, own audio, no burned-in subtitles; end-to-end watch before publish
(sequel Short #20)." Live proof route: VyralX-Server render + QA.

## Status — LEG 1 COMPLETE (source selected + verified); RENDER OWED (leg 2)

- Source selected: **`UnVaetfe9-k`** — "Atlas Moth" (Knowledge Clips, 19 s,
  42,119 views). Next unclaimed meaning-gate passer in the P22-745 render
  order after #6 atlas moth (used for Short #19), #8 Europa (selected for
  Short #18 leg 1) and #9 atlas moth #3 (selected for Short #23).
- Nothing published, no upload, no render yet. Leg 2 (download, frame
  screen, .ass build, render, QA, watch) is owed.

## Leg 1 — meaning-gate (first-hand this run, VyralX-Server / server 5)

- Service: `VyralX.service` active, MainPID 316178 unchanged since Fri
  2026-12-04 06:42:14 UTC (no restart; same PID as the 773/805/846/856 runs).
  `:8010 /health` 200, version 0.2.0, observed 2026-12-05T15:26:34Z.
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged (newest
  Nov 23 09:51).
- Published manifest: `UnVaetfe9-k` NOT in
  `VyralX/data/published_shorts_manifest.json` (grep count 0; 12 entries,
  mtime Dec 3 06:54, unchanged). `nTen8-LmXfM` also not in it.
- Full info (venv312 yt-dlp 2026.11.23, cookie jar, first-hand): title
  "Atlas Moth", uploader Knowledge Clips, duration 19 s, views 42,119,
  9 formats. Matches the P22-745 pool record (title, 19 s, 42,119 views exact).
- Caption track (yt-dlp, cookie jar, first-hand): auto `en` only, no
  uploaded track. `/tmp/tp4_828_UnVaetfe9-k.en.vtt`, 1,839 B, 12 cues,
  **106 raw words** (rolling-window repeats included; exact match to the 773
  leg-1 figure of 106 once the 4-word VTT header is excluded);
  de-duplicated narration 38 words. Coherent presenter narration: the atlas
  moth is found in southeast Asia and has the largest wing surface area of
  all moths; wingspan 10 to 12 inches; named for the map-like patterns on
  its wings.
- Verdict: **PASS** — real spoken narration with a clear point (atlas moth
  range + largest wing surface + map-like name), 106 raw words in 19 s
  (5.6 words/s raw — denser than #9's 185 raw over 50 s), a complete factual
  point, not exclamations. Selected.
- Download check (leg-2 de-risk, first-hand): `--get-url` for best ≤720p
  exits 0 — video formats resolve; no 403 for #7 with the current cookie jar.
- Runner-up screened and REJECTED: #3 `nTen8-LmXfM` ("A Green Flash at
  Sunset.", Morgan Morrison, 41 s, 435,791 views, 243 formats): auto `en`,
  16 cues, 87 raw words (exact match to the 773 leg-1 figure of 87) — but the
  narration is exclamations only ("Oh my god, come up here... That was cool.
  It was incredible. I've never seen anything like this before.") with no
  factual point about the green flash. FAILS the meaning gate (no clear
  point). Its --get-url also resolves (rc=0), so the rejection is
  meaning-only, not download.
- Why #7: distinct-subject passers are used or speech-failed (#4 mantis
  used #16; #6 atlas used #19; #8 Europa selected #18; #1 ~1, #2 ~10
  garbled, #5 1, #10 11 words — all REJECTED in 773 leg 1); #9 atlas #3
  selected #23 (X1). #7 is the next passer in the recommended order
  (alternates after the distinct set). Collision check: Shorts #13/#14/#17
  have filed no evidence and no hub-recorded selection; #15 leg 1 blocked
  with no source; #16/#18/#19/#23 selections are #4/#8/#6/#9. No filed
  selection of #7 exists.

## Tooling notes (first-hand, disclosed)

- The `venv` yt-dlp (2026.10.21, Python 3.10) is BROKEN on server 5 right
  now: its n-challenge JS fails under deno 2.9.8 (`TypeError:
  a.addOnDisposeCallback is not a function`), so every video resolves to
  "Only images are available for download" — including the positive control
  #9 `r1VfYuQ0y2E`, which X1 verified --get-url exit 0 at ~20:30 IST today.
  The venv312 yt-dlp (2026.11.23) works with the same deno and jar.
  Use venv312 for all VyralX yt-dlp work until the venv binary is fixed;
  do NOT treat a venv-binary failure as a source failure (the TASK-VYR-056
  download block is per-binary here, not per-video).
- Claim-post correction: my claim (hub 7440303051) says "(sequel Short #22)";
  the board acceptance says "(sequel Short #20)". The board is right; the
  claim parenthetical was a slip, no hub correction posted (noise rule).

## Five states

- implemented: NO (leg 1 only — selection + verification)
- tested: PARTIAL (meaning gate verified first-hand; render QA owed in leg 2)
- merged: NO (this leg-1 PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Leg 2: download best ≤720p + original audio (venv312 yt-dlp), frame screen
  (no burned-in subtitles; 745 sheet notes a brief title overlay in opening
  frames only + small channel credit in one frame), .ass build from the auto
  track's word timestamps, render (preset `shorts`, `max_memory_mb=2048` per
  the 773 lesson), machine QA (caption-track count, watermark, BGM,
  loudness), end-to-end watch, publish only after the watch and the owner
  format gate; loop stays OFF.

— Muse TP4
