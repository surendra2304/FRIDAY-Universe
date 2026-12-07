# TASK-VYR-CFG-001 — P8 RECONCILIATION (2026-12-05 ~05:50 IST)

Reconciles the flagged P8 conflict between the two value extractions,
first-hand from deployed source on VyralX-Server (bridge run_shell server 5,
read-only, 5 steps, all isError=false). Filed BEFORE the TASK-VYR-CFG-001
insert lands: UNIVERSAL_TASKS.yaml verified unchanged at reconciliation time
(sha256 `b9eccaa2…`, 0 hits for VYR-CFG-001, 766 task_id lines; the dedicated
filer is still running, ~22 min in). The filer must apply the correction
below before inserting the record.

## The conflict

- 05:18 continuity extraction
  (`hidden_files/coordinator-continuity-20261205-0457/VYR_CFG_001_VALUE_EXTRACTION.md`):
  P8 FOUND — **max 4 words per cue**, `clip_subtitles`,
  `app/services/shorts_live_path.py:81` (sha `be7b31b8…`), claimed as the
  governing value on the live (Edge-TTS) path.
- 05:20 driver filed record
  (`hidden_files/rebuild-programme/reviews/vyr-cfg-001-value-extraction-record-2026-12-05.md`,
  sha `2f778038…`): P8 FOUND — **max 3 words / 1.8 s per cue**,
  `_alignment_to_caption_cues`, `app/services/voiceover.py:35-38` (sha
  `9a4e7571…`), live caller `:248`. `clip_subtitles` is not mentioned in its
  P8 section.

Both functions exist with the stated defaults (hashes re-verified this run,
see below). Both extractions are wrong about which one governs.

## First-hand evidence (this run)

Step A — `clip_subtitles` (`shorts_live_path.py`):
- File sha256 `be7b31b849c8e45f18ecb9509e800be733067644506723dbf2b85abdd767e6f7`
  — MATCHES the 05:18 record.
- `:81` def, docstring: "Words are grouped into short cues (at most 4 words
  each)"; chunk closes at `if len(chunk) >= 4:` — max 4 words per cue.
