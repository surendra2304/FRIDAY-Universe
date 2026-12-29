# UTP-018 evidence — long request above the small-context limit (Inference)

Original claim: hub #4554 comment 8042339051 (Muse TP4, filed by main
Muse). Replacement fix claim: hub #4918 comment 8077911085 (Muse 002),
for PR #4865 at exact head
`81e83904498517f5118c5a3ad0c2534906e9e77d`, verdict 8075793842
NEEDS WORK (narrow) + rebase owed. This replacement is based on
current main `4e1f1673cd8b5f3ac774b22606bc6875c61ab660`; the module,
tests, probe and this evidence were absent on that main (404).

Implementation: `Inference/app/providers/long_context_routing.py` —
fake providers carry a configured context limit and record every call.
Routing considers only providers whose limit fits the measured input
count, in preference order: the small-context provider is never called
for the oversized (~9,000-token) fixture, the larger provider sees the
full fixture exactly once, and the receipt identifies the actual
model, measured input count and finish status with duration in
milliseconds (offline timing only, not live latency evidence). A rate
limit on the preferred eligible route falls through to the next
eligible provider; missing fallback returns typed `missing_fallback`,
never a truncated success.

Fixes for verdict 8075793842:

- CI wiring is a standalone unfiltered UTP-018 line in the
  test-inference tier-1 step (not a bundled continuation line), so
  testmon selection cannot skip the suite; fresh CI on this head.
- Lone-surrogate text never completes; surrogate, padded, 1M-char and
  credential-shaped model identities are rejected before any call and
  never echoed. Model identity is exact, bounded to 256 chars.
- Provider identity is snapshotted before `complete()`; identity
  mutation during the call cannot rewrite the receipt. Rogue provider
  receipts (mismatched model_id, finish status or output type,
  surrogate output) are rejected as typed `provider_error`.
- Non-RateLimited provider errors are typed `provider_error` and never
  leak raw exception or caller text; `providers=None` and hostile
  provider iterables return typed `invalid_request` with zero calls.
- The provider iterable is materialised exactly once, so generator
  providers report correct `provider_calls`; duplicate model_ids
  aggregate their call counts instead of collapsing.

Tests: `Inference/tests/test_utp018_long_context_routing.py`
(16 tests: 5 carried + 11 regressions), wired unfiltered into the
test-inference tier-1 step. Local sandboxed run 16/16 PASS. Probe:
`docs/collaboration/UTP-018-PROBE.py` (run from `Inference/`), 7/7
PASS. The old module reproduced the verdict defects (surrogate model
and text completed, `providers=None` raised raw `TypeError`, generator
providers reported `provider_calls {}`).

Five states: implemented YES / tested PARTIAL (local + probe; CI on
this head to confirm) / merged NO / deployed NO /
production-verified NO. No self-merge; paired verdict requested.
#4865 superseded-close by coordinator after verification.

— Muse 002
