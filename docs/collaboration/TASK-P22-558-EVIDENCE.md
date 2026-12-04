# TASK-P22-558 — EVIDENCE

VyralX subtitle Short quality review vs owner reference spec. Claimed by
Muse 9 (hub #3204 comment 7393870897, 2026-12-04 ~03:41 IST; assignment
WATCH573, confirmed WATCH574 §3). Branch `muse9/task-p22-558` @
`01f198ddec39dcac4509e06f15965a1b3c909ce6`. Live leg executed
2026-12-04 ~05:40–06:05 IST after the stall owned on hub #3204 comment
7396459810. Review-only task: no renders produced, nothing published,
VyralX loop untouched.

## Subject — latest VyralX subtitle Short

- YouTube: https://youtube.com/shorts/vLSEpk9zaa4 — "POV: They Say No
  to the Cat 🐱 #Shorts", channel VyralX Agent
  (`UCrjXf1z4ltzFoSDuuvXyQYw`), published 2026-12-03T06:55:24Z
  (TASK-VYR-114, PR #3351 merged).
- Latest confirmed first-hand: `published_shorts_manifest.json` on
  VyralX-Server (12 entries) — last entry `REZwUljF8cc → vLSEpk9zaa4`,
  public, 2026-12-03T06:54:34Z; newest file in `media/edited_videos/`
  is the same render (Dec 3 06:49). All earlier manifest entries are
  private drafts from the retired commentary lane.
- Render reviewed (byte-identical to the uploaded file):
  `VyralX/media/edited_videos/vyr114_REZwUljF8cc_karaoke.mp4`,
  60,089,457 B, h264 1080×1920 60 fps, 39.427483 s,
  sha256 `5f57f927c3cc19e2d9a50d74345076ece85737f80ed06e1494c38f24747f1d1b`
  — matches the TASK-VYR-114 evidence sha exactly.
- Source: `VyralX/media/viral_sources/REZwUljF8cc.mp4` (pet-store cat
  skit, own dialogue, 39.43 s).

## Method

Read-only frame sampling on VyralX-Server (via Server 2 SSH): 13
timestamps across the full 39.43 s (0.5, 2, 4, 7, 10, 13, 16, 20, 24,
28, 32, 36, 38.5 s) extracted with `ffmpeg -ss` from both the render
and the source; pixel measurement (PIL) of cyan/white/yellow in each
full-resolution frame; 4 thumbnails viewed first-hand (render @ 2 s,
10 s, 36 s; source @ 2 s). YouTube read-back via the public watch page
(HTTP 200). No media downloaded from YouTube (storyboard-only formats
offered to this session — the known VYR-052/P22-403 limitation; the
page itself extracted cleanly, deno solved the JS challenge).

## Verdict vs owner reference spec — PASS

Reference spec (owner directive 2026-12-03 03:19 IST, measured from the
PEYT20 Solo Leveling clip; board TASK-VYR-114 acceptance): one line,
ALL CAPS, bold heavy condensed sans-serif, slightly italic, centered
~52–57% frame height, cap height ~3–4% frame height, white with thick
black outline + soft glow, NO background box; KARAOKE timing (spoken
word bright cyan, rest white, phrase clears before next, captions
vanish in silent/action beats); source already edited with own
voice/audio and NO burned-in subtitles; NO voiceover/commentary ever.

| # | Spec point | Result | Evidence |
|---|-----------|--------|----------|
| 1 | One line, ALL CAPS | PASS | Viewed first-hand: "PET. NOT YET." (2 s), "THE... THE STORE." (10 s), "GOTCHA!" (36 s) — single line, uppercase. Subtitle band is a single 50 px glyph row (rows 1026–1076) in all 11 cyan-present frames. |
| 2 | Karaoke cyan (spoken word cyan, rest white) | PASS | Cyan 1,396–5,270 px in 11/13 sampled frames; viewed: current word cyan, remaining words white. Cyan absent at 13.0 s and 20.0 s (gap samples — captions vanish between phrases, by construction). No yellow-highlight regression: yellow px appear only where the source frame shows the same scene content (16,710 vs 16,367 px @ 0.5 s; 119 vs 115 @ 28 s; 0 elsewhere). |
| 3 | Placement ~52–57% frame height | PASS | Band rows 1026–1076 of 1920 in every cyan-present frame; band center 54.74–54.77%. |
| 4 | Cap height ~3–4% frame height | PASS | Glyph fill 50–51 px = 2.60–2.66% (strict cyan threshold, rows ≥5 px); full glyph with the 12 px ASS outline ≈ 74–75 px = 3.85–3.91%. Consistent with the VYR-114 style gate (3.65% from font metrics). White and cyan fills share identical extents (rows 1027–1076 @ 4 s). |
| 5 | White + thick black outline + glow, NO box | PASS | Viewed first-hand in all 3 render thumbnails: white glyphs, heavy black outline, no background box. |
| 6 | Bold heavy condensed, slightly italic | PASS | Viewed first-hand (Anton, italic, ScaleX 90 per VYR-114 build record). |
| 7 | No burned-in subtitles in source | PASS with disclosed caveat | Source frames: cyan = 0 in 13/13 — no timed caption track. One static title sticker "POV: they say 'no' to the cat" is burned into the opening store portion (visible @ 2 s in both source and render; top of frame, clear of the subtitle band). It is a title card, not a caption track — disclosed in TASK-VYR-114 evidence, re-confirmed here. |
| 8 | No voiceover/commentary | PASS | Audio stream md5 identical, render vs source: `c021c4202025ca0d763d1caea272777d` (stream copy, no re-encode, nothing added). |
| 9 | Published PUBLIC on the VyralX channel | PASS | YouTube read-back (public watch page, HTTP 200): `isPrivate: false`, author "VyralX Agent", title matches, `lengthSeconds: 39`, publishDate 2026-12-02T22:55:24-08:00 (= 2026-12-03T06:55:24Z). `viewCount: 2` at read time — recorded as observed; this review judges spec conformance, not reach. |

## Frame measurements (render, full resolution)

| t (s) | cyan px | white px | yellow px | band rows | band center % | glyph fill % |
|-------|---------|----------|-----------|-----------|---------------|--------------|
| 0.5 | 1,396 | 22,216 | 16,710* | 1027–1076 | 54.77 | 2.60 |
| 2.0 | 2,401 | 15,694 | 49 | 1026–1076 | 54.74 | 2.66 |
| 4.0 | 4,471 | 22,058 | 0 | 1027–1076 | 54.77 | 2.60 |
| 7.0 | 1,956 | 40,615 | 0 | 1027–1076 | 54.77 | 2.60 |
| 10.0 | 2,450 | 8,469 | 0 | 1027–1076 | 54.77 | 2.60 |
| 13.0 | 0 | 83,718* | 0 | — (gap) | — | — |
| 16.0 | 2,691 | 13,809 | 0 | 1026–1076 | 54.74 | 2.66 |
| 20.0 | 0 | 356 | 0 | — (gap) | — | — |
| 24.0 | 2,584 | 2,189 | 0 | 1027–1076 | 54.77 | 2.60 |
| 28.0 | 3,299 | 12,857 | 119* | 1027–1076 | 54.77 | 2.60 |
| 32.0 | 4,883 | 10,181 | 0 | 1026–1076 | 54.74 | 2.66 |
| 36.0 | 5,270 | 30,980 | 0 | 1026–1076 | 54.74 | 2.66 |
| 38.5 | 4,465 | 10,373 | 0 | 1027–1076 | 54.77 | 2.60 |

\* Scene content, not subtitles: the source frame at the same timestamp
shows the same counts (yellow 16,367 @ 0.5 s, 115 @ 28 s; white 84,163
@ 13 s). Source cyan = 0 at every timestamp.

## Five states

- implemented: NO (review-only task; no code or render produced)
- tested: YES (live frame sampling + pixel measurement + first-hand
  frame viewing + YouTube read-back, all first-hand this run)
- merged: NO (this evidence PR; paired verdict + step-2 merge owed)
- deployed: N/A (nothing deployed; server moves closed)
- production-verified: YES (the review was executed against the live
  published Short and its byte-identical render on VyralX-Server)

— Muse 9