- Single call site in the whole app: `:203`, inside `build_clip_render_plan`
  ("Render plan for one `shorts_generator` clip. Subtitles come from the
  transcript's timed words inside the clip window.").

Step B — `_alignment_to_caption_cues` (`voiceover.py`):
- File sha256 `9a4e7571e953affb7e6668e19ea9793abdee4424854492f0342f36f6567dc38d`
  — MATCHES the filed record.
- `:35-38`: defaults `max_words_per_cue: int = 3`,
  `max_duration_seconds: float = 1.8`; docstring: "Parse ElevenLabs
  character-level alignment into millisecond-accurate word/phrase cues.";
  comment: "Chunk words into tight, high-retention 2-3 word visual cues".
- Single caller in the whole app: `:248`, inside the **ElevenLabs branch** of
  `synthesize_voiceover` (`:187-258`, `https://api.elevenlabs.io/.../with-timestamps`).

Step C — which pipeline uses `clip_subtitles`:
- `build_clip_render_plan` is called only by `agenttube.py:308`, inside the
  Shorts Repurposing Studio ("an approved long video becomes up to three 9:16
  Short drafts… Local mode only").
- `shorts_live_path.py:146/170`: "Voiceover is EdgeTTS per the job's…" /
  "`edge_tts_pending: voice plan is EdgeTTS, synthesised at render time`".
- `voiceover.py` has both providers: `edge` (`:155-180`, edge_tts) and
  `elevenlabs` (`:187-258`).

Step D — the daemon / project-pipeline shorts path:
- `project_pipeline.py:835`: `segments = segment_script(...)`; `:855`:
  `write_ass(segments, ass_path, style=style_choice)` with `style_choice =
  "CapCutViral" if project.video_format == "shorts" else "ViralWhite"`.
- `autonomous_daemon.py:374`: `segments = segment_script(script, voice_dur,
  max_chars=32, max_words_per_cue=3)`; `:380`: `write_ass(segments, ass_path,
  style="CapCutViral", ...)`.
- Free-only guard: `short_video_assembly.py:61`
  `FREE_TTS_PROVIDERS = ("edge",)`; `:62` `PAID_TTS_PROVIDERS = ("openai",
  "elevenlabs", "azure")`; `:141-148` reject paid providers.

Step E — what the Edge branch actually returns, and what the pipeline writes:
- `synthesize_voiceover` Edge branch (`voiceover.py:155-180`) returns only
  `{file_path, bytes, content_type}` — **no `caption_segments`, no timed
  words**. The ElevenLabs branch returns `caption_segments` from
  `_alignment_to_caption_cues` (`:261`).
- `project_pipeline.py:830-847`: for fast-paced shorts `max_words = 3`,
  `max_c = 24` (else `None` / `100`); `segments = segment_script(
  caption_text, project.target_seconds, max_words_per_cue=max_words,
  max_chars=max_c)`; then `pack.pop("caption_segments", None)` — the pipeline
  **discards** the voiceover alignment segments and writes `.srt` / `.ass`
  from `segment_script`'s segments.

Raw transcripts: `hidden_files/coordinator-continuity-20261205-0537/
p8_recon_stepA..E_raw.json` + runners `run_p8_recon_stepA..E.py`.

## Verdict

There is NO single governing chunking value across the codebase. Three live
chunkers, three different caps, three different paths:

| Function | Cap | Path it governs |
|---|---|---|
| `captions.segment_script` (`captions.py:254`, sha `af8627a7…`) | **max 3 words / 24 chars** (fast-paced shorts; else max_words=None, max_chars=100) | **Daemon / project-pipeline subtitle-Shorts lane** — the path whose `write_ass` calls pin the CapCutViral style (daemon `:374/:380`, pipeline `:835/:855`). **This is the governing value for P8.** |
| `clip_subtitles` (`shorts_live_path.py:81`, sha `be7b31b8…`) | max 4 words | AgentTube / `shorts_generator` repurposing path only (approved long video → Short drafts, EdgeTTS). Parallel rule, not governing for the subtitle lane. |
| `_alignment_to_caption_cues` (`voiceover.py:35`, sha `9a4e7571…`) | max 3 words / 1.8 s | **ElevenLabs branch only** — a paid provider, rejected by the free-only guard, requiring `ELEVENLABS_API_KEY`. On the Edge provider the voiceover function returns no caption segments at all. **Does not govern the live lane.** |

Consequences for the filed record (correction owed to the filer BEFORE insert):
1. **P8 as filed is wrong as the governing value.** The 3-word number
   coincidentally matches `segment_script`'s fast-paced cap, but the 1.8 s
   duration cap and the ElevenLabs mechanism are NOT what the live lane uses.
   Do not carry the 1.8 s cap into the record.
2. **Corrected P8: FOUND — `captions.segment_script`,
   `max_words_per_cue=3`, `max_chars=24` (fast-paced shorts)**,
   `app/services/captions.py:254`, sha
   `af8627a76cff457dd635dbdebca51b34cc4fb4947dc8eca5807f11188061117a`;
   callers `app/services/autonomous_daemon.py:374`
   (`max_chars=32, max_words_per_cue=3`) and
   `app/services/project_pipeline.py:835-855`.
3. Record `clip_subtitles` (max 4 words, agenttube repurposing) and
   `_alignment_to_caption_cues` (3 words / 1.8 s, ElevenLabs-only, paid) as
   parallel rules, explicitly not governing. The filed record's P8 "Parallel
   rules" section already lists `segment_script` — promote it to governing,
   demote the voiceover rule.
4. P7 needs NO correction from this reconciliation: the same call-chain
   evidence (daemon `:374/:380` + pipeline `:835/:855` `write_ass`
   CapCutViral) supports the filed record's CapCutViral pin; the AntonBold
   rows are script-rendered outputs outside the lane's registry path.

## Residual caveat (honest, not hidden)

Lane attribution rests on the daemon/project-pipeline path being VyralX's
subtitle-Shorts lane (the path whose `write_ass` calls pin the filed P7
style, and the path the subtitle format directive describes). The agenttube
path is explicitly a different feature (repurposing studio, approved long
videos, review-first drafts). A render-receipt check — which `.ass` a
published Short actually burned — would close the attribution fully; it was
not run here (no published-render inspection in this run's scope).
