# TASK-VYR-CFG-001 — Adjudication of the P7/P8/P9 Conflict (2026-12-05 ~06:02 IST)

Coordinator adjudication, decided first-hand from the two filed reconciliation records
(not from summaries). The dedicated TASK-VYR-CFG-001 filer was put on HOLD before
any insert landed (UNIVERSAL_TASKS.yaml verified with NO TASK-VYR-CFG-001 entry at
~06:00 IST, sha b9eccaa2…).

## The two reconciliations

A. Coordinator-continuity (~05:50 IST):
`hidden_files/rebuild-programme/reviews/vyr-cfg-001-p8-reconciliation-2026-12-05.md`
(7,532 bytes, sha f8b8889b…). Pins the subtitle lane to `captions.segment_script`
(max 3 words / 24 chars, fast-paced shorts) via the daemon (`autonomous_daemon.py:374`)
+ pipeline (`project_pipeline.py:835/:855`) call chain, with `write_ass` style
CapCutViral. Calls `clip_subtitles` (max 4) repurposing-only and
`_alignment_to_caption_cues` (3 words / 1.8 s) ElevenLabs-only. Concedes in its own
residual caveat: "A render-receipt check — which .ass a published Short actually
burned — would close the attribution fully; it was not run here."

B. Coordinator-driver (~05:49–06:00 IST):
`hidden_files/coordinator-driver-20261205-0548/VYR_CFG_001_P7_P8_P9_RECONCILIATION.md`
(8,139 bytes, sha f1319bd1…). Pins the live path to
`viral_remix.produce_viral_short` → `render_scene_timed` (:1218) → `_write_ass`
(:1364) + `_cues_from_words` (:598). P7 FOUND AntonBold (verbatim row in the
newest renders' .ass files); P8 FOUND max 4 words / target 3 / max 26 chars;
P9 FOUND original audio 0.20 / music bed 0.10 / amix + loudnorm I=-14, NO sidechain.
Findings: `shorts_live_path.execute_render_plan` has ZERO callers in `app/`;
`captions.write_ass` output dir `data/subtitles/` is EMPTY (no CapCutViral .ass
exists on disk); newest renders are ALL viral_remix outputs
(`renders/viral-*.mp4` Dec 2 19:29–20:28 UTC, each with a same-stem .ass carrying
the AntonBold row), including `viral-D6B5VZk9fv0-68dd77.mp4` (Dec 2 20:28 UTC),
the render of the Dec-3 published video 2 (awv11nho72s).

## Adjudication method

The CFG-001 record documents the values that govern the current subtitle Shorts'
ACTUAL rendering. The decisive evidence is therefore output evidence (what the
published Shorts' renders actually burned), not call-chain inference (which
functions the code could call). Both reconciliations agree on the file hashes
(no drift), so this is purely an attribution question.

## Verdict: the DRIVER reconciliation governs (B)

Reasons, in order:
1. Output evidence beats call-chain inference. The newest renders — including the
   exact render of published video 2 — carry AntonBold .ass files. The CapCutViral
   path's output directory is EMPTY: no CapCutViral .ass exists on disk. A call
   chain that produces no output does not govern the lane's output.
2. Reconciliation A concedes the decisive check was not run. Its own residual
   caveat names the render-receipt check as the closer; reconciliation B ran
   exactly that check (newest renders' .ass rows + the published video 2 render).
3. The two reconciliations are not in conflict on the underlying facts: A does not
   dispute that the newest renders carry AntonBold, and B does not dispute that
   the daemon calls `segment_script`. The dispute is only which path's output the
   lane ships — and that is settled by (1).
4. The P8 number converges: both reconciliations place the number 4 in the live
   lane (A's `clip_subtitles` max 4; B's `_cues_from_words` max 4 / target 3 /
   max 26 chars). The 1.8 s cap is ElevenLabs-only under BOTH reconciliations
   and does not govern. The 24-char value (A's `segment_script` fast-paced cap)
   belongs to the daemon/pipeline path, which produced no output.

## Table to file (driver table)

- P7 FOUND — AntonBold row verbatim:
  `Style: AntonBold,Anton,120,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,1.2,0,1,13.0,0,2,50,50,400,1`
  — `app/services/viral_remix.py` `_ASS_HEADER` (:1300–1312) + `_write_ass` (:1364),
  sha 86213a3e…. Caveat: `_write_ass` (:1400) uses a framing style row only for
  cues flagged `framing`; newest renders show AntonBold only.
- P8 FOUND — at most 4 words per cue, target 3 words, max 26 characters per cue
  — `app/services/viral_remix.py` `_cues_from_words` (:598; break rule :612:
  `len(text) > 26 or len(row) >= 4`) + `_phrase_chunks` (:555; defaults
  `target=3, max_words=4, max_chars=26`), sha 86213a3e…. Record
  `_cues_from_words` as governing (it feeds the render).
- P9 FOUND — live path: original audio `volume=0.20`; music bed `volume=0.10`;
  mixed via `amix`, then `loudnorm=I=-14:LRA=9:TP=-1.5`; NO sidechain compressor
  on this path — `app/services/viral_remix.py` `render_scene_timed` (:1268–1280),
  sha 86213a3e…. Record the config/mixer values (bgm 0.20 / ducking −16 dB /
  sidechain 0.08:5:25:350) and the 0.22 daemon default as OTHER-PATH values only
  (mixer/studio paths, not applied on the live render path).
- P4 / P5 / P6 unchanged: all NONE_FOUND as specified (both extractions agreed).
  Nearest values recorded, not governing: P4 live-path dwell = word-boundary span
  via `_cues_from_words`; P5 150 WPM / 2.45 WPS; P6 cue-level keyword colour only.
- Superseded alternative (record, do not file as governing): reconciliation A's
  `segment_script` values (max 3 words / 24 chars, CapCutViral) are the
  daemon/pipeline path's values; that path produced no output (data/subtitles/
  empty). The continuity extraction's `clip_subtitles` max-4 value is the
  repurposing-studio path (agenttube), not the subtitle lane. The 1.8 s cap is
  ElevenLabs-only and governs nothing here.

## Residual caveat (carried into the record)

The TASK-VYR-059 lane entry point was not traced by a call chain to
`produce_viral_short` in this adjudication; the pin rests on newest-output
evidence + the dead-code/empty-dir findings. A future lane-entry trace could
refine it, but it cannot revive the three dead writers (shorts_live_path
`execute_render_plan` zero callers; `voiceover._alignment_to_caption_cues`
ElevenLabs-only; `captions.write_ass` output dir empty).

## Filer instruction (next step)

The filer (on HOLD, no insert landed) is to apply THIS table — not reconciliation
A's table and not the original continuity extraction table — when the insert is
authorised after its HOLD report arrives. The GATE-002 fallback mapping stands:
P4/P5/P6 (NONE_FOUND) map to the FALLBACK_PROVISIONAL record; P7/P8/P9 need no
fallback. This adjudication is NOT a production-verification of VyralX subtitles
(no live behavioural probe of a rendered Short under this task).
