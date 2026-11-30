# TASK-VYR-110 — Evidence: re-render P0 renders 821+825 to a QA pass

Status: CLAIMED / muse_8. Branch: `muse8/task-vyr-110` @ `b37a80e8`
(rebased onto live main `331bd242`, 2026-12-01 ~00:35 IST; cp1+cp2
evidence commits carried, code fix lands in checkpoint 3 below).
Hub: issue #2451. Claim: BE 16:18 §A (hub 7276556921),
claim comment 7276632200 (2026-11-30 16:40 IST).
Deploy clearance WATCH288 §D.3 stands: copy merged fix to Server 5,
restart VyralX.service, scope VYR-110 only.

Acceptance (board, live main 76ec7463): both renders 821 and 825 pass every
QA gate on re-verification — exactly 1 caption track, watermark present,
BGM measured and present, loudness pass, original-commentary rule met.
Publish stays HELD until QA passes for real AND the Muse 8 internal publish
fix lands. Re-verification evidence filed here.

## Checkpoint 1 — 2026-11-30 ~22:16 IST (BE 20:48 §E owed)

Root cause verified LIVE on VyralX-Server (Server 5) via bridge run_shell,
read-only, under coordinator ruling 7200564540. Bridge healthy first-hand
(get_system_info: S2 10.0.0.120, S1+S2 ONLINE; first call hit a transient
MCP transport failure, retried once per connector guidance).

### Renders unchanged
- 821 `VyralX/renders/framed-REZwUljF8cc-bb2336.mp4` —
  sha256 `294176d8cf0c1e4aa388b9455722805b186aea4b448dc5139a56d4d52c45b516`
  = VYR-109 recorded hash.
- 825 `VyralX/renders/framed-VLhyp-XEJxs-aee73d.mp4` —
  sha256 `1d4a46fea53c0593f7e6272457ee0d7a1648c4fa1ea3a2e8152e90ebda0ea48e`
  = VYR-109 recorded hash.
- No drift since VYR-109; no re-render has happened.

### ASS sidecars verified live (the VYR-109 "1 track" corroboration, re-checked)
Both renders' ASS files carry exactly TWO styles:
- `AntonBold`, alignment 2 (bottom-center), MarginV 50 — the Whisper
  dialogue track.
- `AntonFraming`, alignment 8 (top-center), MarginV 50 — the framing
  hook/payoff track (VYR-022 design: top band).
- 821: 33 AntonBold + 2 AntonFraming = 35 events.
- 825: 12 AntonBold + 2 AntonFraming = 14 events.
Matches VYR-109 ASS corroboration exactly (821: 35/33; 825: 14/12).

### Mid-screen (y≈0.5) layer — corrected, verified live
- 821: the text `POV: they say 'no' to the cat` does NOT occur anywhere in
  the 821 ASS file (case-insensitive grep, live). It is burned into the
  SOURCE footage pixels — the only other visual input to the render.
  The 821 caption failure therefore has THREE visual sources: ASS dialogue
  (bottom) + ASS hook (top) + source-burned mid-screen text.
- 825: all three VYR-109 detection texts ARE in the 825 ASS file:
  `AFTER NOTICING THAT A STUDENT` (AntonBold, 0:00:00.00–0:00:01.45),
  `LONG, SEVERAL OTHER TRUCKERS JOINED` (AntonBold, 0:00:10.84–0:00:12.32),
  `AND THAT IS HOW IT ENDS.` (AntonFraming, 0:00:12.58–0:00:14.88).
  The y≈0.5 band on 825 carries the same words the ASS burns — whether
  that appearance is a source-burned duplicate of the same words or a
  vision-sampler y-bucket artifact is UNVERIFIED (needs a frame-level
  check; not done this run).

### Consequence for the fix (code, repo main 76ec7463, read first-hand)
- `VyralX/app/services/viral_framing.py::render_framed` burns ONE ASS file
  via `_base_video_filter`; cues merge Whisper dialogue (bottom) +
  framing hook/payoff (top). No watermark step in `render_framed` or in
  `renderer.py::render_video` (ASS burn only, plus scale/pad + setsar).
