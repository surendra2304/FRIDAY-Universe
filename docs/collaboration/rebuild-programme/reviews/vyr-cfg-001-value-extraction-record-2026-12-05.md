# TASK-VYR-CFG-001 — VALUE EXTRACTION RECORD (2026-12-05 ~05:20 IST)

Filed by the coordinator-driver run. This is the record the sweep-5 queue
entry owed: one governing VALUE + PATH + SHA256 per probe, extracted from
the sweep-5 host log and the source files it names — then the filing of the
TASK-VYR-CFG-001 record itself.

## Basis (first-hand)

- Sweep 5 executed 2026-12-05 ~04:50 IST (bridge run_shell server 5,
  script `vyr_cfg_sweep5.sh` sha
  `d5086ab99a66f1df30bbed82837a0f92afcbb310ae230dbd13ea82b509ea4357`):
  `SWEEP_SOURCE_INTEGRITY=COMPLETE`, 589 files, hash inventory MATCH_P3,
  service state UNCHANGED. Full result:
  `hidden_files/coordinator-driver-20261205-0248/VYR_CFG_001_SWEEP5_RESULT.md`
  (sha 69203ac7…).
- Extraction steps 1–8, this run, read-only via bridge run_shell server 5:
  the saved host log `/tmp/vyr_cfg_sweep5.log` (625,635 bytes / 4,819
  lines) plus the already-hashed source files the log names. Raw
  responses: `hidden_files/coordinator-driver-20261205-0518/
  vyr_cfg_extract_step1..8_raw.json` and runners `run_extract_step1..8.py`.
  NO new sweep was executed (none needed — integrity is COMPLETE; the
  30-minute window rule was respected throughout). The live `.env` was
  never read (hash only: `df1bdbd1…`). No `.env.bak*` line was fetched or
  copied in any step (credential hygiene — see Security note).
- Service: `VyralX.service`, active, MainPID 316178, WorkingDirectory
  `/opt/friday_universe/VyralX`.
- Every SHA256 below was re-verified this run against the P3 manifest (or
  the sweep-5 SOURCE_PATH lists) unless marked otherwise.

## Result table

| Probe | Disposition | Value (exact, as deployed) | Governing path | SHA256 |
|---|---|---|---|---|
| P4 dwell bounds | NONE_FOUND (no configured min/max constants exist) — governing derived rule recorded | Dwell is derived, not configured: `calculate_subtitle_timing` groups words into chunks of ≤5 words; `time_per_word = duration / len(words)`; cue start/end from cumulative word times, rounded to 3 decimals, clamped to [0, duration]. No `min_dwell`/`max_dwell` key exists anywhere in the 589-file set (P4 matched 7 lines only). Derived bounds per render: min = 1 word × time_per_word, max = 5 words × time_per_word. | `app/agents/real_money_printer.py:194` (live caller `:336`) | `f80dd608490da04ef24715fba564c1e36aa9e775f9b1fc9265a4cb0a3619c07e` |
| P5 reading speed (CPS) | NONE_FOUND (filed as such — see decision below) | No characters-per-second parameter exists. Nearest governing values (WORDS, not characters): `_WORDS_PER_MINUTE = 150.0`, `_WORDS_PER_SECOND = 2.45`. | `app/services/short_video_assembly.py:51` / `app/services/viral_framing.py:60` | `9b61ad0bb3def38c9fb9254ac09775d43a8f42489b8ce74b5885d2ddee04f10b` / `f5f0f9cceb798ed06ae251b8b8a3890d34d42ed0c801b3a14bbf32b4a53fc512` |
| P6 highlight tolerance | NONE_FOUND (no such parameter exists) | No spoken-word highlight tolerance parameter exists. Highlighting is keyword colouring in `write_ass` (`highlight_color` per style), with no timing tolerance. Nearest values recorded, neither governing: `sync_tolerance: float = 0.3` — a dead default (`generate_subtitles`, no callers in app code, parameter unused in the function body); `SYNC_CAPTION_MAX_S = 0.50` — a QA gate threshold, not a highlight tolerance. | `app/services/video_editor.py:307` / `app/services/packaging.py:256` | `752148ac7571ffcdb912289af50b1496da40e3618cd26dd215f206e8aff84721` / `c1eedfcefa66cf1a200cff0b5546766edb167129016c85ee8e629495b306b12c` |
| P7 ASS style block | FOUND (Shorts-path style) | `Style: CapCutViral,Arial Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB0000000,-1,0,0,0,100,100,0,0,1,8,4,2,40,40,640,1` — Fontname Arial Black, Fontsize 78, Spacing 0, Outline 8, Alignment 2, MarginL 40, MarginR 40, MarginV 640; highlight_color `&H0000FF00` (Neon Green). | `app/services/captions.py` (`ASS_STYLES` dict, `write_ass` style builder) | `af8627a76cff457dd635dbdebca51b34cc4fb4947dc8eca5807f11188061117a` |
| P8 chunking rule | FOUND | `_alignment_to_caption_cues(max_words_per_cue=3, max_duration_seconds=1.8)` — cues of at most 3 words or 1.8 s, whichever first; cue end ≥ start+0.1, cleaned to min 0.2 s duration. | `app/services/voiceover.py:35-38` (def), `:69-86` (chunk loop); live caller `:248` | `9a4e7571e953affb7e6668e19ea9793abdee4424854492f0342f36f6567dc38d` |
| P9 BGM ducking | FOUND (Settings-governed) | `bgm_default_volume = 0.20`, `bgm_ducking_attenuation_db = -16.0`; filter chain `sidechaincompress=threshold=0.08:ratio=5:attack=25:release=350`. | `app/config.py:286-287`; implementation `app/services/audio_mixer.py:60-75` (live callers `montage.py:88`, `renderer.py:145`) | `a7ea48a51c3dceedad973dd17a821f9ae0cd8e9ec50fc16ad126df5b65b4e70e` / `bc41dee99f9f6fde525353e27c21ed63a91b9f1a8902e9d8dd974517128cbccd` |

