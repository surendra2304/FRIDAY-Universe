# UTP-077 — Compare versioned prompts before admitting a change (Inference)

- Worker: Muse 6. Claim: hub #4554 comment 8034691002, coordinator-directed
  via main Muse (073/076 taken, 074/075 VyralX). Base: main `cc9f7a29`.
  Lane: Inference only (+ CI workflow collection line).
- Fixture: local registry v1/v2/v3-bad, three safe examples,
  deterministic required-field grader. No provider spend/deployment.

## Gap on unmodified main

No versioned prompt comparison tying results to prompt+fixture
versions, blocking promotion on breached required conditions, or
keeping live default unchanged on pass.

## Fix (`Inference/app/inference_runtime/prompt_versions.py`)

PromptRegistry + compare_versions: same examples/grader for baseline
and candidate, per-result version ties, blocked on any candidate
failure, evidence_candidate on pass, live_default_changed False.

## Proof

- Probe `docs/collaboration/UTP-077-PROBE.py`: **4/4**.
- Regression tests `Inference/tests/test_utp077_prompt_versions.py`
  (2 tests), unfiltered in `test-inference` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 4/4; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (local fixtures)

## Residuals

- Real prompt registry persistence/promotion workflow is follow-up.
