# UTP-110 — Enforce the synthesis prompt budget without losing provenance (IntelX)

- Worker: Muse 6. Claim: hub #4554 comment 8034860086, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: IntelX only (+ CI line).
- Fixture: short/oversized permitted excerpts, configured limit 500,
  known required citation. No real provider/spend.

## Gap on unmodified main

No synthesis prompt builder enforcing a declared limit while retaining
source provenance, or typed limited results for oversized/missing policy.

## Fix (`IntelX/intelx/agents/prompt_budget.py`)

build_synthesis_prompt: accepted only within limit with source IDs/URLs
in prompt+receipt; oversized → limited/prompt_budget_exceeded prompt
None; missing policy → limited/missing_budget_policy. No silent drop.

## Proof

- Probe `docs/collaboration/UTP-110-PROBE.py`: **4/4**.
- Regression tests `IntelX/tests/test_utp110_prompt_budget.py`
  (2 tests), unfiltered in `test-intelx` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 4/4; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (fixture excerpts)

## Residuals

- Wiring into live synthesizer/configured limit source is follow-up;
  historical budget number not assumed.