## Per-probe evidence notes

### P4 — dwell (NONE_FOUND for constants; rule recorded)
- The P4 regex matched exactly 7 lines across the whole 589-file set;
  none is a min/max dwell constant. The only dwell-deriving rule is
  `calculate_subtitle_timing` (`real_money_printer.py:194`, body read
  this run, lines 185–280; hash re-verified `f80dd608…`, matches P3).
  It IS a live path: called at `real_money_printer.py:336` in the
  MoneyPrinter pipeline (and by `tests/test_real_deep_layer1.py`).
- Related live rule, second timing path: `captions.segment_script`
  (`captions.py:254`) — at most two cues per second (up to four when
  `max_words_per_cue` is specified); `max_chars=100` default. Live
  callers: `autonomous_daemon.py:374` (`max_chars=32,
  max_words_per_cue=3`), `project_pipeline.py:835`,
  `voiceover.py:332`, `shorts_factory.py:120`.
- The P4 NONE_FOUND maps to the GATE-002 provisional fallback (design
  §6.6: dwell is one of the three permitted fallback activators).

### P5 — CPS (NONE_FOUND; re-specification NOT done)
- Decided in sweep 5 by manual source-chain review (zero true `cps` hits;
  only MCP-protocol false positives) and confirmed by this run's
  extraction: no CPS parameter exists.
- COORDINATOR/FILER DECISION (this run): file as NONE_FOUND with the
  nearest WPM/WPS values noted. Do NOT re-specify the probe to WPM at
  filing time — the probe as designed asked for CPS, and the design
  forbids converting a different unit into CPS unless the deployed source
  explicitly specifies the conversion (it does not). A re-specified
  WPM probe is a programme decision for a future run, if ordered.
- The P5 NONE_FOUND maps to the GATE-002 provisional fallback.

### P6 — highlight tolerance (NONE_FOUND)
- Full-set evidence: 6 `tolerance|karaoke` lines total, zero `karaoke`
  hits. The six: `_RENDER_BINDING_DURATION_TOLERANCE = 1.0`
  (`viral_framing.py:1369`, render-binding duration, not highlight);
  `sync_tolerance: float = 0.3` (`video_editor.py:307`, dead default —
  `generate_subtitles` has no callers in app code and never references
  the parameter in its body, verified lines 303–343); diagram-layout
  overlap tolerances (`real_diagram_design.py:647,1911`, unrelated).
- The highlight mechanism itself: keyword colouring in
  `captions.write_ass` (`highlight_color` per style, word wrapped in
  `{\c…&}…{\r}`), with no timing tolerance anywhere in the path.
- The P6 NONE_FOUND maps to the GATE-002 provisional fallback.

### P7 — ASS style (FOUND, Shorts path)
- The governing registry is `ASS_STYLES` in `captions.py` (6 styles:
  ViralWhite, CapCutViral, CyberNeon, CleanWhite, ViralYellow,
  BoldRed). `write_ass` emits ALL six Style rows into every `.ass`
  file; the ACTIVE style is the one named in the Dialogue lines.
- Active-selection proof for the Shorts path (two independent live call
  sites + the format rule): `project_pipeline.py:853`
  `style_choice = "CapCutViral" if project.video_format == "shorts"
  else "ViralWhite"`; `autonomous_daemon.py:380`
  `style="CapCutViral"`. `write_ass` default is ViralWhite
  (`captions.py:164`).
- Generated-output cross-check (this run): trial `.ass` files carry the
  registry rows verbatim (e.g. `data/vyr077_trial_20261126-183949/
  clip_run/clip.ass`, sha `e0a2facd…`, matches P3; its Dialogue lines
  use ViralWhite). Scope caveat: script-rendered outputs use hardcoded
  rows outside this registry — `renders/viral-MF1o8Nvp2ow-78b953.ass`
  Dialogue lines use AntonBold (file sha `cbaaf9df…`); `scripts/
  render_wide_uncompressed_shorts.py:135` uses WideSynced / Montserrat
  Black 105. Those paths are NOT governed by `ASS_STYLES`.
