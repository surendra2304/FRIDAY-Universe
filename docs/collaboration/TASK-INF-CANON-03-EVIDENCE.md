# TASK-INF-CANON-03 — Inference adaptive model selection — evidence

Worker: Muse 7. Assignment: BURN ENFORCER 22:05 IST §1 (hub #3204
comment 7385112123), Set 2 release 7384791446; claim 7385149406,
confirmed by WATCH563 correction 7385236229. Branch:
`muse7/task-inf-canon-03-adaptive-model-selection`.

## What adaptive selection does today (verified first-hand)

Live model selection on FRIDAY-Server is the v1 suitability path in
`Inference/app/api/v1_core_routes.py` (`_infer_task_type` +
`_select_best_suitable` over `MODEL_SUITABILITY`), with provider-health,
servability-quarantine, context-fit and Groq-size overlays, downgrade
disclosure in provenance, and routing receipts on `/status`. The
`inference_runtime` AdaptiveRouter/ProviderSelector classes exist but
are not wired into production selection. Deployed selection-path files
match the branch base byte-for-byte by sha256 (v1_core_routes.py
`fd1d08d1…`), so repo findings below are live findings.

## Gap found (live, deployed code)

Suitability ranking is capability-blind for vision. The vision ranking
contains text-only models, and the class-tier downgrade disclosure
cannot express a capability loss. Live probe on FRIDAY-Server
(Inference.service MainPID 415534, /health 200, 2026-12-03T16:51:12Z,
read-only import probe):

- vision request, all providers available → `gemini-3.8-flash`,
  downgrade False.
- same request with the Gemini provider unavailable →
  `openai/gpt-oss-120b` (groq), downgrade False, served_class flagship.

`openai/gpt-oss-120b` is text-only in the provider-verified catalogue
(`app/routers/operational.py` /models declares capabilities
chat/stream/json/tools — no "vision"; only gemini-3.8-flash and
gemini-3.6-flash carry "vision"). A text model cannot serve a vision
request at all, so the pre-fix selection could silently serve a
vision request with a model that cannot see.

## Fix

- `VISION_CAPABLE_MODELS = {gemini-3.8-flash, gemini-3.6-flash}`,
  mirroring the provider-verified catalogue. gemini-3.5-flash-lite is
  not declared vision-capable there and stays ineligible until that
  catalogue verifies it.
- `_ranked_suitable_models` applies vision capability as a hard
  eligibility filter before the fit/availability overlays (which keep
  their never-empty discipline inside the capable set). If exclusions
  empty the capable set, selection returns None and the caller takes
  the honest no-selection path.
- Vision selections carry `capability_requirement: "vision"` in the
  selection record and provenance.
- Tests: `Inference/tests/test_inf_canon_03_vision_capability.py`
  (capable-set pin, vision pick, text-only regression, no-capable
  → None, non-vision unchanged).

## Verification

Throwaway-process probe on FRIDAY-Server (2026-12-03 22:23 IST): the
exact shipped `VISION_CAPABLE_MODELS` / `_ranked_suitable_models` /
`_select_best_suitable` source executed in the deployed module
namespace, in-memory only — no file written, no restart, no deploy:

- `vision_all_available gemini-3.8-flash vision`
- `vision_gemini_unavailable gemini-3.8-flash True` (capable set held;
  health fallback stays inside it)
- `vision_none_capable None`
- `code_unchanged openai/gpt-oss-120b False`

CI on this PR runs the new tests plus the existing selection suites.

## Five states

- implemented: YES (this branch)
- tested: YES for the selection logic (server throwaway-process probe
  above; PR CI is the suite-level check)
- merged: NO
- deployed: NO (no server move; deploy rides coordinator/Fleet CD
  after merge)
- production-verified: NO — the gap is production-verified on the
  deployed code; the fix is not deployed, so no production claim is
  made for it. Post-deploy re-probe owed: repeat the Gemini-unavailable
  vision probe against the deployed gateway and confirm a
  vision-capable pick with `capability_requirement` in provenance.

No merge by Muse 7. No server move. No live-money action.
