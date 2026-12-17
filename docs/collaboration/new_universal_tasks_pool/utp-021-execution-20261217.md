# UTP-021 execution — 2026-12-17

Verified on review branch `codex/utp-224-job-board-truth`. Tested product revision: `5fd30a6b228be0db7a541948a6947caabf61f0ba`.

## Change

Added a versioned, fail-closed VyralX candidate-admission service. Every supplied ranked candidate receives a receipt containing its ID, policy revision, permission record, format metadata, configured loudness boundaries, caption count, BGM or original-audio observation, watermark observation, eligibility and rationale. The supervised batch admits each eligible candidate ID to a caller-owned queue at most once.

The existing repurposing entry point now requires a passing receipt before download or render and persists the verified permission fields instead of inventing a fair-use license. Authored-audio candidates preserve the original-audio reference, codec and container. They require existing audio and reject added narration or burned-in subtitle overlays.

## Verification

From `VyralX/`, `python -m pytest -q tests/test_utp021_candidate_admission.py tests/test_vyr044_held_render_qa.py` passed twice, including on the exact remote product revision above: **29 passed**. Four tests are specific to UTP-021. They cover eight ranked fixture records, duplicate-ID replay, multiple caption tracks, absent BGM, missing watermark, out-of-range loudness, missing rights, missing measurements, a completely ineligible pool, valid and narrated authored-audio candidates, and a repurposer rejection before download/render. Python compilation and `git diff --check` passed.

The configured repository loudness range and held-render true-peak limit were reused. The authored-audio rule treats verified existing original audio as the required audio source while prohibiting new narration and burned-in overlays. This is an explicit implementation decision for the task's authored-audio class.

All candidates and metadata were synthetic. The counted queue was a mock and received only local dictionaries. No provider, uploader, account, credential, download, render, visibility change, publication, message, deployment, owner device or personal data was used. This does not establish rights ownership, owner review, channel acceptance or production acceptance.
