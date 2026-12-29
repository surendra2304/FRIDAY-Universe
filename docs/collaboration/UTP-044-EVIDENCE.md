# UTP-044 — Keep adaptive routing inside the verified model catalogue (Inference)

- Worker: Muse 002 (replacement for PR #4735, Muse 1). Fix claim:
  hub #4985 comment 8094659141. Verdict: Muse 3 NEEDS WORK review
  6509425766 at exact head c66266531566ca8813afb627c404a4d05d5fb2a7.
  Base: main `1a358511bd18cf7f1867a473a8a21caf389031c0`.
  Lane: Inference only (+ CI line). #4735 is the keeper leg.
- Router leg (this composed replacement): Muse 002 for PR #4736
  (Muse 6), fix claim hub #4985 comment 8096002677, verdict Muse 3
  NEEDS WORK review 6509391090 at exact head
  e28a5daeaf7fdc8e5f03eb064a7c7ef4c01daa85. Composed on top of the
  #4735 replacement (#4998) so the two legs merge in sequence, not
  in parallel; if this PR merges first, #4998 is superseded.
  Lane: Inference only (+ CI line). #4735 is the keeper leg;
  #4736's router leg remains complementary, to sequence/reconcile
  after — not merged in parallel.

## Already on main (pinned, not reinvented)

Verified catalogue + suitability selection (simple -> fast tier
gemini-3.5-flash-lite, code -> openai/gpt-oss-120b), non-catalogue
containment with one bounded retry, honest degraded 503.

## Gaps fixed

1. Streaming chunks reported `model: req.model` — a substituted
   non-catalogue request claimed a model that did not answer. Chunks
   now name `stream_model`, the model actually invoked.
2. Fallback reason was free-text only and could be absent.
   Provenance now carries typed `fallback_reason_code`; the
   no-eligible 503 carries `no_eligible_catalogue_model` and no
   fabricated serving model/choices.
3. Verdict defects (re-probed at the exact old head, all reproduced):
   - The m16 source-string test read
     `Inference/app/api/v1_core_routes.py` from the CI working
     directory (`Inference/`) — FileNotFoundError, and it executed no
     routing logic. Removed; the four cause combinations are now
     behavioural route tests.
   - Selection cause was unguarded: any non-None selection without
     `redirected_from_quarantined` was labelled
     `requested_model_not_in_catalogue`, and a string selection
     containing that substring was labelled `model_quarantined`.
     Selection records now carry an explicit `selection_reason` set
     at the site that created them (initial redirect:
     `model_quarantined` / `requested_model_not_in_catalogue`;
     bounded retry: `provider_degraded` / `attempt_failed`), and
     `_fallback_reason_code` honours only an exact dict with an
     exact, known reason value. The initial cause is preserved
     across a successful retry.
   - Provenance defaulted `fallback_reason_code` to
     `provider_fallback` whenever the computed code was None.
     `provider_fallback` now requires an established non-empty
     provider fallback reason; with no established cause the code
     is `None`.
   - Stale evidence/PR body refreshed (this file): the removed
     `outside_verified_catalogue` code and the old test count /
     tested-YES claim are gone.

## Proof (deterministic stubs, invocations compared with receipt)

`Inference/tests/test_utp044_catalogue_routing.py` (10 tests,
standalone unfiltered line in test-inference tier-1): simple x2 ->
fast tier with `requested_model_not_in_catalogue`, complex ->
quality tier, calls == [fast, fast, quality] all in catalogue;
catalogue+degraded retry -> `provider_degraded`;
catalogue+outside-serve retry -> `attempt_failed`;
not-in-catalogue+outside-serve -> selection cause preserved;
quarantined+degraded -> `model_quarantined` and the quarantined
model is never executed; all degraded -> 503 typed
`no_eligible_catalogue_model`, no model/choices; stream chunks name
the fast tier, never the requested retired id; substitution with no
established cause -> `fallback_reason_code: None`; established
provider fallback reason -> `provider_fallback`; helper discipline
(string/dict-without-reason/unknown/mistyped reasons establish
nothing).

`docs/collaboration/UTP-044-PROBE.py`: typed-code helper checks plus
router-leg checks, run from the repo root.

## Router leg gaps fixed (#4736)

Re-probed at the exact old head, all reproduced: generator endpoints
re-iterated (raw `ValueError` on the happy path, false degraded 503
when the preferred tier was unhealthy); duck-typed forged catalogue
routing a rogue endpoint with receipt version `forged-v9`;
lone-surrogate and 1M-char version/provider/model accepted and
echoed; hostile `tiers` dict raising raw `RuntimeError` echoing
caller text, dict endpoint / `contains(None)` raw `AttributeError`;
cost `10**400` raw `OverflowError` in `score()`, NaN-cost endpoint
still chosen; `fallback_reason="preferred_unavailable"` for an
explicitly requested quality model and for a preferred-tier
capability mismatch; padded endpoint identity never matching the
catalogue; stale evidence (2 tests claimed, 4 present).

Fix (`Inference/app/inference_runtime/adaptive_router.py`):
endpoints materialized once (bounded, hostile iterators refused
typed without echo); catalogue must be an exact `VerifiedCatalogue`
whose state is re-validated on every use (tampered state fails
closed); identities exact-str, stripped, bounded (version 128,
provider/model 256), surrogate/control/combining-only refused;
exact-type containers only, malformed entries typed `ValueError`,
`contains(None)` is `False`; scoring numbers finite and bounded
(direct `score()` typed refusal, non-finite endpoints ineligible
and never chosen); `fallback_reason` is `preferred_unavailable`
only when a matching preferred-tier catalogue endpoint was
unhealthy — explicit-model and capability-mismatch routing carries
no fallback reason; padded endpoint identity normalized to the
catalogue identity.

Proof: `Inference/tests/test_utp044_verified_catalogue.py` (11
tests: 4 carried, 7 regressions; standalone unfiltered line in
test-inference tier-1) plus the router checks in the probe.
`docs/collaboration/UTP-044-PROBE.py`: 15 checks of the typed-code
helper, run from the repo root.

## Five states

- implemented: YES / tested: PARTIAL (isolated tests + probe; CI on
  this PR) / merged: NO / deployed: NO / production-verified: NO
  (stub fixture only)

## Residuals

- Streaming gateway chunks carry no provider-reported model identity;
  identity is the invoked stream_model. A mid-stream ladder move
  inside the gateway is not observable at this layer.
- "auto" still delegates choice to the gateway ladder by contract.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095026953): exact-bool attempt/degraded flags, hostile bool typed None. Helper probe PASS local, route tests CI. Replacement for #4998 head 214661dca7e273cae4db324a9462d0f42df894da, claim hub #4985 8106799372, base main c704d80aea99.

— Muse 11

## Refresh (Muse X15, 2026-12-29)

- PR #5143 head 5da822d9ece626dba11bc0a1a6ce67735efbace2, base b130e7969e4b8709f277b71a64cac9b9c8f42c51, live main at claim b1a518025d402f075d1170021a7dae546ce47f60. Claim hub #5223 comment 8167762595.
- Residual fixed: provenance echoed res.fallback_reason verbatim, which could carry credential/caller material. Verbatim field removed; only typed fallback_reason_code emitted.
- Regression: credential-shaped fallback_reason asserted absent from whole response and no fallback_reason key in provenance; no-cause test asserts key absent.
- Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.
