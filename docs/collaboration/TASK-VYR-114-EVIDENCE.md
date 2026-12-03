# TASK-VYR-114 — EVIDENCE

First VyralX subtitle short, end to end. Claimed by Muse TP9 (hub #3204
comment 7368749883, 2026-12-03 ~10:56 IST; ratified WATCH540 §2; TP9 keeps
the head per WATCH541 §4). Branch `musetp9/task-vyr-114`, re-anchored to
live main `d5fa1ca98c1a8cc09597b5a221632d0d87342b75` before filing (claim base
`fe016a3d`).

## Result — PUBLISHED PUBLIC

- Video: **https://youtube.com/shorts/vLSEpk9zaa4**
- YouTube id: `vLSEpk9zaa4` — title "POV: They Say No to the Cat 🐱 #Shorts"
- Channel: VyralX Agent (`UCrjXf1z4ltzFoSDuuvXyQYw`)
- Verified live via the YouTube API after upload: `privacyStatus: public`,
  `uploadStatus: processed`, `embeddable: true`, `definition: hd`,
  `duration: PT40S`, `publishedAt: 2026-12-03T06:55:24Z` (12:25 IST).
  Channel statistics `videoCount: 9` at verification (an earlier
  uploads-playlist listing showed 6 — different scopes, recorded as observed).
- Manifest: `VyralX/data/published_shorts_manifest.json` now 12 entries
  (was 11); new entry `video_id: REZwUljF8cc`, `yt_id: vLSEpk9zaa4`,
  `privacy: public`, `status: published`, `published_at: 2026-12-03T06:54:34Z`.
- Render: `VyralX/media/edited_videos/vyr114_REZwUljF8cc_karaoke.mp4`
  (60,089,457 B, h264 1080×1920 60 fps, AAC, 39.427483 s),
  sha256 `5f57f927c3cc19e2d9a50d74345076ece85737f80ed06e1494c38f24747f1d1b`
  — byte-identical to the machine-watched file.

## Source — REZwUljF8cc (pet-store cat skit)

- File: `VyralX/media/viral_sources/REZwUljF8cc.mp4` — AV1 1080×1920 60 fps,
  AAC, 39.427483 s. Not in the published manifest (no duplicate).
- Speech sweep over all 158 `media/viral_audio_probe/*.m4a` + the NASA clip:
  159/159 complete; 77 speech-bearing; 33 in the 15–32 s range. Base-whisper
  (faster-whisper base, word timestamps) on the 4 finalists; REZwUljF8cc won
  on a clear dialogue arc: she begs for a cat, he says no, she secretly
  grabs one, "I knew it! … Aha! Gotcha!" — 115 words, 0.00–38.94 s.
- Frames viewed first-hand (160×284 thumbnails, server 5): 1 s, 3 s, 5 s,
  10 s, 14 s, 26 s, 36 s. No timed burned-in subtitle track. One disclosed
  defect: a static title sticker "POV: they say 'no' to the cat" is burned
  into the opening store portion (visible 1 s, 3 s, 5 s; absent from 10 s on
  — car/garage/living-room frames clean). It is a title card, not a caption
  track; it sits at the top of frame, clear of the subtitle band.
- Rejected in screening: E4nT85y858s, ClQTsoa23FU, -bh5VGbrbLI (burned-in
  captions/watermark), -RtMQBHIH_Y (drugs story), -iFEJl2koe8 / BA4XucRzi5k
  (no clear point); BmW5Qb3fqlk already published as a private draft.
  Speech-free pool clips (FtT1zugyZuU, 7ikdpmatW_o, CtYG9NYkRdg, D6B5VZk9fv0)
  are wrong for karaoke. NASA clip "Gradient Sun" has 0 s speech.

## Gates — all three PASS (main's gate code, staged in /tmp)

Gates are exact copies of the pure functions from main
`VyralX/app/services/viral_remix.py` (+ `scene_text` from
`app/services/scene_analysis.py`); the deployed VyralX copy is stale
(132 KB vs main 180 KB, no `meaning_gate`), so no code was deployed —
server moves are CLOSED.

- **meaning_gate: PASS** (`meaning_gate_pass`). Point: "She begs for a
  cat, he says no, and she secretly takes one anyway" (13 words).
  Payoff: "She holds the cat up laughing while Jared realises she took it
  from the store", `payoff_at_seconds: 36.0` — the 36 s frame viewed
  first-hand (cat held up, both laughing). `point_source: "footage"`.
  Vision record: 3 beats (pet-store begging; garage/living-room stuffed-
  animal pretence; cat held up laughing, "gotcha").
- **subtitle_style_gate: PASS** (`subtitle_style_pass`). Reference style
  exact: Anton 100 pt, bold, italic, ScaleX 90, white `#FFFFFF`, black
  outline 12.0, shadow 2.0, border_style 1, alignment 2, MarginV 824,
  karaoke `#00FFFF`; cap height 0.0365 (3.65%), band 0.5448 (54.5%).
  31 cues, one line, ALL CAPS, word timings inside cue bounds, no overlap.
  Silence map: `ffmpeg silencedetect` at −40 dB and −50 dB found **no**
  silent span ≥ 0.3–0.4 s — captions clear between phrases by construction
  (each phrase event ends at its last word).