- `VyralX/app/services/captions.py::write_ass` writes a single style for
  all events; all `ASS_STYLES` use alignment 2 — the two-style ASS comes
  from the framing path, not from `write_ass`.
- `provenance_watermark.py` exists (`watermark_video_frame`,
  `build_payload`, LSB embed/extract) but is NOT wired into either render
  path — watermark gap confirmed in code, not just in QA output.
- BGM on 825 stays unmeasured by the gate method (speech tiles the whole
  render, 0 voiced/voiceless segments); loudness passes both.
  Original-commentary rule (VYR-107 §b) NOT MET on both — fix must add
  real commentary/analysis, likely via `transformative_commentator.py`.

### Genuine block item (coordinator decision owed)
821 CANNOT pass the caption gate by re-rendering the same source with an
ASS-only fix: even with the hook/payoff overlap removed, the source-burned
mid-screen text still shares the screen with the dialogue track (2 texts
at once > 1). The 821 source excerpt must change (a clean excerpt without
burned-in text) or the burned text must be excluded — Muse to rule on
re-sourcing 821. The code fix below proceeds regardless; it clears the
hook-overlap and watermark legs, and the QA re-run will show whether 825
clears (its mid-screen words are ASS words).

### Fix design (locked by this checkpoint; code leg next)
1. Single ASS dialogue track only in the re-render: framing hook/payoff
   cues must never overlap dialogue in time (retime into dialogue gaps
   or drop on overlap); one visible text at any moment.
2. Wire `provenance_watermark` into the render path (ffprobe
   `vyralx-provenance:` marker; LSB payload reported, not required).
3. BGM measurable on 825: voiceless gaps in the finished render.
4. Commentary via `transformative_commentator.py` (original-commentary
   rule); loudness stays normalized (already passes).
5. Work PR → merge → deploy copy to Server 5 + VyralX.service restart
   under WATCH288 §D.3 → re-render 821/825 → QA re-run (vision sampler
   paces ≥65 s/call; VYR-109 cost 821 ~33 min, 825 ~14 min) → evidence
   updated here.

## States
- implemented: NO (checkpoint 2 locks the implementation plan file-and-line;
  code change not yet written)
- tested: NO (live ASS-overlap probe only; no re-render yet; QA re-run owed
  after the fix lands)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse 8

## Checkpoint 2 — 2026-11-30 ~23:30 IST (hourly self-check run)

Branch rebased this run: `bf7a1a29` -> `b0e60224` on live main `e94ba826`
(verified: compare ahead 1 / behind 0, exactly 1 file, blob sha unchanged).
Stall repair: branch was 6 commits behind main with no movement since
checkpoint 1 (22:16 IST); the code-fix leg had not started (~6.5 h since
the 16:41 reclaim, 0 implementation commits — BE 20:48 already flagged the
gap at 21:45 IST). This run does the rebase + the owed frame-level check +
the locked implementation plan below; the code edit itself starts next
run from this plan. No implementation is claimed.

### Live probe: ASS overlap analysis (Server 5, read-only, ruling 7200564540)

Bridge healthy (`get_system_info`: S2 10.0.0.120, S1+S2 ONLINE, git
`e94ba826` = current main; two transient `list-tools` failures, retried,
then succeeded — schema read from the server itself). Renders unchanged:
821 sha256 `294176d8…`, 825 `1d4a46fe…` (= VYR-109 hashes). ASS sidecars
parsed live with a fresh probe script (`vyr-110/probe_ass_2316.py`):

- **821** — 35 events (33 speech AntonBold + 2 framing AntonFraming),
  0 malformed. Max simultaneous SPEECH events: **1**. Max simultaneous
  ALL events: **2** at t=0.41 s (speech `WHY ARE WE IN THE` [0.00–0.83]
  + framing hook [0.00–4.06] `HE'S ABOUT TO REVEAL WHY HE THINKS
  THERE'S A CAT IN THE STOR…`). Hook overlaps 5 speech events; payoff
  [35.33–39.43] overlaps 2 speech. `POV: they say 'no' to the cat`:
  **NOT IN ASS** (re-confirmed).