- Rendered CapCutViral row (from the `write_ass` style builder,
  `captions.py:230-241`; MarginL/MarginR are hardcoded 40/40 there):
  `Style: CapCutViral,Arial Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,
  &HB0000000,-1,0,0,0,100,100,0,0,1,8,4,2,40,40,640,1`.

### P8 — chunking (FOUND)
- `_alignment_to_caption_cues` (`voiceover.py:35-38`): defaults
  `max_words_per_cue: int = 3`, `max_duration_seconds: float = 1.8`;
  chunk loop `:69-86` closes a cue at either limit; live caller
  `voiceover.py:248` (ElevenLabs alignment path).
- Parallel rules (same file set, recorded for completeness):
  `captions.segment_script` (`max_chars=100` default; daemon calls with
  `max_chars=32, max_words_per_cue=3`; project_pipeline uses
  `max_words=3`/`max_chars=24` for fast-paced shorts, else `100`);
  scene-level `_SCENE_WORDS = 18` in `short_video_assembly.py:53`
  (sha `9b61ad0b…`) — scene chunking, not cue chunking.

### P9 — BGM ducking (FOUND, with a precedence caveat)
- Settings-governed values (`app/config.py:286-287`):
  `bgm_ducking_attenuation_db: float = -16.0`,
  `bgm_default_volume: float = 0.20`. Consumed by
  `audio_mixer.mix_voiceover_and_bgm` (`:212-213`, same fallbacks) and
  `build_ducking_filter_graph` (`:60-75`: `bgm_volume=0.20`,
  `ducking_attenuation_db=-16.0`, sidechain `threshold=0.08:ratio=5:
  attack=25:release=350`). Live callers: `montage.py:88`,
  `renderer.py:145`.
- PRECEDENCE CAVEAT (unresolved, recorded not hidden): the autonomous
  daemon's own render path defaults the bed volume to 0.22
  (`autonomous_daemon.render_sound_design_master`, `:246`,
  `bgm_volume: float = 0.22`; sha `22c4e26d…`), and
  `viral_framing.py:1255` calls 0.22 "the production duck level"
  (sha `f5f0f9cc…`). The −16 dB attenuation and the sidechain chain
  are identical in both paths; only the bed-volume default differs
  (0.20 Settings vs 0.22 daemon). Which render path a given published
  Short took is not established by this sweep — a live-path pin is owed
  if GATE-002 needs a single bed-volume number.

## GATE-002 feed-in mapping (design §6.6 / §8)

- P4 NONE_FOUND, P5 NONE_FOUND, P6 NONE_FOUND are the three permitted
  provisional-fallback activators → the VYR-GATE-002 fallback record
  (FALLBACK_PROVISIONAL, filed 2026-12-05 ~01:55 IST,
  `reviews/chatgpt-vyrgate002-fallback-record-2026-12-05.md`) remains the
  standing conditional path for those three parameters. No new fallback
  value is invented here.
- P7 FOUND, P8 FOUND, P9 FOUND — no fallback needed for those; the
  design's BLOCKED_SOURCE clause for ASS/chunking/BGM NONE_FOUND does
  not trigger.
- TASK-VYR-CFG-001 record status: COMPLETE as a recovery record (values
  or honest NONE_FOUNDs for all six probes, each with path + SHA256).
  It is NOT a production-verification of VyralX subtitles — no live
  behavioural probe of a rendered Short was run under this task, and
  the P9 bed-volume precedence caveat above stands.

## Security note (carried, value never copied)

The sweep-5 host log's P6 block includes lines from
`.env.bak-mediasplit-202610270746` carrying a plaintext DB credential.
No credential value was copied into any local file or this record (all
`.env.bak*` lines were excluded from every extraction fetch). Hygiene
still owed: rotate/remove the plaintext credential from that backup
file, or delete the backup if superseded. The live `.env` was never
read (hash only).

## Owed after this filing

- UNIVERSAL_TASKS.yaml insertion of this record: NOT done here — the
  file holds no TASK-VYR-CFG-001 entry (verified: grep, 2026-12-05
  ~05:2x IST; file sha `b9eccaa2…`), and insertion is a sequenced filer
  step; concurrent filing work is in flight (Set 3 chunk 5, CG1 REVISE
  application) and this run does not run a second filer concurrently.
  Rides the next filer run.
- P9 bed-volume precedence pin (0.20 Settings vs 0.22 daemon path) if
  GATE-002 needs a single number.
- Backup-env credential hygiene (see Security note).
- VYR-GATE-002 stays on the FALLBACK_PROVISIONAL conditional path until
  its gate is otherwise satisfied.
