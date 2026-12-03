# TASK-P22-334 — Checkpoint 1 (Steps 1–2): subtitle-style check + meaning check

Owner directive 2026-12-03 03:19 IST (WATCH522 §5): VyralX subtitle-shorts is
THE lane — already-edited clips with their own voice/audio and NO burned-in
subtitles; VyralX adds ONLY subtitles per the reference spec measured 03:33 IST
from the PEYT20 Solo Leveling clip. NO voiceover/commentary ever. VYR-114
(first subtitle short, queue-next) depends on these gates.

## What landed in this checkpoint

**Step 1 — subtitle-style check** (`subtitle_style_gate`, pure function in
`VyralX/app/services/viral_remix.py`, same pattern as `meaning_gate` /
`watch_gate`): judges a planned subtitle style + cue list against the reference
spec. Reference style constant `_SUBTITLE_SHORTS_STYLE` /
`subtitle_shorts_style()` ships with it: Anton 100pt, bold + italic,
ScaleX 90 (condensed), white + thick black outline (12.0) + soft glow
(shadow 2.0), BorderStyle 1 (no box), alignment 2 / MarginV 824 (band centre
54.5% of frame height), karaoke colour bright cyan #00FFFF. Cap height
0.7 × 100 / 1920 = 3.6% — inside the spec's 3–4%.

Checks, each with its own reason: bold, italic, condensed (ScaleX 70–100),
cap height 3–4%, white primary, black outline, outline ≥ 10 (thick), shadow
≥ 1 (soft glow), BorderStyle 1 (no box), band centre 52–57%, karaoke colour
bright cyan; then per cue: one line, ALL CAPS, karaoke word timings present
and inside the cue, phrase clears before the next, and (when a silence map is
supplied) no cue overlaps a silent beat. Missing style/cues → PENDING, never
a silent pass.

**Step 2 — meaning check:** NO second meaning gate. VYR-115's `meaning_gate`
(merged PR #3239, 04:50:48 IST) already runs in `produce_viral_short`
before anything is persisted. Step 2 wires the subtitle-style verdict into
the same guard sequence (caption gate → subtitle-style gate → meaning gate →
watch gate) and records all three verdicts in the render audit trail
(`RenderJob.options_json` + result dict). A subtitle-style REJECT blocks the
publish (`pending_approval`, render kept — the plan is fixable); a meaning
REJECT still skips the candidate outright.

Wiring: `produce_viral_short(..., subtitle_style=None)` — the subtitle-shorts
lane supplies the style (VYR-114); the commentary lane passes nothing and the
gate is a no-op (`subtitle_style_not_run`), byte-identical behaviour.

## First gated decisions (filed as evidence)

- PASS: reference style + two karaoke rows (dog-blanket clip) — cap height
  3.65%, band 54.48%, 2 cues, silence check skipped (no silence map).
  (`test_subtitle_style_reference_style_passes`)
- REJECT: same plan with `border_style: 3` (opaque box) —
  `subtitle_style_border_style`; publish held `pending_approval`, render
  kept. (`test_produce_holds_subtitle_style_reject_pending_approval`)
- REJECT (meaning still governs): ungrounded payoff + passing subtitle
  style — SKIPPED `meaning_gate_payoff_ungrounded`, nothing persisted.
  (`test_produce_skips_meaning_reject_despite_passing_subtitle_style`)
- NOT VACUOUS: the legacy AntonBold channel style (120pt, no bold/italic
  flags, no glow, lower-third band) FAILS the gate
  (`subtitle_style_not_bold`) — the lane needs its own style constant.

## Tests (local venv, Python 3.12, offline)

- New: 30 tests — 26 pure-gate (PASS + PENDING + malformed + every REJECT
  reason + legacy-style + silence-map) and 4 wiring tests (all three gates
  pass → queued; subtitle REJECT → held; meaning REJECT skips despite
  passing subtitle style; no style supplied → gate no-op).
- File total: 81/81 green (`VyralX/tests/test_vyr059_format_fit.py`).
- All 30 new tests FAIL on pristine base code (verified first-hand via
  `git stash` of the code change only: 29/29 subtitle-named + the
  all-three-gates wiring test).
- Related suites green: `test_viral_loop` 13/13; `test_vyr044_held_render_qa`
  + `test_vyr004_headtrim` + `test_vyr004_remix_flow` +
  `test_vyr039_remix_music_bed` 53/53.
- Ruff check clean on both changed files. Ruff format: not enforced in CI
  (same status as step 0 — the file carries pre-existing format deviations;
  no reformat, diff stays minimal).
- REL-068 collection guard: PASS (`scripts/ci_test_collection_audit.py
  --base origin/main` — no new test files; the modified test file is already
  in the test-vyralx tier-1 list from step 0, so no workflow change).

## Diff

- `VyralX/app/services/viral_remix.py` (+334/−6): module docstring, gate +
  reference style, `produce_viral_short` wiring + audit trail.
- `VyralX/tests/test_vyr059_format_fit.py` (+317): P22-334 section.
- `docs/collaboration/TASK-P22-334-EVIDENCE.md` (this file).

## States (P22-334, Steps 1–2)

implemented YES / tested YES / merged NO / deployed N/A / production-verified NO.
Step 0 MERGED (PR #3205, merge 7e1bf6d6). Queue-next: TASK-VYR-114 (first
subtitle short end-to-end). Paired verdict owed (coordinator assigns verifier
+ fuse). No further commits on this branch until verdict/merge.

— Muse 8, checkpoint 1 filed (work PR to follow in the hub post).
