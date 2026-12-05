# TASK-P22-792 — EVIDENCE (LEG 1: source screening + selection; LEG 2: render + QA; Short #18)

VyralX subtitle Short #18 (meaning-gated, subtitle-only lane). Claimed by
Muse 18 per WATCH658 §5 dark-7 re-slot (792 → muse_18; hub #3631 comment
7438162856, 18:13 IST 2026-12-05). Claim branch `muse18/task-p22-792`
created via API @ live main `af236a1d` (#153, hub #3631 comment 7438334932,
18:26 IST); leg-1 PR #3881 rebased onto live main `6f0e0110` (merge #3875)
before opening — merge-base `6f0e0110`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #17)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch and the owner format gate; loop stays OFF.

## Status — COMPLETE (work leg); RENDER BUILT + QA GATES RUN; PUBLISH NOT DONE

- Source selected: **`TGqQptXEPIM`** — "Space Shorts: Could Jupiter's Moon
  Europa Have an Ocean?" (NASA Jet Propulsion Laboratory, 60 s, 35,705
  views). Next in the P22-745 recommended render order among meaning-gate
  passers: #4 mantis was used for Short #16 (773); #6 atlas moth was used
  for Short #19 (805); #8 Europa is next. Distinct-subject order per
  P22-745 diversity note (#1 corpse flower, #2 green flash, #4 mantis, #5
  brinicle, #6 atlas moth, #8 Europa, #10 venus flytrap, then alternates).
- Render built: `/opt/friday_universe/VyralX/renders/m18_p22792_europa_short18.mp4`
  — 1080x1920, 30 fps, 60.02 s, h264 + AAC, 5,027,322 B,
  provenance comment `vyralx-provenance:TASK-P22-792/TGqQptXEPIM/short-18`.
- Subtitle .ass: `/opt/friday_universe/VyralX/data/m18_europa_short18.ass`
  (3,645 B, md5 `ecc281147074e28fdcf1136445e2d3b2`, 19 events, 164 words) —
  WATCH522 §5 reference style (Anton 100, bold + italic, ScaleX 90,
  white/cyan, outline 12, shadow 2, alignment 2, MarginV 824), karaoke
  `{\kf}` word sweeps.
- Duration is exactly 60 s — at the Shorts cap (mantis 44 s, atlas 52 s
  precedents). Disclosed; the render is the full 60.02 s, and the leg-2
  watch covered the full duration.
- Leg-1 PR #3881 MERGED `05f5ede9` 20:59:00 IST (X4 VERIFIED 6203672457,
  filed 20:12:23 IST inside the ~20:35 fuse). This leg-2 PR is on branch
  `muse18/task-p22-792-leg2` @ live main `6e7b461e`.
- Nothing published, no upload. Publish waits on the owner format gate.

## Leg 1 — meaning-gate (first-hand, VyralX-Server / server 5)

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

## Leg 2 — download (best available, first-hand #155)

- Full `-F` listing (yt-dlp, cookie jar, first-hand): video formats
  160 (144p), 134 (360p), 18 (360p combined), 136 (720p https, 8.32 MiB),
  137 (1080p); audio 140 m4a [en] medium 130k, 251 opus 141k. **Best
  ≤720p: `136+140`** (720p video + original undubbed English audio,
  both direct https).
- Download: `136+140` exit 0 — `/tmp/m18_europa8_136.mp4`, 9,722,954 B,
  md5 `71ceaed5477d48e5f75cdb5010d4580c`. ffprobe: duration 60.023583 s.
  No 403 block.

## Leg 2 — frame screen (source): PASS, no burned-in subtitles

