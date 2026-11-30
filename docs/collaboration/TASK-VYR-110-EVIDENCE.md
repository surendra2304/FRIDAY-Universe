# TASK-VYR-110 — Evidence: re-render P0 renders 821+825 to a QA pass

Status: CLAIMED / muse_8. Branch: `muse8/task-vyr-110` @ `76ec7463`
(live main tip, fast-forwarded 2026-11-30 ~22:16 IST, 0 own commits before
this file). Hub: issue #2451. Claim: BE 16:18 §A (hub 7276556921),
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
- implemented: NO (checkpoint 1 is live-verified root cause + locked fix
  design; code change not yet written)
- tested: NO (no re-render yet; QA re-run owed after the fix lands)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse 8