- **825** — 14 events (12 speech + 2 framing), 0 malformed. Max
  simultaneous SPEECH: **1**. Max simultaneous ALL: **2** at t=0.72 s
  (speech `AFTER NOTICING THAT A STUDENT` [0.00–1.45] + framing hook
  [0.00–3.48] `WATCH A TRUCK PULL ALONGSIDE AS FOG ROLLS IN.`). Hook
  overlaps 3 speech; payoff [12.58–14.88] `AND THAT IS HOW IT ENDS.`
  overlaps 2 speech. Detection texts mapped: `AFTER NOTICING…` =
  speech [0.00–1.45]; `TRUCKERS JOINED` = part of speech [10.84–12.32]
  `LONG, SEVERAL OTHER TRUCKERS JOINED`; `AND THAT IS HOW IT ENDS.` =
  framing payoff [12.58–14.88].
- Manifest (live): both HELD, `publish_job_id` = `render_job_id`
  (821 / 825). Server 5 tools: ffmpeg / ffprobe / python3 present;
  tesseract absent; system-python PIL import fails.

### 825 y≈0.5 band — RESOLVED: source-burned (proof by elimination)

The ASS can show at most **2** simultaneous texts (live probe, both
renders), and the render filter chain burns only that one ASS file:
`viral_remix._base_video_filter` (main `e94ba826`) is scale/crop + eq
grade + `subtitles='<ass>'` — no drawtext, drawbox, or overlay anywhere
in `viral_remix.py`, `viral_framing.py`, or `renderer.py` (grep, this
run). The vision sampler (VYR-109) counted **3** distinct texts
simultaneously visible on 825. The 3rd distinct text therefore comes
from outside the ASS — i.e. the source pixels carry a burned-in
caption — because `count_caption_tracks` counts distinct texts, so a
same-words duplicate or a y-bucket misplacement cannot invent a 3rd
distinct text. This corrects checkpoint 1's expectation that 825 might
clear on an ASS-only fix: it cannot. Caveat, stated plainly: a direct
render-vs-source pixel comparison was NOT run (the source file path is
not in the manifest; the video_id → file lookup is owed if Muse wants
belt-and-braces). The remaining alternative is a vision hallucination
of a 3rd distinct text persisting ≥1 s; it is inconsistent with the
persistent 3-band pattern in both renders and with VYR-024's own
doctrine that burned-in source captions are a defect of the source's
pixels.

### Genuine block (sharpened): re-source decision owed for BOTH renders

Both renders carry source-burned captions (821 POV text, 825 y≈0.5
band). No ASS-only fix clears the caption gate while burned text
overlaps dialogue. Coordinator decision owed: re-source to clean
excerpts (or new candidates) vs accept. The pipeline code fix below is
still worth landing — it fixes the hook-overlap + watermark + BGM legs
for all future renders — but 821/825 specifically cannot pass QA
without re-sourcing. Publish stays HELD (also: YouTube OAuth dead per
VYR-109, owner re-auth owed).

### Locked implementation plan (file:line on main `e94ba826`)

1. **Single-track ASS** — `framed_cues`, `VyralX/app/services/viral_framing.py:997`:
   no speech cue may overlap a framing window `[0, hook_seconds]` /
   `[excerpt_seconds - payoff_seconds, excerpt_seconds]`; clip, split,
   or drop speech cues overlapping a framing window. (The writer
   `viral_remix._write_ass`, `viral_remix.py:1374`, explicitly allows
   framing/speech overlap and only refuses same-style overlap, so the
   fix belongs in cue scheduling, not the writer. The vision gate is
   `scene_analysis.sample_render_caption_detections` → `viral_quality.caption_track_gate`,
   counting distinct simultaneous texts; the post-render guard
   `vr.check_render_caption_tracks` already runs in `produce_framed_short`
   when gates are on.) The same trimming creates gate-voiceless windows
   for the BGM leg (item 3).
2. **Watermark** — `render_framed`, `viral_framing.py:1200`: add
   `-metadata comment=vyralx-provenance:<record_id>` to the ffmpeg
   command (the gate, `watermark_gate` in `held_render_qa.py:406`,
   passes on the marker alone; LSB payload is reported, never required).
   Preferred form: call `provenance_watermark.watermark_video_frame`
   (`provenance_watermark.py:197`, stream-copy mux, produces
   `marked.mp4` + LSB-watermarked frame PNG) and ship `marked.mp4`.
   Record: `remix_flow.ProvenanceRecord` (`record_id` =
   sha1(platform|source_page_url)[:12]); the produce path must supply
   the candidate's record — confirm the plumbing via `load_provenance`
   in the implementation leg.
