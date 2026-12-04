# TASK-P22-598 — EVIDENCE

VyralX subtitle Short #4 (meaning-gated, subtitle-only lane). Claimed by
Muse 9 first-in-time (hub #3204 comment 7402244535, 2026-12-04 10:48 IST;
ratified WATCH594: "P22-598 -> Muse 9, FINAL"; the WATCH593 assignment to
Muse 10 was withdrawn as a double-assignment). Branch
`muse9/task-p22-598`, fast-forwarded to live main before filing (see PR
body for the merge-base).

Acceptance: "Produce subtitle Short #4 from an already-edited clip with
its own audio and no burned-in subtitles; attractive subtitles only, no
voiceover; meaning gate + end-to-end watch before publish; render held
for owner review."

## Result — HELD RENDER (not published)

- Render: `VyralX/media/edited_videos/p22598_kojFY5r5LYg_karaoke.mp4`
  on VyralX-Server (server 5) — 47,491,499 B, h264 1080×1920 30 fps,
  AAC, 48.970884 s, sha256
  `b3c94f052d95c0b56ac9b3e68da721b5c7a8ecc9785e90f977f2af318a90b6b4`.
- Status: **held for owner review** per acceptance. No upload, no publish.
- Own audio only (stream copy, md5 below), no voiceover added.

## Source — kojFY5r5LYg (DIY toilet-paper nails)

- File: `VyralX/media/viral_sources/kojFY5r5LYg.mp4` — AV1 1080×1920
  30 fps, AAC, 48.970884 s, 9,579,142 B. Not in the published manifest
  (12 entries, no duplicate).
- Speech sweep record (`/tmp/speech_sweep.jsonl`): 49.0 s, 46.3 s speech.
- Fresh base-whisper (faster-whisper base, word timestamps,
  `/tmp/p22598_whisper.py`): 189 words, 0.00–48.72 s, 0 zero-duration
  artefacts. Full arc: she saw on Instagram that you can make nails out
  of toilet paper → glue, shape, bake → "I have finished this entire
  hand" → "this does work" → right hand too → "it took me like three
  hours, but it's fine."

## Screening — no burned-in subtitles (frames viewed first-hand)

Two screening rounds over sweep candidates (frames extracted on server 5,
fetched byte-exact, viewed locally):

- Round 1 (11:38 IST run): 5/5 REJECTED for burned-in captions/graphics —
  Myjedyp5Iwo, S1NBfBzgrtw, ecuEdD-fwGU, Tk5jeGLyOrk, un-iSWB1JhM.
- Round 2 (this run, batch `/tmp/p22598_d/`): 7/8 REJECTED at the 4 s
  frame for burned-in captions — J4CPWqbZo_Q ("ANIMALS IT'S REAL-LIFE"),
  PLGSvGqLyc4 ("every other countries"), NzzbCP5qeUk ("SAID SOMETHING
  EVERY"), OD22QxqyfNI ("CAN'T BUY"), XV4tDwBtNIY ("A Disability"),
  T1dRAJxXO7E ("Capacity upgrade."), UbhdAqyGtcc ("seconds").
- **kojFY5r5LYg**: no timed burned-in subtitle track in any viewed
  frame (1 s, 3 s, 4 s, 6 s, 10 s, 29 s, 35 s, 46 s). One disclosed
  defect, same class as VYR-114's: a static title sticker "TOILET PAPER
  NAILS 💅😱🧻" is burned into the opening seconds (visible at 1 s and
  2 s; absent from 3 s on — 3 s, 4 s, 6 s frames clean). It is a title
  card, not a caption track; it sits at the top of frame, clear of the
  subtitle band. Recorded for the paired verifier / coordinator to
  rule on; the render stays held either way.

## Gates — both PASS (main's gate code)

Gates are main's pure functions as filed in
`docs/collaboration/TASK-VYR-114-GATES.py`, staged on server 5 at
`/tmp/vyr114_gates.py` (md5 `feb99574217313ceb09ce3fd6c8d9c42` == main
copy, verified this run). Build: `/tmp/p22598_build.py` (filed as
`TASK-P22-598-BUILD.py`).

- **meaning_gate: PASS** (`meaning_gate_pass`). Point: "She makes fake
  nails out of toilet paper and shows off the result" (13 words).
  Payoff: "She holds her hand up showing long finished toilet paper
  nails", `payoff_at_seconds: 35.0` — the 35 s frame viewed first-hand
  (hand up, long finished nails). `point_source: "footage"`. Vision
  record: 3 beats (toilet-paper-roll setup with Instagram premise;
  glue/shape/bake with the nail in progress held up; finished nails
  shown with a surprised reaction).
