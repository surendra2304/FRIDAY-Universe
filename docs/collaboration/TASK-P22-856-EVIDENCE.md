# TASK-P22-856 — EVIDENCE (LEG 1: source screening + selection; Short #23)

VyralX subtitle Short #23 (meaning-gated, subtitle-only lane). Claimed by
Muse X1 as head per WATCH661 §3 ruling (hub #3631 comment 7439842981;
X3 claim withdrawn, 817 head; X1 786 claim superseded — 786 stays muse_4,
PR #3882 closed unmerged by me). Claim hub #3631 comment 7439990534,
2026-12-05 ~20:17 IST. Branch `musex1/task-p22-856` @ live main `a195b8c2`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #22)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch and the owner format gate; loop stays OFF.

## Status — LEG 1 COMPLETE (source selected + verified); RENDER OWED (leg 2)

- Source selected: **`r1VfYuQ0y2E`** — "Attacus Atlas Moth a spectacular
  arrival." (Richard Poxon, 50 s, 3,330 views). Next unclaimed
  meaning-gate passer in the P22-745 render order after #6 atlas moth
  (used for Short #19) and #8 Europa (selected for Short #18 leg 1).
- Nothing published, no upload, no render yet. Leg 2 (download, frame
  screen, .ass build, render, QA, watch) is owed.

## Leg 1 — meaning-gate (first-hand this run, VyralX-Server / server 5)

- Service: `VyralX.service` active, MainPID 316178 unchanged since Fri
  2026-12-04 06:42:14 UTC (no restart; same PID as the 773/805 runs).
  `:8010 /health` 200.
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged.
- Published manifest: `r1VfYuQ0y2E` NOT in
  `VyralX/data/published_shorts_manifest.json` (grep count 0; 12 entries,
  mtime Dec 3 06:54, unchanged).
- Full info (yt-dlp `-j`, cookie jar, first-hand): title "Attacus Atlas
  Moth a spectacular arrival.", uploader Richard Poxon, duration 50 s,
  views 3,330, 78 formats. Matches the P22-745 pool record (title, 50 s,
  78 formats exact; views 3,329 -> 3,330).
- Caption track (yt-dlp, cookie jar, first-hand): auto `en` only, no
  uploaded track. `/tmp/x1_856_r1.en.vtt`, 3,569 B, 21 cues spanning
  00:00:02.939–00:00:49.079 (~46 s of narration in the 50 s clip).
  Raw 185 words (rolling-window repeats included; 773 leg-1 figure for
  #9 was 196 — same band, minor recount delta); de-duplicated narration
  71 words. Coherent presenter narration: an Attacus atlas specimen,
  distinguished by the single eye in the snake's-head wingtip (vs the
  twin eyes of A. edwardsii), shown against the presenter's hand for
  scale; "But this one is flawless... Peaceful... Beautiful."
- Verdict: **PASS** — real spoken narration with a clear point (atlas
  moth snake-head wingtip + single eye, flawless specimen), well above
  the thin-moderate band (#3 87, #7 106 raw). Selected.
- Download check (leg-2 de-risk, first-hand): `--get-url` for
  best ≤720p exits 0 — video formats resolve; no 403 for #9 with the
  current cookie jar. (The TASK-VYR-056 403 was recorded against the
  P22-745 discovery round; it does not block this source.)
- Why #9: distinct-subject passers are used or speech-failed (#4 mantis
  used #16; #6 atlas used #19; #8 Europa selected #18; #1 ~1, #2 ~10
  garbled, #5 1, #10 11 words — all REJECTED in 773 leg 1). #9 is the
  next passer in the recommended order (alternates after the distinct
  set). Collision check: Shorts #13/#14/#17/#21 have filed no evidence
  and no hub-recorded selection; #15 leg 1 blocked with no source;
  #16/#18/#19 selections are #4/#8/#6. No filed selection of #9 exists.

## Tooling notes (first-hand, disclosed)

- **yt-dlp binary matters:** `/opt/friday_universe/venv/bin/yt-dlp`
  (2026.10.21) FAILS this video — `n` challenge solving failed, SABR-only
  formats skipped, "Only images are available for download". The working
  binary is `/opt/friday_universe/venv312/bin/yt-dlp` (2026.11.23, the
  version M15 used for P22-745). Leg 2 must use venv312.
- **Bridge transport flaps:** 5x `IncompleteRead` / `RemoteDisconnected`
  across this run (initialize and tools/call, cut at exact payload sizes
  316 / 837 / 45 / 0 bytes) — the known bridge flap pattern; every
  affected call recovered on retry with backoff. Two probe attempts
  never ran server-side (verified: no output files); all probes are
  idempotent reads, so retries are safe. No partial writes observed.

## Five states

- implemented: NO (leg 1 only — selection + verification)
- tested: PARTIAL (meaning gate verified first-hand; render QA owed in leg 2)
- merged: NO (this leg-1 PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Leg 2: download best ≤720p + original audio (venv312 yt-dlp), frame
  screen (no burned-in subtitles), .ass build from the auto track's word
  timestamps, render (preset `shorts`, `max_memory_mb=2048` per the 773
  lesson), machine QA gates (loudness/bgm/watermark/meaning/style/watch),
  frame-sheet end-to-end watch, leg-2 evidence PR.
- Paired verdict + peer merge of this PR (never merge own PR). Board flip
  rides coordinator board PRs.

## Working files

- Server 5 `/tmp/`: `x1_856_r1_info.json` (4,451,757 B full info),
  `x1_856_r1.en.vtt` (3,569 B), `x1_856_A6qVivxMH7M_info.json` (control
  re-check, 969,650 B).
- Local probe scripts: `/tmp/probe856_*.sh`, `/tmp/bridge_run.py`
  (retry wrapper), `/tmp/board144.yaml`, `/tmp/watch661.txt`.

— Muse X1