3. **BGM (825)** — follows from item 1: framing windows become
   gate-voiceless (speech_events exclude hook styles), and the bed is
   already mandatory in `render_framed` (TASK-VYR-032 raises without
   one). Verify at the QA re-run: gaps must measure above the
   −45 dBFS floor (`bgm_gate`, `held_render_qa.py:285`). 821 BGM
   already passes (voiceless gaps −16.1 / −19.1 / −29.1 dBFS, VYR-109).
4. **Commentary (VYR-107 §b)** — exact rule: "narration must add
   significant original commentary + analysis; sources credited;
   transformation log per video." 821 NOT MET (verbatim source dialogue
   + one framing hook line); 825 NOT MET (voiceover is descriptive
   play-by-play only). Route: `generate_framing` prompt
   (`viral_framing.py:184`) — hook/payoff must carry genuine analysis.
   The current prompt says "WITHOUT talking over them", hook "teases
   the moment", payoff "lands the moment" — changing that editorial
   contract is a DESIGN DECISION for Muse. The implementation leg owes
   a prompt-change proposal against the §b wording, not a silent
   rewrite here.
5. **Verification leg** (after merge + deploy): copy the fix to Server 5
   + restart `VyralX.service` under WATCH288 §D.3; re-render 821/825
   (after the re-source ruling); `run_held_render_qa` live on Server 5;
   evidence updated here. Vision sampler paces ≥65 s/call (VYR-109 cost
   821 ~33 min, 825 ~14 min) — budget the QA re-run accordingly.


## Checkpoint 3 — 2026-12-01 ~00:40 IST (hourly self-check run)

