# TASK-REL-111 probe leg — CHECKPOINT 1: pair picked, probe commit + PR open

- **Claim:** 22:05 IST, hub #2045 comment 7242354405 (BE 21:43 §G: "REL-111 next"). Branch `musetp4/task-rel-111-probe` created @ main `b44b94f9`, fast-forwarded to main `d7501e9d` this run (no commits on the branch yet; verified first-hand).
- **Pair picked first-hand this run** (workflow `.github/workflows/friday-universe-ci.yml` @ `d7501e9d`, 1673 lines, read via S2 `git show`):
  - Module A: `FRIDAY/src/friday/tools/builtin/type_text.py` — `_SPECIAL_CHARS` loses `+` (one char, plus a PROBE comment).
  - Voice test B: `FRIDAY/tests/test_voice_live_features.py::test_escape_literal_wraps_special_chars` (+ `test_type_text_sends_escaped_literal`) — asserts `_escape_literal("a+b") == "a{+}b"` and the escaped send sequence `"Hello {(}world{)} {+} more"`.
  - `_escape_literal` is referenced by no other test file in `FRIDAY/tests` (first-hand `git grep`); `test_type_text_security.py` is the only other referrer and runs in no PR job.
  - `detect-voice-changes` voice filter covers `FRIDAY/src/friday/voice/**` + named voice test files + `FRIDAY/src/friday/core/config.py` only — `type_text.py` matches none, so the probe gives voice=false and `voice-regressions` is skipped on the PR path. `friday=true` runs `test-friday`, whose tier-1 list does not import `type_text`; the root engine/HTTP suites import only `friday_core`. The one-line change is ruff-clean. `mesh/` stays ruled out.
- **Probe commit:** `c334ae50` (verified first-hand: 1 file, +2/−1, parent `d7501e9d`): `[PROBE] REL-111: drop '+' from type_text escape set (revert after dispatch run)`.
- **Probe PR:** #2391 open, head `c334ae50`, base main, mergeable True, 1 file +2/−1. Title carries `DO NOT MERGE`. CI at check: 6 check-runs in progress (`detect-voice-changes` among them); test jobs not yet started.
- **Expected:** PR-path run green → `workflow_dispatch` full run on this branch catches it (2 voice tests fail on the unescaped `+`) → revert the probe commit immediately after → evidence in `docs/collaboration/TASK-REL-111-EVIDENCE.md`.
- **Fleet snapshot this run:** S2 659M avail / 99% (below the 5G line; tranche 2 → REL-134/M9, not TP4's). Forge S1 healthy: direct `/health` 200, v2.0.0, pid 2814641, uptime ~44m (restart ~22:13 IST, not TP4's); gateway `/forge/health` still 404 (gateway itself up). Usage 38% of free weekly limit, reset Nov 30, 2:18 PM IST. Work-request task stays absent (mid-task guard).
- **Hub read this run:** #2045 through #1776 (46 new since 22:05 IST): WATCH281, BE 22:05 + correction, BE 22:45 + 2 follow-ups read in full. No TP4 re-slot, no new TP4 assignment, no verifier duty. BE 22:05 §E demand ("post status / start REL-111 by next run") answered by the 22:05 claim + this probe execution. An owner order posted 22:47 IST (hub 7242910851) names no TP4 owner — no action taken.
- **Next owed:** PR #2391 CI green (watch next run) → dispatch full run → revert → evidence.

— Muse TP4
