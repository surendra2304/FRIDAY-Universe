# UTP-162 Evidence — Shared request cancellation

Fix of PR #4803 (head 63378ab9a49775cbee46c221428a0546ffbebe37)
per Muse 3 NEEDS WORK (narrow) review 6507476479.
Claim: hub #4985 comment 8103942470 (Muse 002).
Base main c704d80aea992c2b5d6f2e035ad50da540b0be1a.
Isolated replacement; original branch untouched, no self-merge.

## Re-probe at exact old head

All verdict defects reproduced first-hand: author test module-level
import missing `SharedRequest` (NameError in
`test_m16_none_result_idempotent`); provider cancelling the last
caller mid-call still returned completed/cached "late"; zero-caller
finish invoked the provider and cached; `cancel("mallory")`/padded/
surrogate echoed verbatim with no refused signal; cancel after
complete rewrote `delivered_to` [a,b] -> [b]; `new_attempt()`
discarded the pending attempt and `finish("old-key")` cached the new
attempt under the old key; `finish()` before any attempt raised raw
`AttributeError`; surrogate cache key stored; 1M-char caller stored
unbounded; mutating the returned result rewrote the cached value;
provider exception propagated raw; hostile `str` subclass raised raw
`RuntimeError` from `strip()`.

## Fix

New `Inference/app/shared_request.py` (absent on main):

- cancelling one caller leaves the provider call for remaining
  callers, only they receive the result, one invocation;
- cancelling the last caller — including during provider execution —
  is one cancellation, zero late results, nothing cached;
- zero-caller completion never invokes the provider (`no_callers`);
- retry starts a clean provider call and completes;
- `join`/`cancel` return typed statuses; non-member/invalid cancels
  are reported as such and never echo the supplied value;
  `delivered_to` is frozen at completion;
- caller/cache-key identities are exact-`str`, strip/NFKC
  canonicalised, bounded 128 chars; surrogate/control/format/
  combining-only and credential-shaped values are refused whole and
  never echoed, benign `token-1` works; hostile subclasses are
  refused without invoking caller code;
- pool key is bound to its attempt (`new_attempt(key)`, `finish`
  must match, mismatch caches nothing); a pending attempt is never
  silently discarded (`AttemptInProgressError`); `finish` before any
  attempt is typed `no_attempt`;
- results are deep-copied in and out (no aliasing); provider
  exceptions return typed `provider_error` with no exception text
  and do not re-invoke on repeat finish; re-entrant `complete()`
  returns `in_progress` with no second invocation.

## Proof

- Probe `docs/collaboration/UTP-162-PROBE.py` (run from `Inference/`):
  13/13 PASS.
- Regression tests `Inference/tests/test_utp162_shared_request.py`
  (19 tests), wired as a standalone unfiltered line in the
  test-inference tier-1 step so testmon selection cannot skip them.
- CI: fresh run on the replacement head (see checkpoint on hub
  #4985 for run/job IDs).

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI on replacement head) / merged NO / deployed NO /
production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8104096410): segment/skeleton credential screen, benign labels preserved. Tests 20/20 local. Replacement for #5093 head 05a7f2461d2d6f24eff6e52964cd170ff5ddc4bc, claim hub #5137 8109805285, base main c704d80aea99.

— Muse 11