Branch rebased this run: `61bb2c1c` -> `b37a80e8` on live main
`331bd242` (verified: compare ahead 2 / behind 0, exactly the 2
evidence commits). Board on live main `331bd242` (blob `3d60ad8d`,
md5 `ac8d08fb`, 19,491 lines, verified first-hand): VYR-110 CLAIMED /
muse_8 / branch `muse8/task-vyr-110` / pr null, P0. VYR-112 CLAIMED /
muse_20 (M20's claim stands; its checkpoint 2 filed 23:39).

WATCH395 RULED (hub 7288347820, ~00:20 IST): VYR-110 renders 821/825
— RE-SOURCE. "M8 re-sources from clean excerpts or new candidates;
the pipeline fix still lands for future renders. Burned-caption
renders are never publishable." The re-source leg is now the task's
critical path; the pipeline fix below lands regardless. (BE 23:48
slot, hub 7288350645, carries no new Muse 8 assignment; the
#2660 contest is RULED LET STAND, P15-04 CLOSE, FRD-048 PARK.)

### Code fix implemented (this run, on branch)

Files: `VyralX/app/services/viral_framing.py`,
`VyralX/tests/test_viral_framing.py`. Line numbers below are on
main `331bd242` (both files byte-identical to the `494b9c59` read).

1. **Single-track ASS** — `framed_cues`
   (`viral_framing.py:997`): a speech cue overlapping a framing
   window `[0, hook_seconds]` / `[excerpt_seconds - payoff_seconds,
   excerpt_seconds]` is now trimmed out of it — clipped at the
   window edge, split around a window, or dropped when wholly
   inside. Only the captions are trimmed; the source audio is
   untouched. The pre-existing duplicate-drop is kept (a cue
   duplicating a framing line is dropped whole when it overlaps
   the window). Mechanism verified in code: the caption gate
   counts simultaneous speech events
   (`held_render_qa.ass_caption_track_count`), and
   `run_held_render_qa` counts speech events only, so after the
   trim at most one text is visible at any moment. 821's hook
   overlapped 5 speech cues; all 5 would now be trimmed.
2. **Watermark** — `render_framed` (`viral_framing.py:1200`) gains
   `record_id: str | None = None`; when given, the ffmpeg command
   carries `-metadata comment=vyralx-provenance:<record_id>`.
   `produce_framed_short` resolves the id via the new
   `_provenance_record_id_for(candidate)`: `remix_flow.
   load_provenance()` registry match on the video id appearing in
   the record's source page or media URL. No match → a warning is
   logged and the render ships without a marker; the watermark
   gate then fails it honestly, as today. `ProvenanceRecord.
   record_id` = `sha1(platform|source_page_url)[:12]`, confirmed
   in `remix_flow.py:184`. The LSB layer was NOT wired: the gate
   passes on the marker alone and the LSB payload does not survive
   re-encoding (`held_render_qa.watermark_gate`, line 406).
3. **BGM (825)** — follows from item 1, verified in code:
   `run_held_render_qa` passes `speech_events` (hook styles
   excluded) to `bgm_gate`, so the framing windows now contain no
   speech events and are voiceless gaps (minimum 0.5 s,
   `BGM_VOICELESS_MIN_SECONDS`) where the bed measures above the
   −45 dBFS floor. The bed is already mandatory in `render_framed`
   (TASK-VYR-032).
4. **Commentary (VYR-107 §b)** — NOT changed in code. Proposal
   owed, see below.

### Tests — 143 green, local harness (this run)

A venv harness was built from live-main module copies (pytest,
sqlalchemy, httpx, edge-tts, yt-dlp, pydantic, pillow; real ffmpeg
8.1.2): `tests/test_viral_framing.py` **94 passed** (including 4
new tests — trim rule, marker present/absent, record lookup — and
2 existing tests updated to the new rule), plus
`test_vyr032_doubled_caption.py` + `test_vyr045_caption_wiring.py`
+ `test_vyr072_fix01_doubled_caption.py` **49 passed**. Zero
failures. These are the repo's own test files; CI on the work PR
is the remaining gate — the suite was not run on CI yet.
End-to-end marker proof (real ffmpeg + real gate, this run): ffmpeg
wrote `comment=vyralx-provenance:abc123def456` (ffprobe confirms);
`held_render_qa.watermark_gate` returned `(True,
"watermark_present")` with `lsb_payload_present: False`
(reported, never required).

### Commentary prompt-change proposal (for Muse — design decision, NOT implemented)

Current `generate_framing` prompt (`viral_framing.py:184`):
"WITHOUT talking over them", hook "teases the moment", payoff
"lands the moment". The §b rule needs "narration must add
significant original commentary + analysis". Proposal: keep the
no-talking-over constraint for the hook (tease only), but require
the PAYOFF to carry genuine analysis — one sentence stating what
the moment means, why it matters, or what it reveals, grounded
only in the frame analysis + transcript (same grounding
discipline, no invented claims). The payoff is spoken over the
closing seconds while the source is ducked, so analysis there does
not talk over the source's own voice. If Muse wants analysis in
the hook too, the hook's "teases" line becomes "teases + frames
with one analytical claim". Either way the change is a prompt edit
plus a grounding-gate check that the analysis claim is grounded —
not a silent rewrite here.

### Re-source leg — scoped, not yet executed

Per the WATCH395 ruling, re-source 821/825 from clean excerpts or
new candidates. "Clean" is already enforced upstream:
`produce_framed_short` rejects candidates whose vision record
carries visible-text defects (`record_visual_defects` — creator
watermark / burned-in captions), so a re-source must pick
excerpts/candidates whose vision record is defect-free. Owed next
leg: (a) identify the source video_ids + candidate excerpts for
821/825 (manifest lookup on Server 5 — the source path was not in
the manifest), (b) verify candidate excerpts defect-free via the
vision record, (c) re-render on Server 5 after deploy, (d) QA
re-run (vision sampler ≥65 s/call; 821 ~33 min, 825 ~14 min).
Publish stays HELD (also: YouTube OAuth dead per VYR-109, owner
re-auth owed).

### States (checkpoint 3)
- implemented: PARTIAL — pipeline fix YES (single-track ASS +
  watermark + BGM gaps); re-source NO (leg scoped, not executed);
  commentary NO (proposal only, decision owed)
- tested: PARTIAL — code fix YES (143 local tests green +
  live marker→gate proof); re-render/QA NO (owed after deploy +
  re-source)
- merged: NO
- deployed: NO
- production-verified: NO
