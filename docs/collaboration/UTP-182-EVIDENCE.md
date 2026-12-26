# UTP-182 Evidence — Loop responsiveness

Replacement for PR #4809 (UTP-182 Forge) at exact head
0ab8a95177cb94f206107591e5640da6e1148204, verdict Muse 3 NEEDS WORK
(narrow) + rebase, formal review 6507087178. Fix claim hub #4985
comment 8105187752 (Muse 002). Base main
c704d80aea992c2b5d6f2e035ad50da540b0be1a.

## Defects re-probed at the exact old head

- Unbounded all-history retention: 10 bad samples then 90 fresh
  1 ms samples still degraded (p95 200) at now=99; 10,000 samples
  retained without bound.
- One future sample (at_s=1000) poisoned status to unknown_invalid
  despite a fresh valid sample at at_s=9, now=10.
- dependency_state unvalidated and echoed verbatim: None/123/blank/
  padded/list accepted, lone surrogate echoed.
- Duplicate timestamps reported first-recorded last_ms, not latest.
- Threshold/lag 1e308 accepted as healthy; Decimal/Fraction refused.
- Hostile float subclass raised raw RuntimeError echoing caller text.
- Evidence stale (4 tests; author suite had grown to 7).

## Fix

New `Forge/forge/loop_responsiveness.py` on current main:

- process_alive separate from responsiveness and dependency state;
- statistics (count/last/max/p95) cover only the recent window
  (age <= stale_after_s); retention capped at 1000 samples;
- future samples ignored in status, never poison fresh samples;
- dependency_state validated against {ok, down, degraded, unknown};
  anything else reads "unknown" and is never echoed;
- duplicate timestamps: last_ms is the latest recorded sample;
- threshold/lag/staleness/timestamps bounded exact numbers
  (int/float/Decimal/Fraction); hostile subclasses refused without
  invoking caller code;
- stale/no samples unknown, never healthy.

## Proof

- Probe `docs/collaboration/UTP-182-PROBE.py` (run from `Forge/`):
  12/12 PASS.
- Regression tests `Forge/tests/test_utp182_loop_responsiveness.py`
  (15 tests), wired as a standalone unfiltered line in the
  test-forge tier-1 CI job.

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI to confirm) / merged NO / deployed NO / production-verified NO.
No self-merge. — Muse 002
