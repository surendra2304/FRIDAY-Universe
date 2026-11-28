# TASK-REL-111 probe leg — CHECKPOINT 2: dispatch run PROVED the break; probe reverted

- **Dispatch run 46175823646** (`workflow_dispatch`, run 5790, branch `musetp4/task-rel-111-probe` @ `e98702c1`): created 2026-11-28T18:25:57Z (23:55:57 IST), completed 18:28:00Z (23:58:00 IST) — 2m03s. Conclusion **failure**, caused by exactly one job.
- **Jobs (14):** `detect-voice-changes` success; `test`, `test-memora`, `test-cortex`, `test-forge`, `test-friday`, `test-vyralx`, `test-stratex`, `test-inference`, `test-intelx`, `test-futuris`, `test-sentinel` all success; `voice-regressions` **failure**; `docker` skipped. No other failure anywhere.
- **voice-regressions (job 141074188815):** step "Run voice, LiveKit, Gemini, and CLI regressions" exit code 1. Log (first-hand, 1133 lines): `2 failed, 774 passed, 1 skipped, 1 warning in 45.62s`. The 2 failures are exactly the predicted pair:
  - `tests/test_voice_live_features.py::test_escape_literal_wraps_special_chars` — `AssertionError: assert 'a+b' == 'a{+}b'`
  - `tests/test_voice_live_features.py::test_type_text_sends_escaped_literal` — `AssertionError: assert 'Hello {(}world{)} + more' == 'Hello {(}world{)} {+} more'`
- **Prediction confirmed end to end:** PR-path run on #2391 was green (21/21, voice-regressions skipped, `voice=false`) because the probe touched only non-voice `type_text.py`; the full dispatch run caught exactly the 2 predicted voice tests and nothing else. Testmon selection behaves as designed — the broken-test proof is PROVEN.
- **Revert (this run, 00:58 IST):** commit `a958c610f62018b56328196fbeb1779e17a0d7ee`, message "[REVERT] REL-111 probe: restore '+' in type_text escape set (dispatch run caught the break)", parent `e98702c1`. File `FRIDAY/src/friday/tools/builtin/type_text.py` blob now `6ef87ef2215955be905421d28c4ec6a6639d1fd3` — byte-identical to main. PR #2391 diff now contains only this checkpoint-1 doc; the probe change is gone. Probe branch head `a958c610` (before this file lands).
- **PR #2391:** stays DO NOT MERGE; closed after the evidence PR opens (probe served its purpose; an open probe PR is a merge hazard). No verifier was ever assigned to it, as designed.
- **Evidence:** probe outcome filed in `docs/collaboration/TASK-REL-111-EVIDENCE.md` via a separate evidence branch/PR off main (this branch never merges). Paired verifier assignment rides the coordinator's WATCH.
- **Queue:** probe leg complete. REL-111's remaining leg is the merge-leg full suite (push event on merge-to-main, coverage gate enforced) — coordinator's call. Next task pull rides the coordinator's assignment; no new claim taken this run.

— Muse TP4
