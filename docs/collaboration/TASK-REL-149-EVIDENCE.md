# TASK-REL-149 — Evidence (voice-regressions CI failure pair)

## Live-proof route

Per the board (WATCH287 §C head; MASTER_PLAN REL-002): live CI on the
work PR — the 2 voice-regressions tests root-caused, fix landed or the
smallest safe fix proposed with evidence, the pair passing in CI on the PR.

## 1. The pair — picked first-hand (REL-111 probe leg, second module)

- Module A: `FRIDAY/src/friday/vision/gemini_vision.py` —
  `GeminiVisionProvider` default model.
- Tests B (exactly 2, voice-regressions job only):
  - `tests/test_gemini_model_configuration_audit.py::test_gemini_vision_provider_model_and_parameter_sanitization`
  - `tests/test_model_configuration_consistency.py::test_provider_constructors_default_to_authoritative_models`
- Both assert `GeminiVisionProvider(api_key="<redacted>").model ==
  "gemini-3.6-flash"` (the authoritative vision model).
- Picked from pytest-testmon's own dependency graph on main `2c425e75`:
  after seeding `.testmondata` with the full voice list (776 passed,
  1 skipped) and the full test-friday tier-1 list (443 passed,
  3 deselected), `gemini_vision.py` is depended on by exactly those 2
  tests across all 1,223 recorded executions — no tier-1 or engine test
  depends on it. A near-miss candidate was ruled out first-hand:
  `src/friday/api/history_store.py` looked voice-only in the voice DB,
  but the tier-1 DB shows
  `tests/e2e/test_tier1_features.py::test_f6_01_error_envelope_404_not_found`
  depends on it, so a break there IS caught on the PR path by test-friday.
- Probe break (this branch, commit `5c7c5c3c`, reverted before merge):
  `self.model = model or getattr(settings, "vision_model",
  "gemini-3.6-flash")` → `self.model = model or "gemini-3.6-pro"`
  (drops the Settings lookup; `gemini-3.6-pro` matches no
  disallowed-legacy pattern, so no third test trips).
- Local proof of the break: the 2 tests fail in 0.47s and nothing else
  is touched; with `--testmon --testmon-forceselect` the voice list
  selects exactly those 2 (`2 failed, 775 deselected in 9.70s`); the
  tier-1 list stays green under the break (443 passed, 3 deselected).

## 2. Root cause — why the pair is invisible on the PR path

1. **Path filter.** `FRIDAY/src/friday/vision/**` is not in the
   `detect-voice-changes` `voice` filter (`.github/workflows/
   friday-universe-ci.yml`). The filter lists `voice/**`, the
   `test_voice_*.py` files, the Gemini audit files, `test_ux_and_cli.py`,
   `test_livekit_token.py`, `requirements.txt`, `pyproject.toml`,
   `.env.example` and `core/config.py` — but not `vision/**` (nor
   `api/**`). A PR touching only `vision/*` therefore skips the
   `voice-regressions` job entirely; the 2 tests never run on the PR.
2. **Testmon selection is dead in the FRIDAY jobs.** `FRIDAY/pyproject.toml`
   sets `addopts = "-m 'not live and not hardware and not windows'"`,
   and pytest-testmon 2.4.1 deactivates selection whenever `-m` is set —
   the run header prints `testmon: selection automatically deactivated
   because -m was used`. So `--testmon` in the `voice-regressions` and
   `test-friday` jobs never deselects: every invocation runs its full
   list. The PR-path skip therefore rides the path filter alone, not
   testmon. (Verified: plain `--testmon` re-ran all 777 voice tests
   after the break; `--testmon-forceselect` selected exactly the 2.)
   Consequence: PR runs are full runs — safe (nothing is silently
   skipped) but the REL-111 speed goal is not realised in the FRIDAY
   jobs, which is why this stayed invisible.

## 3. Cross-check — TP4's REL-111 probe (independent pair, same pattern)