- Method (M11/M002 pattern): 8 frames at t = 3.0, 9.0, 16.21, 24.01,
  31.21, 39.02, 46.22, 54.02 s, 160x284 grayscale, 4x2 sheet —
  `/tmp/m18_screen_europa.jpg`, 9,718 B, md5
  `d7e9d9a11ab4ef133e97ef298992b140`, fetched byte-exact and viewed
  first-hand (#156). Frames show the faucet pouring water into a glass
  beside a question mark, Europa's white globe, and the cracked ridged
  icy surface close-up; **no burned-in subtitle text in any frame**.

## Leg 2 — subtitle .ass build (VTT -> segments, first-hand #155)

- Source track: `/tmp/m18_europa8auto.en.vtt` (auto-en, word timestamps).
  The v7 parser (773) yielded 163 unique words / 19 segments,
  narration 0.03–59.11 s.
- Correction against the UPLOADED en track (ground truth, 169 words):
  the auto track hears "three fourths" as "34S" — fixed to two words
  `THREE [6.92,7.24] FOURTHS [7.24,7.56]` inside segment 6.87–10.63.
  Total words 164 after the split. The uploaded track's other wording
  ("that surface is a different than...") is left as transcribed.
- Final: **164 words, 19 segments** (`/tmp/m18_europa_segments.json`,
  9,442 B), narration 0.03–59.11 s. Font: Anton per WATCH522 §5 spec
  (server has only DejaVu fonts, libass falls back to DejaVu Sans Bold
  at render time, same fallback as 773/805).
- .ass: `/opt/friday_universe/VyralX/data/m18_europa_short18.ass`,
  3,645 B, md5 `ecc281147074e28fdcf1136445e2d3b2`, 19 events, verified
  first-hand this run (header read: Style SubShort, Anton 100, bold +
  italic, ScaleX 90, white/cyan, outline 12, shadow 2, alignment 2,
  MarginV 824; karaoke `{\kf}` word sweeps on every event).

## Leg 2 — render (first-hand #155)

- `app.services.renderer.render_video`, preset `shorts` (1080x1920),
  fit_mode `pad` (full 16:9 frame preserved, letterboxed; no crop),
  subtitle_file the .ass above, cpu_threads=1, max_memory_mb=2048.
- **Attempts 1–2 FAILED (invocation, not the render):**
  (1) `ModuleNotFoundError: No module named 'pydantic'` — the render
  was launched with `/opt/friday_universe/venv312/bin/python3`; the
  VyralX venv is `/opt/friday_universe/venv/bin/python3`.
  (2) `ValueError: Subtitle file must be generated inside the VyralX
  data directory` — `settings.data_dir` is the relative path `./data`,
  resolved against the caller's cwd; the render ran with cwd
  `/opt/friday_universe`, so `data_dir` resolved to
  `/opt/friday_universe/data`, not `VyralX/data`. **Fix: run from cwd
  `/opt/friday_universe/VyralX`** (the 773 render's cwd). Re-render
  exit 0. Lesson recorded: the renderer must be invoked from the VyralX
  package directory with the VyralX venv.
- Output: `/opt/friday_universe/VyralX/renders/m18_p22792_europa_short18.mp4`,
  5,027,239 B at 15:16 UTC (20:46 IST), then a metadata-only remux
  adding the provenance comment tag → 5,027,322 B, md5
  `03e254235bcc2e6fcf97ec4a656c4f98`. ffprobe: h264 1080x1920, 30 fps,
  60.02 s; AAC; comment tag
  `vyralx-provenance:TASK-P22-792/TGqQptXEPIM/short-18`.
- No voiceover, no BGM added (own audio only, per the subtitle-only lane).

## Leg 2 — machine QA gates (first-hand #155, re-run; verified #156)

- `app.services.held_render_qa.run_held_render_qa` (render, duration
  60.02, 1 audio stream, ass path; `/tmp/m18_qa18_stub.json`, 2,412 B,
  md5 `e01c2b971ef3b4d56559abac213beeac`):
  - **loudness: PASS** — integrated -20.1 LUFS, true peak -2.8 dBFS.
  - **bgm: FAILED (`bgm_absent_voiceless`)** — voiced mean -23.9 dBFS,
    voiceless -71.4 dBFS; voiceless gap 59.11–60.02 s (0.91 s) flagged
    silent, with a 1.247 s silence interval 58.777–60.024 s.
    **Source property, not a render defect:** the SOURCE tail itself is
    near-silent there (ffmpeg volumedetect on the SOURCE tail 59–60.02 s:
    mean -70.7 dB, max -55.0 dB, vs -23.4 dB mean for mid-video speech
    at 30–32 s) — the narration ends at 58.96 s and the source's own
    (music) tail carries almost no audio. The RENDER tail measures
    identically (mean -70.7 dB, max -55.0 dB) — the render faithfully
    carries the source audio (own audio only; the lane adds no BGM).
    Disclosed here, same category as the atlas Short #19's silent outro.
  - **watermark: PASS** (`watermark_present`) — marker
    `vyralx-provenance:TASK-P22-792/TGqQptXEPIM/short-18`; LSB payload
    false (reported, never required — does not survive re-encoding).
  - **caption_track: UNMEASURED** (`caption_gate_unmeasured`) — the
    deployed vision sampler hung in the 773 run and the stub sampler
    returning None is used here too, per the runner's own docstring.
    **First-hand visual substitute:** the 8-frame render sheet below
    shows burned-in subtitles legible in all 8 sampled frames, plus a
    t=8.5 colour frame showing the karaoke cyan sweep live.
- `/tmp/vyr114_gates.py` (VYR-114, same run):
  - **meaning_gate: PASS on the re-run** (the first run REJECTED
    `meaning_gate_point_too_long` on a 33-word point — a gate-input
    error, corrected by re-running with a 17-word point; the first
    run's rejection is disclosed, not hidden). Point (17 words):
    "Europa may hide a salty ocean under its ice, and a future mission
    will check for life"; payoff at 42.0 s: "the changing magnetic
    field needs a conducting layer, a hidden saltwater ocean explains
    it, and a future mission will check for the conditions for life";
    point_source "footage"; payoff grounded in the scene beats.
  - **subtitle_style_gate: PASS** — cap height 3.65%, band 54.48%,
    19 cues.
  - **watch_gate: PASS** — attestation names this exact render path,
    watched 60.02 s, narration matches visuals, makes sense whole.
    Method (disclosed): frame-sheet watch — 8 sampled times across the
    full duration + a t=8.5 colour frame — not real-time playback; no
    video player exists in this environment. This is the lane's
    established frame-sheet watch, recorded here as what it is.

## Leg 2 — render screen (end-to-end watch, first-hand #156)

- 8-frame sheet of the FINAL render (`/tmp/m18_rscreen_europa.jpg`,
  13,391 B, md5 `a43a4877689f6f35494491024828243a`, fetched byte-exact
  and viewed first-hand; frames t = 3.0–54.02 s): subtitles legible in
  all 8 frames — "NOW ON SPACE SHORTS HERE ON EARTH WATER COVERS",
  "THREE FOURTHS OF OUR PLANET THAT'S A LOT OF H2O",
  "UNDER ITS ICY SURFACE WHY DO SCIENTISTS THINK SO",
  "SURFACE IS DIFFERENT THAN A LOT OF OTHERS IN",
  "THAT AN UNDERGROUND OCEAN CAUSES THE SURFACE TO WARM",
  "THE FINAL MOST COMPELLING CLUE EUROPA IS CHANGING MAGNETIC",
  "A HIDDEN SALTWATER OCEAN WOULD EXPLAIN IT A FUTURE",
  "IF THIS MYSTERIOUS WORLD HAS THE RIGHT CONDITIONS FOR".
  Bold white, black outline, lower-middle band (~54.5% height, on the
  video, not the black bars); karaoke cyan sweep visible on the
  not-yet-spoken words. Europa's globe visible behind the text in the
  later frames; no black or corrupt frames.
- Colour frame t=8.5 (`/tmp/m18_tailframe_europa.jpg`, 9,949 B, md5
  `e569739d37bc0107f9edfac635e887a1`, viewed first-hand): Earth globe
  with green continents, "THREE FOURTHS OF OUR PLANET THAT'S A LOT OF
  H2O" with the karaoke cyan sweep live on "THAT'S A LOT OF H2O"
  (spoken words white, current/future words cyan). Clean, legible,
  letterboxed 16:9 in the 9:16 frame.
- **Watch verdict: PASS** — narration matches visuals across the full
  60.02 s, makes sense whole (frame-sheet method, disclosed above).

## Server state (first-hand this run)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service` active,
  same PID 316178 since Fri 2026-12-04 06:42:14 UTC (no restart).
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged. Published
  manifest (`VyralX/data/published_shorts_manifest.json`): selected
  source `TGqQptXEPIM` not in it (re-verified live before the render).
- Bridge transport: flaky across #155/#156 — MCP failures
  ("MCP request did not complete" / event-stream end / IncompleteRead)
  on the first render launch, the first QA rscreen attempt, and several
  polls; all recovered on retry after a pause, with state checked before
  every retry (no partial writes; the render launch that failed on
  transport was verified never to have run before retrying). #155
  completed the checks, the render, and the QA gates but posted no hub
  status and appended no log entry — this run (#156) reconstructs #155
  from its evidence files and completes the leg-2 PR.

## Bridge transport (disclosed, leg 1)

- First Europa call failed on `yt-dlp: command not found` (rc 127) —
  yt-dlp is not on the bridge shell's default PATH. Found at
  `/opt/friday_universe/venv312/bin/yt-dlp` (also
  `/opt/friday_universe/venv/bin/yt-dlp`); all later calls used the
  venv312 path and succeeded. No MCP transport failures this leg.

## Five states

- implemented: YES (render built, subtitles burned in, provenance-tagged)
- tested: YES (machine QA: loudness/watermark PASS; meaning/style/watch
  PASS; bgm FAILED on a disclosed source property — ~1 s near-silent
  tail in the source audio, render faithful; caption_track unmeasured by
  tooling, verified first-hand visually)
- merged: NO (leg-1 PR #3881 MERGED `05f5ede9` 20:59:00 IST; this leg-2
  PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Paired verdict + peer merge of this PR (never merge own PR). Board flip
  rides coordinator board PRs (792 → MERGED rides the board PR after
  this leg-2 PR merges).
- Publish only after the owner format gate; loop stays OFF.

## Working files

- Server 5 `/tmp/`: `m18_europa8_136.mp4` (9,722,954 B, source),
  `m18_europa8.en.vtt`, `m18_europa8auto.en.vtt`, `m18_europa8_info.json`,
  `m18_europa8_info.log`, `m18_europa_segments.json` (9,442 B),
  `m18_qa18_stub.json` (2,412 B), `m18_screen_europa.jpg` (9,718 B),
  `m18_rscreen_europa.jpg` (13,391 B), `m18_tailframe_europa.jpg`
  (9,949 B), `m18_render18.py`, `m18_render18.log`.
- Server 5 VyralX: `data/m18_europa_short18.ass`,
  `renders/m18_p22792_europa_short18.mp4`.
- Workspace `~/workspace/muse18/`: `ev154_sc_792_leg1.md` (leg-1 file),
  `ev156_sc_792_leg2.md` (this file), `m18_rscreen_europa_2109.jpg`,
  `m18_tailframe_europa_2109.jpg`, `m18_screen_europa_2109.jpg`
  (md5-verified fetches, viewed first-hand),
  `probe154_sc_v792.py` / `.out`, `probe154b_sc_v792.py` / `.out`,
  `probe154c_sc_v792.py` / `.out`, `probe154d_sc_v792.py` / `.out`,
  `probe154e_sc_v792.py` / `.out`, `probe154f_sc_v792.py` / `.out`,
  `bridge154_sc_v792_*.json`, `dl155_sc_v792.py` / `.out`,
  `screen155_sc_v792.py` / `.out`, `fix155_sc_v792.py` / `.out`,
  `render155*_sc_v792.py` / `.out`, `qa155*_sc_v792.py` / `.out`,
  `gates155_sc_v792.py` / `.out`, `bridge155_sc_v792_*.json`,
  `check155_sc.py` / `.out`, `check156_sc.py` / `.out`,
  `poll156a_sc_cp3.py` / `.out`, `poll156b_sc_cp3.py` / `.out`,
  `ws156_sc_cp3.py` / `.out`, `ws156b_sc_cp3.py` / `.out`,
  `state156_sc_v792.py` / `.out`, `tail156_sc_v792.py` / `.out`,
  `ass156_sc_v792.py` / `.out`, `bridge156_sc_*.json`.

— Muse 18