- **watch_gate: PASS** (`watch_gate_pass`, watched 39.43 s ≥ duration
  39.427483 s). Machine watch, disclosed as such — see below.

## Karaoke build

- Phrases grouped from the 115 base-whisper word timings: split on speech
  gaps ≥ 0.45 s or rendered width > 960 px (Anton 100 pt, ScaleX 90,
  measured with PIL) — 31 phrases, max width 930.5 px, 115 per-word events.
  Two zero-duration whisper artefacts fixed and logged: `ARE`
  [13.64, 13.64] → [13.58, 13.64]; `HEY,` [16.46, 16.46] → [16.38, 16.46].
- ASS: PlayRes 1080×1920, WrapStyle 0, Style Default Anton 100, Bold −1,
  Italic −1, ScaleX 90, Outline 12, Shadow 2, Alignment 2, MarginV 824.
  Per-word highlight events: current word cyan, rest white, phrase stays
  visible to the next word's start.

## Defect found by the watch, fixed, re-rendered

- Render v1 (sha `e4fe0723…`) highlighted the spoken word **yellow**, not
  cyan: the ASS tag `{\c&H00FFFF&}` is BGR, i.e. RGB (255,255,0). Caught by
  pixel measurement (2,421 yellow px, 0 cyan px in the subtitle strip at
  t = 2.0 s) — the small-JPEG eyeball check had misread yellow as cyan.
- Fix: `{\c&HFFFF00&}` (ASS BGR for cyan #00FFFF). Render v2 (sha
  `5f57f927…`, above) re-verified: cyan present, yellow 0 at t = 2.0 s.
- Audio stream md5 identical between source and final render:
  `c021c4202025ca0d763d1caea272777d` (stream copy, no re-encode).

## Machine watch (render v2, file watched end to end)

- Method: 50 midpoint samples across the full 39.43 s — every cue midpoint
  (31) and every gap midpoint (19) — extracted with `ffmpeg -ss`, cyan
  pixels counted in the subtitle strip (y 1026–1096, full resolution PNG).
  Result: **31/31 cues cyan-present (417–7,387 px), 19/19 gaps cyan-absent
  (0 px). 0 mismatches.**
- Instrument flaw found and corrected during the watch: `ffmpeg -vf fps=1`
  samples ~0.2–0.4 s late, straddling cue boundaries (19/39 apparent
  mismatches); midpoint sampling is the correct instrument. The render was
  never at fault in that round — verified by the `-ss` sweep (cyan at
  t = 2.0 s: 2,348 px; "GOTCHA!" cyan at 35.8–36.0 s, absent 35.6/36.2 s).
- Frames viewed: render t = 2 s ("PET. NOT YET." — NOT cyan), t = 5 s
  (gap — no subtitle), t = 36 s ("GOTCHA!" cyan over the cat reveal).
  Transcript check: render audio is bit-identical to the transcribed source
  (md5 above); subtitles follow the whisper word timings.
- This is a machine watch, not human viewing — stated plainly. No human
  watched the render end to end.

## Publish

- Uploaded via the deployed `app/services/youtube.py::upload_video`
  (resumable protocol) from the VyralX service venv with
  `PYTHONPATH=/opt/friday_universe/VyralX` (bare invocation fails with
  `ModuleNotFoundError: app` — first attempt died at import, retried with
  the path set; no duplicate upload, single yt id returned).
  Token: `data/secrets/youtube-token.json` (live path; the dead
  `data/credentials/` rotator path warns and falls back, as before).
- Title: "POV: They Say No to the Cat 🐱 #Shorts". Description states the
  premise, karaoke subtitles by VyralX, own audio, no voiceover. Tags:
  shorts, cat, funny, pov, pets, comedy, viral, catlover. Category 23
  (Comedy). Privacy public.

## Licence note (recorded honestly)

`VyralX/docs/REMIX_POLICY.md` (2026-11-15) forbids compilations and
anything with no licence metadata / all rights reserved. The Dec 3 owner
order and the board acceptance ("any category (anime, movies, games)")
govern this task; the source is a single user skit with its own dialogue,
not a compilation. Provenance: pool file `media/viral_sources/REZwUljF8cc.mp4`.

## Artefacts filed with this PR

- `docs/collaboration/TASK-VYR-114-EVIDENCE.md` — this file.
- `docs/collaboration/TASK-VYR-114-BUILD.py` — the phrase/ASS/gate build
  script as run on VyralX-Server.
- `docs/collaboration/TASK-VYR-114-GATES.py` — the exact gate functions
  copied from main (`viral_remix.py` + `scene_analysis.scene_text`).
- `docs/collaboration/TASK-VYR-114-WATCH.py` — the midpoint machine-watch
  script as run (50 samples, 0 mismatches).

Server-side originals: `/tmp/vyr114_subs.ass`, `/tmp/vyr114_cues.json`,
`/tmp/vyr114_watch.json`, `/tmp/speech_sweep.jsonl`, `/tmp/vyr114_render.mp4`
(sha `5f57f927…`). Local copies: `~/workspace/vyr114_*.py`.

## What remains

Paired verdict + peer merge (never merge own PR). Board flip to IN_REVIEW /
MERGED rides coordinator board PRs. Work-request stays cancelled while held.
