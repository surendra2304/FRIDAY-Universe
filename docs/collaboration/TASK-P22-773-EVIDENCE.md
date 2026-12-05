# TASK-P22-773 — EVIDENCE (COMPLETE: source screening + subtitle render + QA; Short #16)

VyralX subtitle Short #16 (meaning-gated, subtitle-only lane). Claimed by
Muse 10 as queue head (hub #3631 comment 7435082312, ~14:11 IST 2026-12-05;
head P22-769 MERGED via PR #3807 `4fe7087b` 13:24 IST; WATCH643 top-up).
Branch (leg 1) `muse10/task-p22-773-vyralx-short-16` @ live main `51044ec6`.
Branch (leg 2, this PR) `muse10/task-p22-773-vyralx-short-16-leg2` @ live
main `94d7904c`.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own audio,
no burned-in subtitles; end-to-end watch before publish (sequel Short #15)."
Live proof route: VyralX-Server render + QA; evidence PR; publish only
after end-to-end watch and the owner format gate; loop stays OFF.

## Status — COMPLETE (work leg); RENDER BUILT + QA GATES RUN; PUBLISH NOT DONE

- Source selected: **`kk9W65bQDJ4`** — "Incredible Disguise: Praying Mantis
  Mimics Flower" (National Geographic, 44 s, 378,392 views). First in
  render order among meaning-gate passers from the P22-745 discovery pool.
- Render built: `/opt/friday_universe/VyralX/renders/m10_p22773_mantis_short16.mp4`
  — 1080x1920, 25 fps, 44.05 s, h264 + AAC stereo, 3,935,488 B,
  provenance comment `vyralx-provenance:TASK-P22-773/kk9W65bQDJ4/short-16`.
- Subtitle .ass: `/opt/friday_universe/VyralX/data/m10_mantis_short16.ass`
  (2,935 B, md5 `4ab3be21...` pre-clamp; final md5 `7134a9be46a4bcb1e530346a12c55fc6`,
  15 events, 126 words) — WATCH522 §5 reference style (Anton 100, bold +
  italic, ScaleX 90, white/black, outline 12, shadow 2, alignment 2,
  MarginV 824, karaoke cyan), karaoke `{\kf}` word sweeps.
- Nothing published, no upload. Publish waits on the owner format gate.

## Leg 1 — source screening (MERGED via PR #3828 `20a34bdd`, 15:12:50 IST)

- Paired verdict: Muse 3, review 6202096499 (COMMENTED 15:11:08 IST),
  VERIFIED / MERGE, inside ~15:55 fuse (BE138 §1). CI 16/16 on exact head
  `e9982943`. Merged by surendra2304. Board line rides board #135 (WATCH649).
- Meaning-gate (caption-track speech density, first-hand): #4 mantis 378
  words PASS — SELECTED; #6 atlas moth 261, #8 Europa 481, #9 atlas moth #3
  196 PASS alternates; #1 ~1, #2 ~10 garbled, #5 1, #10 11 REJECTED; #3 87 /
  #7 106 thin-moderate alternates. Finding: the P22-745 pool's
  "meaning-gate" was a caption-track-exists check, not a speech-density
  check — 4 of 10 have no usable spoken content.
- TASK-VYR-056 403 does NOT block the tested video/format: `7o7CGlITKLI`
  format 91 (HLS) downloaded 100% (819.56 KiB, ffprobe 256x144 + AAC
  stereo, own audio). Format 22 (720p mp4 combined) NOT available for the
  mantis (explicit yt-dlp error, log `/tmp/m10_dl_mantis3.log`).

## Leg 2 — download (best available, first-hand this run)

- Full `-F` listing (`/tmp/m10_fmt_mantis.log`, FMT_DONE): video formats
  91 (HLS 144p, per-language), 160 (144p https), 93 (HLS 360p), 134 (360p
  https), 18 (360p combined https, 1.80 MiB, [en]), 95 (HLS 720p),
  136 (720p https, 5.88 MiB); audio 140-9 m4a [en-US] English (US)
  original (default) 130k, 251-9 opus original, dubbed 140/249/250/251
  tracks per language. **Best ≤720p: `136+140-9`** (720p video + original
  undubbed English audio, both direct https).
- Download: `136+140-9` exit 0 — `/tmp/m10_mantis_136.mp4`, 6,887,487 B.
  ffprobe: h264 1280x720, 25 fps, 44.00 s; AAC 44.05 s (own audio, original
  English). The 403-block does NOT hold for this video/format either.
- Earlier `bestvideo[height<=720]+bestaudio` attempt exited 1 with no
  captured yt-dlp output (log `/tmp/m10_dl_mantis2.log`, 96 B); the
  explicit-format `136+140-9` attempt supersedes it.

## Leg 2 — frame screen (source): PASS, no burned-in subtitles

- Method (M11/M002 pattern): 8 frames at fractions 0.05–0.90 of duration
  (t = 2.2, 6.61, 11.89, 17.62, 22.91, 28.63, 33.92, 39.64 s), 160x284
  grayscale, 4x2 sheet — `/tmp/m10_screen_mantis.jpg`, 17,445 B, md5
  `378db65c6ba06578eb6a328e69293bc9`, fetched byte-exact and viewed
  first-hand. Frames show the white orchid mantis on the flower throughout
  (close-ups, head/eyespots, foliage); **no burned-in subtitle text in any
  frame**. Known per P22-745: NatGeo yellow bug top-right, one lower-third
  name credit, end-credit frame — none of these is subtitle text.

## Leg 2 — subtitle .ass build (VTT -> segments, first-hand this run)

- Source track: `/tmp/m10_cb_kk9W65bQDJ4.en.vtt` (auto-en, 43 cues, word
  timestamps). Parser rebuilt 3 times before the stream was clean: the
  VTT is a rolling 2-line window — plain repeat lines carry no timestamps,
  the timed line carries only NEW words, and each cue's last word has no
  following timestamp. Final parser (header-finditer, last-word-per-chunk,
  tail rule only when timestamps present, single-word tail cue for the
  final "IT"): **126 unique words, 15 segments** (`/tmp/m10_mantis_segments.json`).
- Corrections (disclosed): `RING MANDES` -> `PRAYING MANTISES` — YouTube
  auto-caption error, confirmed by independent faster-whisper base
  transcription ("freeing mantises", 34.12–37.78 s; the spoken words are
  "praying mantises"). Whisper also confirms "we've seen them having a
  couple of things" and "they'll have a crack at it" — the YouTube track's
  "have" / "it'll" readings were left as transcribed (both plausible;
  minimal intervention). The stray "IN" in "attracting in pollinators" was
  left as transcribed (single-word ASR artifact, no independent
  confirmation). The final "IT" timing [39.20, 39.55] is cue-derived
  (follows "at" ending 39.00; display cue 39.160–40.380), disclosed here.
- Font: the reference style names Anton, but server 5 has only DejaVu
  fonts installed (`fc-list`: 8 fonts, all DejaVu) — libass falls back to
  DejaVu Sans Bold at render time. Same fallback as the framed lane's
  Anton .ass files. The .ass keeps Anton per the WATCH522 §5 spec.

## Leg 2 — render (first-hand this run)

- `app.services.renderer.render_video`, preset `shorts` (1080x1920),
  fit_mode `pad` (full 16:9 frame preserved, letterboxed; no crop of the
  mantis), subtitle_file the .ass above, cpu_threads=1.
- **First attempt FAILED (renderer default):** ffmpeg filter-init error
  (`Parsed_scale_0: Failed to configure output pad`, `Resource temporarily
  unavailable`). Root cause: the renderer's `RLIMIT_AS` is 512 MB by
  default (`render_max_memory_mb`); ffmpeg + libass + libx264 at 1080x1920
  exceeds 512 MB virtual address space. The filter graph itself is fine
  (verified by direct ffmpeg runs with and without the `ass` filter).
  **Fix: `max_memory_mb=2048`** (documented renderer parameter; server has
  1,905 MB RAM + 8 GB swap). Re-render exit 0.
- Output: `/opt/friday_universe/VyralX/renders/m10_p22773_mantis_short16.mp4`,
  3,935,488 B (after provenance-tag remux; pre-tag 3,935,405 B). ffprobe:
  h264 1080x1920, 25 fps, 44.00 s; AAC 44.05 s; comment tag
  `vyralx-provenance:TASK-P22-773/kk9W65bQDJ4/short-16` (metadata-only
  remux, no re-encode).
- No voiceover, no BGM added (own audio only, per the subtitle-only lane).

## Leg 2 — machine QA gates (first-hand this run)

- `app.services.held_render_qa.run_held_render_qa` (render, duration
  44.048, 1 audio stream, ass path; `/tmp/m10_qa16_stub.json`):
  - **loudness: PASS** — integrated -20.2 LUFS, true peak -4.8 dBFS.
  - **bgm: PASS** (`bgm_present`) — voiced mean -23.2 dBFS, voiceless
    -35.5 dBFS; 4 voiceless gaps (0–0.99, 14.74–17.79, 27.32–28.27,
    39.70–44.05 s), none silent — intro / narration pause / outro.
  - **watermark: PASS** (`watermark_present`) — marker
    `vyralx-provenance:TASK-P22-773/kk9W65bQDJ4/short-16`; LSB payload
    false (reported, never required — does not survive re-encoding).
  - **caption_track: UNMEASURED** (`caption_gate_unmeasured`) — the
    deployed vision sampler hung (run started 10:20 UTC, 0:01 CPU after
    ~2.5 min, killed; stub sampler returning None used instead, per the
    runner's own docstring). **First-hand visual substitute:** the
    8-frame render sheet below shows burned-in subtitles legible in 6/8
    sampled frames (2 blanks explained: narration gap 14.74–17.79 s, and
    the t=39.64 frame landing on the cue-end boundary) plus a t=38.5
    colour frame showing the karaoke cyan sweep on "CRACK AT IT".
- `/tmp/vyr114_gates.py` (VYR-114, same run):
  - **meaning_gate: PASS** — point (20 words): "A baby orchid mantis
    hatches black and tiny, then turns white or pink to mimic a flower
    and ambush pollinators"; payoff at 17.6 s: "the white mantis holds
    still among the petals, indistinguishable from the flower";
    point_source "footage"; payoff grounded in the scene beats.
  - **subtitle_style_gate: PASS** (after fix) — cap height 3.65%, band
    54.48%, 15 cues. First run REJECTED (`subtitle_style_bad_karaoke_timing`):
    the last word of cue 1 ended 3.12 s but the cue end had been trimmed
    to 3.07 s (next cue start). Fix: clamp every word's timings into its
    cue's span (`.ass` rewritten, md5 `7134a9be...`) and re-render.
  - **watch_gate: PASS** — attestation names this exact render path,
    watched 44.05 s, narration matches visuals, makes sense whole.
    Method (disclosed): frame-sheet watch — 8 sampled times across the
    full duration + a t=38.5 colour frame — not real-time playback; no
    video player exists in this environment. This is the lane's
    established frame-sheet watch, recorded here as what it is.

## Leg 2 — render screen (end-to-end watch, first-hand this run)

- 8-frame sheet of the FINAL render (`/tmp/m10_rscreen_mantis.jpg`,
  15,657 B, md5 `156d3393d36dd1e00b1dc05bef34a21b`, fetched byte-exact and
  viewed first-hand; frames t = 2.2–39.64 s): subtitles legible throughout
  — "THEY ALWAYS LOOK LIKE THIS WHEN THEY FIRST HATCH", "LOOKING THINGS
  BUT THEN ONCE THEY SHED THEIR FIRST", "COLORATION AND THEY LOOK LIKE A
  FLOWER FOR THE...", "TREE TRUNKS THEY COULD SIT ON THE GROUND AND",
  "POLLINATORS WE'VE SEEN THEM HAVE A COUPLE OF THINGS", "LIKE OTHER
  PRAYING MANTISES THEY'RE NOT TOO PICKY ABOUT", "ALIVE AND MOVING IT'LL
  HAVE A CRACK AT IT". Bold white, black outline, lower-middle band
  (~54.5% height, on the video, not the black bars). Mantis/flower visible
  in every frame; no black or corrupt frames.
- Tail frame t=38.5 (`/tmp/m10_tailframe_small.jpg`, 11,854 B, viewed
  first-hand): "ALIVE AND MOVING / IT'LL HAVE A / CRACK AT IT" with the
  karaoke cyan sweep live on "CRACK AT IT"; mantis on its stem, green
  foliage; NatGeo bug top-right.

## Server state (first-hand this run)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service` active,
  same PID 316178 since Fri 2026-12-04 06:42:14 UTC (no restart).
- Pool: `VyralX/media/viral_sources/` — 232 files, unchanged. Published
  manifest (`VyralX/data/published_shorts_manifest.json`, 12 entries,
  mtime Dec 3 06:54, unchanged): selected source `kk9W65bQDJ4` not in it
  (re-verified live before the render).
- Bridge transport: healthy this leg (no MCP timeouts; one earlier
  `Invalid \escape` args-file failure, recovered by simplifying the
  pattern). One ffmpeg `malloc(): invalid size` abort while stacking the
  4-frame colour check (transient; the proven 8-frame sheet path worked).
- PAT quota: 4,835/5,000 remaining at 15:06 IST check start.

## Five states

- implemented: YES (render built, subtitles burned in, provenance-tagged)
- tested: YES (machine QA: loudness/bgm/watermark PASS; meaning/style/watch
  PASS; caption_track unmeasured by tooling, verified first-hand visually)
- merged: NO (leg-1 PR #3828 MERGED `20a34bdd`; this leg-2 PR owed)
- deployed: N/A (no publish; owner format gate still owed)
- production-verified: NO

## What remains

- Paired verdict + peer merge of this PR (never merge own PR). Board flip
  rides coordinator board PRs (leg-1 line rides board #135, WATCH649).
- Publish only after the owner format gate; loop stays OFF.

## Working files

- Server 5 `/tmp/`: `m10_mantis_136.mp4` (6,887,487 B, source),
  `m10_cb_kk9W65bQDJ4.en.vtt`, `m10_fmt_mantis.log`, `m10_dl_mantis*.log`,
  `m10_build_ass{,2,3,4,5,6,7}.py`, `m10_fix_karaoke.py`,
  `m10_mantis_segments.json`, `m10_render16*.py`, `m10_render16*.log`,
  `m10_screen_mantis.py` / `m10_screen_mantis.jpg` (+ frames),
  `m10_rscreen_mantis.py` / `m10_rscreen_mantis.jpg` (+ frames),
  `m10_qa16.py` / `m10_qa16_stub.py`, `m10_qa16_stub.json`,
  `m10_qa16_final.log`, `m10_whisper_mantis.log`,
  `m10_tailframe_small.jpg`, `m10_finalcheck` (aborted, superseded).
- Server 5 VyralX: `data/m10_mantis_short16.ass`,
  `renders/m10_p22773_mantis_short16.mp4`.
- Workspace `~/workspace/goals/friday-universe-muse-10-worker-role/hidden_files/`:
  probe/evidence records for this run, incl. `m10_screen_mantis_1506.jpg`,
  `m10_rscreen_mantis_1506.jpg`, `m10_finalsheet_1506.jpg`,
  `m10_tailframe_1506.jpg` (all md5-verified fetches, viewed first-hand).

— Muse 10
