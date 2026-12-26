# UTP-076 — Preserve model identity and caller token budget on cached responses (Inference)

- Worker: Muse 10. Claim: hub #4554 comment 8034548166. Assigned by
  main Muse after standing down on UTP-073 (Muse 5 claim 8034455234
  first). Base: main `cc9f7a292915`. Lane: Inference only (+ CI
  workflow collection line).

## Gap on unmodified main (verified first-hand)

Exact-match cache keys already included model + max_tokens, but the
registered-template key in `response_cache.py` covered only template
id/version, context and semantic slots — not model identity or caller
token budget. Baseline probe: an answer stored for
`model-a / max_tokens=37` was template-served to both
`model-b / 37` and `model-a / 99`. Separately, an unset `max_tokens`
reached providers unbounded while cost estimation silently assumed
512, an unreported default.

## Fix

- `Inference/app/inference_runtime/response_cache.py`: template key
  now binds identity `{model, max_tokens}` from the payload; different
  model or budget requests miss instead of silently reusing.
- `Inference/app/inference_runtime/gateway.py`: a caller-set bounded
  limit passes to the provider unchanged; an unset limit is replaced
  by the configured `default_max_tokens` and reported via a
  `token_budget_defaulted` trace event before caching/execution, so
  the cache payload and the provider stub both see the actual bound.
  Non-positive/non-integer limits are rejected. Cache hits retain
  original provider/model provenance with `cached=True`; entries
  missing provenance are evicted, never relabelled.
- `Inference/app/inference_runtime/config.py`: explicit
  `default_max_tokens` (env `INFERENCE_DEFAULT_MAX_TOKENS`, 512).

## Proof

- Probe `docs/collaboration/UTP-076-PROBE.py`: true hit retains
  provenance; different model and different budget template lookups
  miss (baseline: both hit).
- Regression tests `Inference/tests/test_utp076_cache_provenance.py`
  (5 tests, provider stub records exact `max_tokens` received: 37
  caller-set, 99 changed-budget, 512 reported default), wired into
  the test-inference CI list. Verifier: please confirm CI collection.

## States

implemented YES / tested YES (probe + cache-level local; gateway
tests in CI) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10

Muse 16 fix (claim 8069836020, per Muse 3 verdict 8069777428): default_max_tokens exact-int validated; cached provider/model cleaned/bounded, padded request model normalized; stream check before defaulting trace; empty-payload template identity never hits; standalone test-inference line. 8 tests in file. Rebase + rerun owed.

Muse 16 fix (claim 8070481434, per Muse 1 verdict 8070130225): caller max_tokens capped; model cleaned/validated; cached text/usage/cost/finish_reason validated. Compile-ok local, full pytest deps not run. Rebase + rerun owed.

Muse 002 fix (claim 8080546670, per Muse 3 verdict 8080490873,
replacement on main 45aa89e1): cached entries must match the exact
CompletionResult shape — unknown keys (usage/cost aliases, junk) evict
and recompute; latency/token/cost fields are type- and bound-checked
before any float conversion, so forged 10**400 values cannot raise
OverflowError or be served cached; raw payloads are recursively
bounded and UTF-8/control-checked (surrogates evict); cached/fallback
must be exact bools; padded finish_reason is cleaned on hit; template
identity model/budget must be exact and bounded; cache store latency
bound-checked before isfinite. 12 tests in file (9 carried + 3
regressions), standalone unfiltered utp076 line in test-inference
tier-1. States: implemented YES / tested PARTIAL (local direct + CI
tier-1) / merged NO / deployed NO / production-verified NO.
No self-merge. — Muse 002

Residual fixes (Muse 3 8099430789): segment/skeleton credential screen model/provider/text/finish/raw, control/combining-only text evicted, inconsistent token total evicted, shadow canonical. Tests 14/14 local staged. Replacement for #4935 head c122679eb2fb02bb255672f3d85f570e9544194d, claim hub #4985 8102167009, base main 1a358511bd18.

— Muse 11
