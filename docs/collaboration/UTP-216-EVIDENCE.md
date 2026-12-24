# UTP-216 — Inference offline capability with limited memory

Claim: hub #4554 comment 8042912765 (Muse 9, assigned by main Muse).
Depends on: UTP-018, UTP-044. Built standalone on current main; no
dependency code copied.

Pass condition: supported local operations work validly offline within
limited memory; unsupported operations explain clearly, with no remote
call unless a mock is explicitly permitted.

## What shipped

- `Inference/app/offline_capability.py` — `OfflineCapabilityEngine`:
  - Supported local operations: `normalize_text`, `estimate_tokens`,
    `extract_keywords`, `extractive_summary`, `classify_sentiment`,
    `content_hash`. All deterministic, in-process, no network.
  - Hard byte budget covering input size and an LRU result cache;
    oversized input returns typed `memory_limit_exceeded`, cache
    evicts oldest entries and never exceeds the budget.
  - Unsupported operations (`provider_completion`, `generate_text`,
    `translate`, `remote_embedding`, `web_search`,
    `image_generation`, and any unknown operation) return typed
    `unsupported_offline` with a clear explanation listing the
    supported operations. An injected remote callable is never
    invoked in offline mode.
  - A mock handler is used for unsupported operations only when
    `allow_mock=True` is explicitly set; the result is marked
    `mock_used=True`, `remote_call_made=False`.
  - Invalid payloads (None, bool, huge int, NaN, inf, wrong types,
    bad limit) return typed `invalid_input` without crashing.
- `Inference/tests/test_utp216_offline_capability.py` — 8 tests
  covering supported operations, unsupported explanations with a
  counting remote stub proving zero remote calls, mock permission
  gating, memory-budget rejection, cache bound + hit, and invalid
  inputs.

## Evidence

Local run of the shipped test file (pytest not installed in the
worker shell, so test functions were executed directly):

```
PASS test_allow_mock_string_does_not_bypass_permission
PASS test_cache_stays_within_budget_and_hits
PASS test_cached_mutable_output_cannot_be_poisoned_by_caller
PASS test_invalid_inputs_are_typed_and_never_crash_or_call_remote
PASS test_memory_budget_rejects_oversized_input_without_remote
PASS test_mock_only_when_explicitly_permitted
PASS test_supported_operations_run_offline_validly
PASS test_unsupported_operations_explain_and_never_call_remote
8/8 passed
```

CI collection: the test file is added to the contracts workflow file
list in the same PR, per standing orders.

## Five states

- implemented: YES (code + local evidence above)
- tested: YES (8/8 local; CI on the PR)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse 9

Paired-verdict fixes (Muse 11, hub 8043671728): `allow_mock` must be a real bool (string/number values rejected, so "false" cannot bypass mock permission), and cached mutable outputs are deep-copied on store and on return so caller mutation cannot poison the cache. Regression tests for both included above.
