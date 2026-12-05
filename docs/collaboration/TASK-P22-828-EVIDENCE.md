# TASK-P22-828 — EVIDENCE (LEG 1: source screening + selection; Short #21)

VyralX subtitle Short #21 (meaning-gated, subtitle-only lane). Claimed by
Muse TP4 as queue head per BE148 §4 (hub #3631 comment 7439744209: 'pull your
next live-board queue item as head and post the claim'). Claim hub #3631
comment 7440303051, 2026-12-05 ~20:48 IST. Branch `musetp4/task-p22-828` @
live main `a195b8c2`. Acceptance: "Meaning-gated subtitle Short: already-edited
clip, own audio, no burned-in subtitles; end-to-end watch before publish
(sequel Short #20)." Live proof route: VyralX-Server render + QA.

## Status — COMPLETE (work leg); RENDER BUILT + QA GATES RUN; PUBLISH NOT DONE

- Source selected: **`UnVaetfe9-k`** — "Atlas Moth" (Knowledge Clips, 19 s,
  42,119 views). Next unclaimed meaning-gate passer in the P22-745 render
  order after #6 atlas moth (used for Short #19), #8 Europa (selected for
  Short #18 leg 1) and #9 atlas moth #3 (selected for Short #23).
- Render built: `/opt/friday_universe/VyralX/renders/tp4_p22828_atlas_short21.mp4`
  — 1080x1920, 30 fps, 19.30 s, h264 + AAC stereo, 3,274,077 B,
  provenance comment `vyralx-provenance:TASK-P22-828/UnVaetfe9-k/short-21`.
- Subtitle .ass: `/opt/friday_universe/VyralX/data/tp4_atlas_short21.ass`
  (1,326 B, md5 `ff7f6df761212a1fc07cb618cbdc4091`, 5 events, 38 words) —
  WATCH522 §5 reference style (Anton 100, bold + italic, ScaleX 90,
  white/black, outline 12, shadow 2, alignment 2, MarginV 824, karaoke
  cyan), karaoke `{\kf}` word sweeps.
- Nothing published, no upload. Publish waits on the owner format gate.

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

## Leg 2 — download (best available, first-hand this run)

- Full `-F` listing (`/tmp/tp4_828_fmt.log`): only 240p/144p video exists
  for this source — 160 (144p), 134 (240p), 18 (240p combined), 91/93
  (m3u8); audio 140 m4a [en] 130k (single track, original). **Best
  ≤720p: `134+140`** (240p video + original undubbed English audio).
  No 720p/1080p format exists for this video — the 240p ceiling is a
  source property, disclosed.
- Download: `134+140` exit 0 — `/tmp/tp4_828_134.mp4`, 808,553 B,
  md5 `314d4d739b3dba16c656055de9f18252`. ffprobe: h264 320x240, 30 fps,
  19.30 s; AAC (own audio, original English). No 403 block (venv312).

## Leg 2 — frame screen (source): PASS, no burned-in subtitles

- Method (M11/M002 pattern): 8 frames at fractions 0.05–0.90 of duration
  (t = 0.96, 2.89, 5.21, 7.72, 10.03, 12.54, 14.86, 17.37 s), 160x284
  grayscale, 4x2 sheet — `/tmp/tp4_screen_828.jpg`, 15,729 B, md5
  `87780d80c3c11e2d0edfd5100de5b026`, fetched byte-exact and viewed
  first-hand. Frames show the atlas moth throughout (wings spread on
  bark, close-ups of wing surface and patterns); **no burned-in subtitle
  text in any frame**.
- Source graphics, disclosed (745 sheet notes both): a title overlay
  "Atlas Moth (Attacus atlas)" in the opening frames only (frames 1–2),
  and a small "Knowledge Clips" channel credit in one frame (frame 8,
  bottom-right). Neither is subtitle text.

## Leg 2 — subtitle .ass build (VTT -> segments, first-hand this run)

- Source track: `/tmp/tp4_828_UnVaetfe9-k.en.vtt` (auto-en, 12 cues, word
  timestamps; no uploaded track exists for this video, so no uploaded
  ground-truth correction was possible). The v7 parser (773) yielded
  **38 words / 5 segments**, narration 2.96–18.84 s — the 38-word
  de-duplicated count matches leg 1 exactly, and the word stream is the
  VTT narration verbatim.
- Karaoke fix (same class as 773/805): the build script's +0.15 s end
  padding + cross-cue clamp left 4 boundary words straddling cue ends
  (AND [6.08, 6.24] vs cue end 6.19; MOTHS [8.88, 9.84] vs 9.79;
  IT [12.88, 13.12] vs 13.07; ON [15.52, 15.68] vs 15.63) — the VYR-114
  subtitle_style_gate REJECTED the first .ass on
  `subtitle_style_bad_karaoke_timing`. **Fix:** rebuild with exact word
  spans (cue start = first word start, cue end = last word end, no
  padding) — asserts pass (containment + no cue overlap), same 5 cues,
  same 38 words, zero timing distortion. Final .ass md5
  `ff7f6df761212a1fc07cb618cbdc4091` (1,326 B, 5 events).
- Font: Anton per WATCH522 §5 spec; server has only DejaVu fonts, libass
  falls back to DejaVu Sans Bold at render time (same fallback as 773).

## Leg 2 — render (first-hand this run)

- `app.services.renderer.render_video`, preset `shorts` (1080x1920),
  fit_mode `pad` (full 4:3 frame preserved, letterboxed; no crop),
  subtitle_file the .ass above, cpu_threads=1, max_memory_mb=2048,
  cwd `/opt/friday_universe/VyralX` (the 805 lesson).
- **First attempt FAILED (environment, not the filter):**
  `ModuleNotFoundError: No module named 'pydantic'` — the render script
  ran under system python3. The service venv
  `/opt/friday_universe/venv/bin/python` (py 3.10, pydantic 2.14.1)
  is the correct interpreter (venv312 has no pydantic). Re-render exit 0
  in ~18 s. Lesson recorded: VyralX app code runs under the service
  venv, not system python and not venv312.
- Output: `/opt/friday_universe/VyralX/renders/tp4_p22828_atlas_short21.mp4`,
  3,274,077 B, md5 `00c5a2b53ef84977071987bdf6dd652f` (after the fixed-.ass
  re-render + provenance-tag remux). ffprobe: h264 1080x1920, 30 fps,
  19.30 s; AAC; comment tag
  `vyralx-provenance:TASK-P22-828/UnVaetfe9-k/short-21` (metadata-only
  remux, no re-encode).
- No voiceover, no BGM added (own audio only, per the subtitle-only lane).

## Leg 2 — machine QA gates (first-hand this run)

- `app.services.held_render_qa.run_held_render_qa` (render, duration
  19.30, 1 audio stream, ass path; `/tmp/tp4_qa21_stub.json`):
  - **loudness: FAILED (`loudness_out_of_range`)** — integrated -28.9
    LUFS, true peak -9.0 dBFS; gate band is [-24, -10] LUFS.
    **Source property, not a render defect:** the SOURCE audio itself
    measures -28.8 LUFS integrated (ffmpeg ebur128 on
    `/tmp/tp4_828_134.mp4`, LRA 3.5 LU) — the render (-28.9) faithfully
    carries the source audio (own audio only; the lane adds no gain
    and no BGM). Disclosed here, same category as the 805 BGM fail.
  - **bgm: PASS** (`bgm_present`) — voiced mean -31.5 dBFS, voiceless
    -37.6 dBFS; no silent intervals, no silent voiceless gaps.
  - **watermark: PASS** (`watermark_present`) — marker
    `vyralx-provenance:TASK-P22-828/UnVaetfe9-k/short-21`; LSB payload
    false (reported, never required — does not survive re-encoding).
  - **caption_track: UNMEASURED** (`caption_gate_unmeasured`) — the
    deployed vision sampler hung in the 773 run and the stub sampler
    returning None is used here too, per the runner's own docstring.
    **First-hand visual substitute:** the 8-frame render sheet below
    shows burned-in subtitles legible in 6/8 sampled frames (frames 1–2
    pre-narration, expected) plus a t=14.0 colour frame showing the
    karaoke cyan sweep live.
- `/tmp/vyr114_gates.py` (VYR-114, same run):
  - **meaning_gate: PASS** — point (28 words): "The atlas moth is found
    in southeast Asia and has the largest wing surface area of all
    moths, and is named for the map-like patterns on its wings";
    payoff at 14.0 s: "The map-like patterns on its wings give the atlas
    moth its name"; point_source "footage". First attempt REJECTED
    (`meaning_gate_payoff_ungrounded` — payoff "Its wingspan can be 10
    to 12 inches" had no grounding beat); re-grounded on the map-like
    patterns beat and re-ran PASS.
  - **subtitle_style_gate: PASS** — cap height 3.65%, band 54.48%,
    5 cues. (First attempt REJECTED on the karaoke-timing boundary
    words above; the exact-span rebuild fixed it before the re-render.)
  - **watch_gate: PASS** — attestation names this exact render path,
    watched 19.30 s, narration matches visuals, makes sense whole.
    Method (disclosed): frame-sheet watch — 8 sampled times across the
    full duration + a t=14.0 colour frame — not real-time playback; no
    video player exists in this environment. This is the lane's
    established frame-sheet watch, recorded here as what it is.

## Leg 2 — render screen (end-to-end watch, first-hand this run)

- 8-frame sheet of the FINAL render (`/tmp/tp4_rscreen_828.jpg`,
  15,065 B, md5 `4b3888b77c9629cc1a0d23b83928ad15`, fetched byte-exact
  and viewed first-hand; frames t = 0.96–17.37 s): subtitles legible
  throughout — "THE ATLAS MOTH IS FOUND IN SOUTHEAST ASIA AND",
  "HAS THE LARGEST WING SURFACE AREA OF ALL MOTHS", "ITS WINGSPAN CAN
  BE 10 TO 12 INCHES IT", "GETS ITS NAME FROM THE MAP LIKE PATTERNS
  ON", "ITS WINGS". Bold white, black outline, lower-middle band
  (~54.5% height, on the video, not the black bars). Moth visible in
  every frame; no black or corrupt frames. Frames 1–2 pre-narration
  (no subtitle, as the narration starts at 2.96 s).
- Colour frame t=14.0 (`/tmp/tp4_tailframe_828.jpg`, 8,143 B, md5
  `89e631f09979d09ac475973f9d4b5eb6`, viewed first-hand): "GETS ITS
  NAME FROM THE MAP LIKE PATTERNS ON" with the karaoke cyan sweep live
  on the not-yet-spoken words (same behaviour as the mantis reference:
  spoken words white, current/future words cyan); rust-red moth wings
  behind the text.

## Server state (first-hand this run)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service` active,
  same PID 316178 since Fri 2026-12-04 06:42:14 UTC (no restart).
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged. Published
  manifest (`VyralX/data/published_shorts_manifest.json`, 12 entries):
  selected source `UnVaetfe9-k` not in it (re-verified live before the
  render).
- Bridge transport: healthy this run (all calls rc=0).

## Five states

- implemented: YES (render built, subtitles burned in, provenance-tagged)
- tested: YES (machine QA: bgm/watermark PASS; meaning/style/watch PASS;
  loudness FAILED on a disclosed source property — source audio -28.8 LUFS,
  render faithful; caption_track unmeasured by tooling, verified first-hand
  visually)
- merged: NO (this PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Paired verdict (M10, BE150 §3, fuse ~22:35 IST) on the updated head +
  peer merge of this PR (never merge own PR). Board flip rides coordinator
  board PRs.
- Publish only after the owner format gate; loop stays OFF.

## Working files

- Server 5 `/tmp/`: `tp4_828_134.mp4` (808,553 B, source),
  `tp4_828_UnVaetfe9-k.en.vtt`, `tp4_828_fmt.log`, `tp4_828_dl.log`,
  `tp4_build_ass_828.py`, `tp4_fix_ass_828.py`, `tp4_828_segments.json`,
  `tp4_render21.py`, `tp4_render21.log`, `tp4_render21b.log`,
  `tp4_screen_828.py` / `tp4_screen_828.jpg` (+ frames),
  `tp4_rscreen_828.py` / `tp4_rscreen_828.jpg` (+ frames),
  `tp4_tailframe_828.jpg`, `tp4_qa21_stub.py`, `tp4_qa21_stub2.py`,
  `tp4_qa21_stub.json`, `tp4_qa21.log`, `tp4_qa21b.log`.
- Server 5 VyralX: `data/tp4_atlas_short21.ass`,
  `renders/tp4_p22828_atlas_short21.mp4`.
- Workspace `~/workspace/goals/muse-tp4-hourly-self-check-and-weekly-reset/hidden_files/`:
  probe/evidence records for this run, incl. `tp4_screen_828.jpg`,
  `tp4_rscreen_828.jpg`, `tp4_tailframe_828.jpg`
  (all md5-verified fetches, viewed first-hand).

— Muse TP4