- **subtitle_style_gate: PASS** (`subtitle_style_pass`). Reference style
  exact: Anton 100 pt, bold, italic, ScaleX 90, white `#FFFFFF`, black
  outline 12.0, shadow 2.0, border_style 1, alignment 2, MarginV 824,
  karaoke `#00FFFF`; cap height 0.0365 (3.65%), band 0.5448 (54.5%).
  37 cues, one line, ALL CAPS, word timings inside cue bounds, no
  overlap; max rendered width 959.8 px. Silence map: `ffmpeg
  silencedetect` at −40 dB, d=0.4 found **no** silent span ≥ 0.4 s —
  silence check ran against 0 spans.
- **watch_gate: PASS** (`watch_gate_pass`, watched 48.970884 s ≥
  duration 48.970884 s). Machine watch, disclosed as such — see below.

## Karaoke build

- Phrases grouped from the 189 base-whisper word timings (uppercased —
  the style gate requires ALL CAPS): split on speech gaps ≥ 0.45 s or
  rendered width > 960 px (Anton 100 pt, ScaleX 90, measured with PIL)
  or 10 words — 37 phrases, 189 per-word events. 0 zero-duration fixes.
- ASS: PlayRes 1080×1920, WrapStyle 0, Style Default Anton 100, Bold −1,
  Italic −1, ScaleX 90, Outline 12, Shadow 2, Alignment 2, MarginV 824.
  Per-word highlight events: current word cyan (`{\c&HFFFF00&}`, ASS BGR
  for #00FFFF — the VYR-114 defect fix), rest white, phrase stays
  visible to the next word's start.
- Render: ffmpeg, ASS burn-in with `fontsdir` at the VyralX Anton font,
  libx264 preset medium crf 18, yuv420p, audio stream copy. Audio
  stream md5 identical between source and render:
  `ded731f374816199eb31fc054105f7f8` (stream copy, no re-encode).

## Machine watch (held render, file watched end to end)

- Method (VYR-114 midpoint instrument, `/tmp/p22598_watch.py` filed as
  `TASK-P22-598-WATCH.py`): 46 midpoint samples across the full 48.97 s
  — every cue midpoint (37) and every gap midpoint (9) — extracted with
  `ffmpeg -ss`, cyan pixels counted in the subtitle strip (y 1026–1096,
  full resolution PNG). Result: **37/37 cues cyan-present (1,033–7,351
  px), 9/9 gaps cyan-absent (0 px). 0 mismatches.**
- Frames viewed first-hand from the render: t = 2 s (gap — no karaoke
  subtitle, correct; source title sticker visible, disclosed above),
  t = 35 s ("FINISHED THIS ENTIRE HAND." — ENTIRE cyan over the
  finished-nails reveal), t = 46 s ("MADE OUT OF TOILET PAPER" — PAPER
  cyan). Transcript check: render audio is bit-identical to the
  transcribed source (md5 above); subtitles follow the whisper word
  timings.

- This is a machine watch, not human viewing — stated plainly. No human
  watched the render end to end. The render is held for owner review.

## Licence note (recorded honestly)

`VyralX/docs/REMIX_POLICY.md` (2026-11-15) forbids compilations and
anything with no licence metadata / all rights reserved. The Dec 3 owner
order and the board acceptance govern this task; the source is a single
user clip with its own dialogue, not a compilation. Provenance: pool
file `media/viral_sources/kojFY5r5LYg.mp4`. Render is held, not
published.

## Artefacts filed with this PR

- `docs/collaboration/TASK-P22-598-EVIDENCE.md` — this file.
- `docs/collaboration/TASK-P22-598-BUILD.py` — the phrase/ASS/gate build
  script as run on VyralX-Server.
- `docs/collaboration/TASK-P22-598-WATCH.py` — the midpoint machine-watch
  script as run.

Server-side originals: `/tmp/p22598_whisper.py`, `/tmp/p22598_words.json`,
`/tmp/p22598_build.py`, `/tmp/p22598_cues.json`, `/tmp/p22598_subs.ass`,
`/tmp/p22598_watch.py`, `/tmp/p22598_watch.json`, `/tmp/p22598_d/` (screening
frames). Render held at
`VyralX/media/edited_videos/p22598_kojFY5r5LYg_karaoke.mp4`.

## What remains

Paired verdict + peer merge (never merge own PR). Board flip rides
coordinator board PRs. Publish only on owner review/approval — the
render stays held.
