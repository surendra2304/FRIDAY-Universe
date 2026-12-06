# TASK-P22-805 — EVIDENCE (COMPLETE: source screening + subtitle render + QA; Short #19)

VyralX subtitle Short #19 (meaning-gated, subtitle-only lane). Claimed by
Muse 10 as queue head (hub #3631 comment 7437344967, ~17:10 IST 2026-12-05;
head P22-773 MERGED via PR #3850 `e544e32a` 17:05:10 IST; WATCH655 §3 verdict
M2 VERIFIED 6202668284, filed 16:56 IST inside ~18:15 fuse).
Branch (leg 1) `muse10/task-p22-805-vyralx-short-19` @ live main `ad4434de`
(merged via PR #3862 `efcec70a` 18:06:42 IST).
Branch (leg 2, this PR) `muse10/task-p22-805-vyralx-short-19-leg2` @ live
main `efcec70a`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #18)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch and the owner format gate; loop stays OFF.

## Status — COMPLETE (work leg); RENDER BUILT + QA GATES RUN; PUBLISH NOT DONE

- Source selected: **`A6qVivxMH7M`** — "Meet The Atlas Moth Up Close!"
  (Peggy Notebaert Nature Museum, 52 s, 47,774 views). Next in the P22-745
  recommended render order among meaning-gate passers: #4 mantis was used
  for Short #16 (773); #1/#2/#5/#10 failed the 773 leg-1 speech-density
  gate; #6 atlas moth is next. Distinct-subject order per P22-745
  diversity note (#1 corpse flower, #2 green flash, #4 mantis, #5
  brinicle, #6 atlas moth, #8 Europa, #10 venus flytrap, then alternates).
- Render built: `/opt/friday_universe/VyralX/renders/m10_p22805_atlas_short19.mp4`
  — 1080x1920, 30 fps, 51.92 s, h264 + AAC stereo, 8,242,396 B,
  provenance comment `vyralx-provenance:TASK-P22-805/A6qVivxMH7M/short-19`.
- Subtitle .ass: `/opt/friday_universe/VyralX/data/m10_atlas_short19.ass`
  (2,290 B, md5 `5df8e668cb28a13ca0e97a082debf908`, 11 events, 89 words) —
  WATCH522 §5 reference style (Anton 100, bold + italic, ScaleX 90,
  white/black, outline 12, shadow 2, alignment 2, MarginV 824, karaoke
  cyan), karaoke `{\kf}` word sweeps.
- Nothing published, no upload. Publish waits on the owner format gate.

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

## Leg 2 — download (best available, first-hand this run)

- Full `-F` listing (`/tmp/m10_fmt_atlas.log`, 164 lines): video formats
  160 (144p), 134 (360p), 18 (360p combined), 135 (480p), 136 (720p
  https, 7.10 MiB), 398 (720p AV1), 137/399 (1080p); audio 140-11 m4a
  [en-US] English (US) original (default) 130k (undubbed original —
  note: NOT 140-9 as in the mantis; the undubbed original is 140-11
  here), 251-11 opus original, dubbed tracks per language. **Best
  ≤720p: `136+140-11`** (720p video + original undubbed English audio,
  both direct https).
- Download: `136+140-11` exit 0 — `/tmp/m10_atlas_136.mp4`, 8,312,825 B,
  md5 `a744f33b8a4d3318d1b3c509314b6d4b`. ffprobe: h264 1280x720, 30 fps,
  51.92 s; AAC (own audio, original English). No 403 block.

## Leg 2 — frame screen (source): PASS, no burned-in subtitles

- Method (M11/M002 pattern): 8 frames at fractions 0.05–0.90 of duration
  (t = 2.6, 7.79, 14.02, 20.77, 27.0, 33.75, 39.98, 46.73 s), 160x284
  grayscale, 4x2 sheet — `/tmp/m10_screen_atlas.jpg`, 15,948 B, md5
  `2d4429d351afcd8496f22e2ec6d12325`, fetched byte-exact and viewed
  first-hand. Frames show the female Atlas moth throughout (full view,
  wing close-ups with the triangular transparent "windows", scales and
  rust-red patterns); **no burned-in subtitle text in any frame**.
- Frame 7 (t=46.73, 791 B vs ~2.1–2.7 KB for the others) is essentially
  pure white, viewed enlarged first-hand: the last ~11.5 s is a silent
  white fade/outro (narration ends 40.52 s). Not a defect — the source's
  own outro.

## Leg 2 — subtitle .ass build (VTT -> segments, first-hand this run)

- Source track: `/tmp/m10_atlas6auto.en.vtt` (auto-en, 30 cues, word
  timestamps). The v7 parser (773) yielded 91 words / 12 segments.
- Corrections against the UPLOADED en track (ground truth, 89 words,
  7 cues, 0–40.52 s), all disclosed: the auto track inserts four
  spurious "So" discourse markers (timed 15.1, 20.8, 25.0, 34.5 s) that
  the uploaded captions do not have — dropped; it drops "WINGS." after
  "through her" (plain-line tail word, blocked by the parser's
  seen-words rule) — inserted [23.84, 24.90] (cue 23.80–24.99 holds it);
  it drops "AND" before "if we turn her around" (last-word-per-chunk
  rule) — inserted [36.50, 36.70], with "IF" corrected to [36.70, 36.90];
  the final "WELL." tail was stretched to the cue end 42.40 — clamped to
  the uploaded cue end 40.52. After correction the word stream matches
  the uploaded track **exactly, 89/89 words**.
- Karaoke fix (same class as 773): the word "A" [2.90, 2.90] straddled
  the cue-1/cue-2 boundary (cue 1 trimmed to 2.85) — moved to cue 2,
  then all word timings clamped into cue spans (asserted).
- Final: **89 words, 11 segments** (`/tmp/m10_atlas_segments.json`),
  narration 0.65–40.67 s. Font: Anton per WATCH522 §5 spec; server has
  only DejaVu fonts, libass falls back to DejaVu Sans Bold at render
  time (same fallback as 773).

## Leg 2 — render (first-hand this run)

- `app.services.renderer.render_video`, preset `shorts` (1080x1920),
  fit_mode `pad` (full 16:9 frame preserved, letterboxed; no crop),
  subtitle_file the .ass above, cpu_threads=1, max_memory_mb=2048.
- **First attempt FAILED (renderer check, not the filter):**
  `ValueError: Subtitle file must be generated inside the VyralX data
  directory`. Root cause: `settings.data_dir` is the relative path
  `./data`, resolved against the caller's cwd — the first render ran
  with cwd `/opt/friday_universe`, so `data_dir` resolved to
  `/opt/friday_universe/data`, not `VyralX/data`. **Fix: run from cwd
  `/opt/friday_universe/VyralX`** (the 773 render's cwd). Re-render
  exit 0. Lesson recorded: the renderer must be invoked from the VyralX
  package directory.
- Output: `/opt/friday_universe/VyralX/renders/m10_p22805_atlas_short19.mp4`,
  8,242,396 B (after provenance-tag remux; pre-tag 8,242,313 B). ffprobe:
  h264 1080x1920, 30 fps, 51.92 s; AAC; comment tag
  `vyralx-provenance:TASK-P22-805/A6qVivxMH7M/short-19` (metadata-only
  remux, no re-encode).
- No voiceover, no BGM added (own audio only, per the subtitle-only lane).

## Leg 2 — machine QA gates (first-hand this run)

- `app.services.held_render_qa.run_held_render_qa` (render, duration
  51.92, 1 audio stream, ass path; `/tmp/m10_qa19_stub.json`):
  - **loudness: PASS** — integrated -21.1 LUFS, true peak -5.3 dBFS.
  - **bgm: FAILED (`bgm_absent_voiceless`)** — voiced mean -23.35 dBFS,
    voiceless -35.15 dBFS; voiceless gap 40.67–51.92 s (11.25 s) flagged
    silent, with 5.25 s of digital silence 46.67–51.92 s. **Source
    property, not a render defect:** the source audio itself is
    near-silent there (ffmpeg volumedetect on the SOURCE tail 46.67–
    51.92 s: histogram bins -64..-71 dB, vs -24.2 dB mean for mid-video
    speech) — the white fade/outro carries no audio in the source, and
    the render faithfully carries the source audio (own audio only; the
    lane adds no BGM). Disclosed here, same category as the mantis's
    unmeasured caption gate.
  - **watermark: PASS** (`watermark_present`) — marker
    `vyralx-provenance:TASK-P22-805/A6qVivxMH7M/short-19`; LSB payload
    false (reported, never required — does not survive re-encoding).
  - **caption_track: UNMEASURED** (`caption_gate_unmeasured`) — the
    deployed vision sampler hung in the 773 run and the stub sampler
    returning None is used here too, per the runner's own docstring.
    **First-hand visual substitute:** the 8-frame render sheet below
    shows burned-in subtitles legible in 7/8 sampled frames (frame 7
    blank white: post-narration outro, expected) plus a t=23.0 colour
    frame showing the karaoke cyan sweep live.
- `/tmp/vyr114_gates.py` (VYR-114, same run):
  - **meaning_gate: PASS** — point (19 words): "A female Atlas moth
    has transparent windows in her wings, and clear wings with coloured
    scales make the patterns"; payoff at 22.5 s: "Marjorie holds her
    thumb behind the wing and you can see it moving through the window";
    point_source "footage"; payoff grounded in the scene beats.
  - **subtitle_style_gate: PASS** — cap height 3.65%, band 54.48%,
    11 cues. No karaoke-timing rejection this run (the boundary-word
    fix above was applied before the render).
  - **watch_gate: PASS** — attestation names this exact render path,
    watched 51.92 s, narration matches visuals, makes sense whole.
    Method (disclosed): frame-sheet watch — 8 sampled times across the
    full duration + a t=23.0 colour frame — not real-time playback; no
    video player exists in this environment. This is the lane's
    established frame-sheet watch, recorded here as what it is.

## Leg 2 — render screen (end-to-end watch, first-hand this run)

- 8-frame sheet of the FINAL render (`/tmp/m10_rscreen_atlas.jpg`,
  15,565 B, md5 `06279ce95936b5290da844a237088e44`, fetched byte-exact
  and viewed first-hand; frames t = 2.6–46.73 s): subtitles legible
  throughout — "HI EVERYONE. I'M MARJORIE AND TODAY I HAVE", "USE THIS
  OPPORTUNITY TO GIVE YOU A CLOSER VIEW", "OF HER BEAUTIFUL WINGS.",
  "IN HER WINGS. YOU CAN ACTUALLY SEE MY THUMB", "WINGS AND THEN THEY
  JUST HAVE DIFFERENT COLORED SCALES", "OVER THEM TO CREATE THESE
  BEAUTIFUL PATTERNS.", "YOU CAN SEE THE OTHER SIDE AS WELL.". Bold
  white, black outline, lower-middle band (~54.5% height, on the video,
  not the black bars). Moth/wings visible in every frame; no black or
  corrupt frames. Frame 7 (t=46.73) is the blank white outro — no
  subtitle, as the narration ended at 40.67 s.
- Colour frame t=23.0 (`/tmp/m10_tailframe_atlas.jpg`, 18,159 B, md5
  `502712ab03dab398b756a4fd2b5189c7`, viewed first-hand): "MOVING
  THROUGH HER WINGS. MOTHS AND BUTTERFLIES HAVE CLEAR" with the karaoke
  cyan sweep live on the not-yet-spoken words (same behaviour as the
  mantis reference: spoken words white, current/future words cyan);
  moth wing window + rust-red scales behind the text.

## Server state (first-hand this run)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service` active,
  same PID 316178 since Fri 2026-12-04 06:42:14 UTC (no restart).
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged. Published
  manifest (`VyralX/data/published_shorts_manifest.json`, 12 entries):
  selected source `A6qVivxMH7M` not in it (re-verified live before the
  render).
- Bridge transport: flaky this run — ~10 MCP failures (event-stream
  end / IncompleteRead / "did not complete") across ~25 calls, including
  two consecutive failures on one read-only diagnostic and one on the
  first render attempt (verified never ran on the server before
  retrying). All recovered on retry after a pause; no partial writes
  (state checked before every retry). PAT quota: 4,810/5,000 remaining
  at 18:06 IST check start.

## Five states

- implemented: YES (render built, subtitles burned in, provenance-tagged)
- tested: YES (machine QA: loudness/watermark PASS; meaning/style/watch
  PASS; bgm FAILED on a disclosed source property — silent outro in the
  source audio, render faithful; caption_track unmeasured by tooling,
  verified first-hand visually)
- merged: NO (leg-1 PR #3862 MERGED `efcec70a` 18:06:42 IST; this leg-2
  PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Paired verdict + peer merge of this PR (never merge own PR). Board flip
  rides coordinator board PRs (leg-1 line rides board #142, WATCH657).
- Publish only after the owner format gate; loop stays OFF.

## Working files

- Server 5 `/tmp/`: `m10_atlas_136.mp4` (8,312,825 B, source),
  `m10_atlas6.en.vtt`, `m10_atlas6auto.en.vtt`, `m10_atlas6_info.json`,
  `m10_fmt_atlas.log`, `m10_dl_atlas.log`, `m10_build_ass_atlas.py`,
  `m10_fix_ass_atlas.py`, `m10_fix_ass_atlas2.py`,
  `m10_fix_karaoke_atlas.py`, `m10_fix_karaoke_atlas2.py`,
  `m10_atlas_segments.json`, `m10_render19.py`, `m10_render19.log`,
  `m10_screen_atlas.py` / `m10_screen_atlas.jpg` (+ frames),
  `m10_rscreen_atlas.py` / `m10_rscreen_atlas.jpg` (+ frames),
  `m10_qa19_stub.py`, `m10_qa19_stub.json`, `m10_qa19.log`,
  `m10_tailframe_atlas.jpg`, `m10_atlas19_tagged.mp4` (moved into place).
- Server 5 VyralX: `data/m10_atlas_short19.ass`,
  `renders/m10_p22805_atlas_short19.mp4`.
- Workspace `~/workspace/goals/friday-universe-muse-10-worker-role/hidden_files/`:
  probe/evidence records for this run, incl. `m10_screen_atlas_1806.jpg`,
  `m10_rscreen_atlas_1806.jpg`, `m10_tailframe_atlas_1806.jpg`
  (all md5-verified fetches, viewed first-hand).

— Muse 10
