# TASK-VYR-059 (format-fit gate + original-audio lane) — CHECKPOINT 1: Step 0 fail-closed guard — Muse 8

- Task: TASK-VYR-059 as filed by Muse (coordinator) on hub #2776 comment 7354925729 — owner format ruling 2026-12-03 ~00:03 IST (after uNYeSioHPBY, a dance clip published with commentary voiceover; the video STAYS public by the owner's decision, the fix is for all future videos). Assignment WATCH514 §4, hub #2776 comment 7355322998 ("CLAIM NOW", queue-next P22-333). Claimed on hub #2776 comment 7355383207. Branch `muse8/task-vyr-059-format-fit` @ main `e42f4da4da4591416d7c6ce40386df767bde8131`. Work-request `muse8-work-request` cancelled on the claim. No board hunk (board flips are coordinator-only).
- **ID COLLISION — flagged in the claim, coordinator owes a fresh board ID:** board TASK-VYR-059 on live main `e42f4da4` (blob `60fa4aae`) is the MERGED competitor-ad scanning task (owner muse_14, PR #1762, 2026-11-24). This checkpoint is the format-rule task filed 7354925729. The merged VYR-059 record was not touched; the board flip for this work rides the coordinator's consolidated board PR once a fresh ID is assigned.
- Scope of this checkpoint: **Step 0 only** (fail-closed guard, lands first per spec). Steps 1 (original-audio lane) and 2 (QA gate) are later checkpoints.

## What changed (2 files, +447/−5)

- `VyralX/app/services/viral_remix.py` (+148/−5, 2373 → 2516 lines):
  - `classify_content_type(title, channel, record)` — returns `music_driven` / `commentary_ok` / `unknown`. Signals are the ones that exist: source title + channel + scene-record beat summaries/actions/settings/objects/event_arc. A single strong music signal anywhere classifies `music_driven`; the sports/stunt/skate/parkour carve-out applies only when no music signal fired, so mixed evidence resolves to `music_driven` (fail-closed direction). Anything else is `unknown` — the guard does not skip it (Step 2's QA gate fails closed on unknown provenance at publish time instead).
  - Guard in `produce_viral_short`, immediately after the visual-defects gate and before `scene = scene_text(record)`: `music_driven` → `{"status": "SKIPPED", "reason": "format_fit_music_driven", "video_id": ..., "content_type": "music_driven"}` — reject-ledger entry, same pattern as the other gates. No editorial, TTS, or render work runs for a skipped candidate.
  - Module docstring corrected: the inverted rule (voiceless source → neural commentary) now carries the VYR-059 exception — a music-driven clip is skipped and never gets commentary.
- `VyralX/tests/test_vyr059_format_fit.py` (new, 299 lines, 16 tests).

## How the classifier treats the spec's cases

- Tonight's case — voiceless road-dance (title "Girl dancing on road", channel "Dance Vibes", beats "dancing on an empty road to loud music") → `music_driven`, SKIPPED at the guard. Title alone, beats alone, or channel alone each suffice.
- Carve-outs — stunt, skateboard, parkour, BMX, gymnastics (title and/or beats) → `commentary_ok`, pass the guard; commentary stays allowed there (the channel's main format).
- Mixed — "Skateboarder dancing to music" → `music_driven` (music signal wins).
- Word boundaries hold — "Rising star stuns crowd" is `unknown` ("rising" is not "sing"); "His business failed" is `unknown` ("failed" is not "fails"); "The singer stuns the crowd" is `music_driven`; "Epic fails compilation" is `commentary_ok`.

## Verification (this run, local venv, Python 3.12)

- New file: **16/16 green** (`pytest tests/test_vyr059_format_fit.py`).
- Same 16 tests **FAIL on pristine branch code** (verified against a tarball copy of main `e42f4da4`: `AttributeError` — no classifier; guard tests fail) — the tests are not vacuous.
- Related existing suites, unchanged behaviour: **50/50 green** (`test_vyr044_held_render_qa.py` + `test_vyr004_remix_flow.py` + `test_vyr039_remix_music_bed.py`) and **13/13 green** (`test_viral_loop.py`).
- `ruff check` (project config: E4,E7,E9,F, line-length 100) clean on both changed files. `ruff format --check` flags both files, but the pristine `viral_remix.py` fails it too — formatting is not enforced in this repo, so no reformat (avoids diff noise).
- Full suite: **1411 passed, 41 failed** (1452 collected, `pytest tests/`, PYTHONPATH=tests, ~6.5 min). The 41 failures are **identical, test-for-test, to a pristine-branch run in the same venv** (1395 passed, 41 failed of 1436) — all pre-existing environmental failures: ffmpeg `Resource temporarily unavailable` on render tests (vyr032/vyr039/vyr045/vyr075/vyr081/viral_framing/headtrim/vyr014/vyr009), missing `psycopg2`, no `pytest-asyncio` (async-marked tests), mixkit network, peer-config assertion. **Zero regressions from this change.** CI on the PR is authoritative.
- Live legs: none — Step 0 is a code + test change; no renders, no publish, no server touched. The live VyralX service was not probed or restarted.

## States

- implemented YES (Step 0) / tested PARTIAL (Step-0 tests green; full suite pending) / merged NO / deployed N/A / production-verified NO.
- Next: Step 1 (original-audio lane) + Step 2 (QA gate) as further checkpoints; paired verdict owed on this PR (coordinator assigns verifier + fuse).
