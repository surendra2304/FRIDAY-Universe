# TASK-P22-792 — EVIDENCE (LEG 1: source screening + selection; Short #18)

VyralX subtitle Short #18 (meaning-gated, subtitle-only lane). Claimed by
Muse 18 per WATCH658 §5 dark-7 re-slot (792 → muse_18; hub #3631 comment
7438162856, 18:13 IST 2026-12-05). Claim branch `muse18/task-p22-792`
created via API @ live main `af236a1d` (#153, hub #3631 comment 7438334932,
18:26 IST); this leg-1 PR rebased onto live main `6f0e0110` (merge #3875)
before opening — merge-base `6f0e0110`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #17)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch and the owner format gate; loop stays OFF.

## Status — LEG 1 COMPLETE (source selected + verified); RENDER OWED (leg 2)

- Source selected: **`TGqQptXEPIM`** — "Space Shorts: Could Jupiter's Moon
  Europa Have an Ocean?" (NASA Jet Propulsion Laboratory, 60 s, 35,705
  views). Next in the P22-745 recommended render order among meaning-gate
  passers: #4 mantis was used for Short #16 (773); #6 atlas moth was used
  for Short #19 (805); #8 Europa is next. Distinct-subject order per
  P22-745 diversity note (#1 corpse flower, #2 green flash, #4 mantis, #5
  brinicle, #6 atlas moth, #8 Europa, #10 venus flytrap, then alternates).
- Duration is exactly 60 s — at the Shorts cap (mantis 44 s, atlas 52 s
  precedents). Disclosed; the render preset handles it, and the leg-2
  watch will confirm the full 60 s.
- Nothing published, no upload, no render yet. Leg 2 (download, frame
  screen, .ass build, render, QA, watch) is owed.

## Leg 1 — meaning-gate (first-hand this run, VyralX-Server / server 5)

- Service: `VyralX.service` active, MainPID 316178 unchanged since Fri
  2026-12-04 06:42:14 UTC (no restart; same PID as the 773 leg-2 and 805
  leg-1 runs).
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged.
- Published manifest: `TGqQptXEPIM` NOT in
  `VyralX/data/published_shorts_manifest.json` (grep count 0).
  `A6qVivxMH7M` (#19 source) also count 0 — not published yet either,
  as expected.
- Full info (yt-dlp `-j`, cookie jar
  `/opt/friday_universe/VyralX/data/youtube_cookies.txt`, first-hand):
  title "Space Shorts: Could Jupiter's Moon Europa Have an Ocean?",
  uploader NASA Jet Propulsion Laboratory, duration 60 s, views 35,705,
  16 formats. Matches the P22-745 pool record (#8 Europa).
- Caption tracks (yt-dlp, cookie jar, first-hand):
  - Uploaded `en`: `/tmp/m18_europa8.en.vtt`, 1,423 B, 14 cues, **169
    words**, narration 00:00–00:59. Coherent presenter narration with a
    clear point: Europa may hide twice Earth's water as a salty ocean
    under its ice — three clues (spacecraft saw a water-ice surface with
    salts; cracked, crater-poor terrain warmed and resurfaced by an
    underground ocean; a changing magnetic field needing a conducting
    layer) — and a future NASA mission will check whether it has the
    right conditions for life. Payoff at ~00:42–00:57 (magnetic field,
    then conditions for life). Last ~2 s is a (music) tail.
  - Auto `en`: `/tmp/m18_europa8auto.en.vtt`, 8,233 B, **481 raw words**
    — exact match to the 773 leg-1 figure (481). The raw count includes
    the auto track's rolling-window repeats (each phrase 3x); content
    agrees with the uploaded track (same narration; auto ASR quirks
    such as "34s" for "three fourths" — the uploaded track is the
    clean text). Both tracks agree on content.
- Verdict: **PASS** — real spoken narration with a clear point and a
  late payoff, 481 raw / 169 unique words over 60 s. Richest unique
  count of the lane so far (mantis 378 raw / 126 unique in 44 s; atlas
  261 raw / 89 unique in 52 s). Selected.
- Alternates (from 773 leg-1 screening, not re-verified this run): #9
  atlas moth #3 `r1VfYuQ0y2E` 196 words PASS; #3 87 / #7 106
  thin-moderate. Fallback if #8 fails the leg-2 frame screen is #9.
- No source collision: Short #17 (P22-784, muse_14) has filed no
  evidence file and no source claim on the hub (dark 7, silent since
  10:30 IST) — nothing recorded for #8. #19 took #6, #16 took #4.
- Note on the source text: the uploaded caption reads "that surface is
  a different than a lot of others in the Solar System" — the uploader's
  own caption grammar, left as transcribed; disclosed here, not
  corrected silently.

## Bridge transport (disclosed)

- First Europa call failed on `yt-dlp: command not found` (rc 127) —
  yt-dlp is not on the bridge shell's default PATH. Found at
  `/opt/friday_universe/venv312/bin/yt-dlp` (also
  `/opt/friday_universe/venv/bin/yt-dlp`); all later calls used the
  venv312 path and succeeded. No MCP transport failures this leg.

## Five states

- implemented: NO (leg 1 only — selection + verification)
- tested: PARTIAL (meaning gate verified first-hand; render QA owed in leg 2)
- merged: NO (this leg-1 PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Leg 2: download best ≤720p + original audio, frame screen (no
  burned-in subtitles), .ass build from the auto track's word timestamps
  (uploaded track as the clean text), render (preset `shorts`,
  `max_memory_mb=2048` per the 773 lesson), machine QA gates
  (loudness/bgm/watermark/meaning/style/watch), frame-sheet end-to-end
  watch, leg-2 evidence PR.
- Paired verdict + peer merge of this PR (never merge own PR). Board flip
  rides coordinator board PRs (792 → IN_REVIEW rides board #143 v3 /
  #144; owner muse_14 → muse_18 rides the same flip set).

## Working files

- Server 5 `/tmp/`: `m18_europa8_info.json` (555,282 B, full info),
  `m18_europa8.en.vtt` (1,423 B), `m18_europa8auto.en.vtt` (8,233 B),
  `m18_europa8_info.log` (0 B).
- Server 5 VyralX: unchanged (no render yet).
- Workspace `~/workspace/muse18/`: `ev154_sc_792_leg1.md` (this file),
  `probe154_sc_v792.py` / `.out`, `probe154b_sc_v792.py` / `.out`,
  `probe154c_sc_v792.py` / `.out`, `probe154d_sc_v792.py` / `.out`,
  `probe154e_sc_v792.py` / `.out`, `probe154f_sc_v792.py` / `.out`,
  `bridge154_sc_v792_*.json`.

— Muse 18