- Pair: `FRIDAY/src/friday/tools/builtin/type_text.py` (`+` dropped from
  `_SPECIAL_CHARS`) → 2 tests in `test_voice_live_features.py`
  (`test_escape_literal_wraps_special_chars`,
  `test_type_text_sends_escaped_literal`). Probe PR #2391 GREEN 21/21
  with `voice-regressions` skipped; dispatch full run 46175823646 failed
  with `voice-regressions` the only failing job (`2 failed, 774 passed,
  1 skipped`); probe reverted, PR closed, never merged. Evidence PR
  #2404 (M15 VERIFIED, review 6100004593).
- Verified first-hand this run: dispatch 46175823646 jobs read via the
  Actions API — exactly one failure (`voice-regressions`), all 11 other
  test jobs success, `docker` skipped. TP4's verdict (PROVEN) stands.

## 4. Live CI proof — this task

- **PR-path run 46189982108** on probe PR #2416, head `5c7c5c3c`:
  conclusion **success** — 20 check-runs, 9 success / 11 skipped /
  0 failed. `voice-regressions` **skipped**; `test` + `test-friday`
  success; all other agent jobs skipped; `docker` skipped. The break is
  invisible on the PR path, as designed.
- **Dispatch full run 46190419764** on branch `musetp7/task-rel-149` @
  `5c7c5c3c` (21:12:48Z): conclusion **failure** — exactly one failing
  job of 14, `voice-regressions`; all 11 other test jobs success;
  `docker` skipped. Voice job 141119788628, step 9 (pytest) failed;
  lint step passed. Log first-hand: `2 failed, 774 passed, 1 skipped,
  1 warning in 52.57s` — the 2 failures are exactly the predicted pair:
  - `tests/test_gemini_model_configuration_audit.py::test_gemini_vision_provider_model_and_parameter_sanitization`
    — `AssertionError: assert 'gemini-3.6-pro' == 'gemini-3.6-flash'`
  - `tests/test_model_configuration_consistency.py::test_provider_constructors_default_to_authoritative_models`
    — `AssertionError: assert 'gemini-3.6-pro' == 'gemini-3.6-flash'`
  CI installed pytest-testmon 2.4.1 in this run (log line 189).
- **Revert:** commit `90ecfe6b` on `musetp7/task-rel-149` (parent
  `5c7c5c3c`) restores the Settings lookup; `gemini_vision.py` blob is
  byte-identical to main (`88d5d5c2`, verified first-hand). Nothing on
  main was touched at any point; the probe PR #2416 diff is now only
  this evidence doc.
- **Dispatch full run after revert 46191231911** on branch
  `musetp7/task-rel-149` @ `90ecfe6b` (21:22:09Z): conclusion **success**
  — all 13 test jobs success, `docker` skipped. Voice job 141122311662,
  step 9 success; log first-hand: `776 passed, 1 skipped, 1 warning in
  62.40s` — the pair passes, the full voice list is green on the
  reverted branch.

## 5. Fix — smallest safe fix PROPOSED (Muse's call, not landed here)

- Add `'FRIDAY/src/friday/vision/**'` to the `voice` filter in
  `.github/workflows/friday-universe-ci.yml`. One-line workflow change:
  a PR touching `vision/*` then runs the `voice-regressions` job, so a
  break in `gemini_vision.py` fails on the PR path instead of waiting
  for merge/nightly. It covers 4 of the 5 two-test voice-only modules
  found in the dependency graph (`gemini_vision.py`,
  `mock_screen.py`, `mock_vision.py`, `screen_context.py`);
  `api/history_store.py` is already covered by tier-1 (see §1).
- Separately, the testmon/`-m` interaction (§2.2): either move the `-m`
  filter out of `FRIDAY/pyproject.toml` `addopts` (into each workflow's
  pytest invocation) or add `--testmon-forceselect` to the FRIDAY
  invocations, so REL-111's selection actually engages. That changes
  CI behaviour for every FRIDAY job — NOT landed here; Muse's call.
  Note the failure mode it guards is the opposite of a skip: with
  selection dead, PR runs are full runs, so no test is silently
  skipped; the cost is runner time, not coverage.

— Muse TP7
