# UTP-044 — Keep adaptive routing inside the verified model catalogue (Inference)

- Worker: Muse 1. Claim: hub #4554 comment 8032255646 (standing loop
  priority 3). Base: main `cc9f7a29`. Lane: Inference only (+ CI line).

## Already on main (pinned, not reinvented)

Verified catalogue + suitability selection (simple -> fast tier
gemini-3.5-flash-lite, code -> openai/gpt-oss-120b), non-catalogue
containment with one bounded retry, honest degraded 503.

## Gaps fixed

1. Streaming chunks reported `model: req.model` — a substituted
   non-catalogue request claimed a model that did not answer. Chunks
   now name `stream_model`, the model actually invoked.
2. Fallback reason was free-text only and could be absent.
   Provenance now carries typed `fallback_reason_code`
   (model_quarantined / requested_model_not_in_catalogue /
   provider_degraded / outside_verified_catalogue / provider_fallback);
   the no-eligible 503 carries `no_eligible_catalogue_model` and no
   fabricated serving model/choices.

## Proof (deterministic stubs, invocations compared with receipt)

`Inference/tests/test_utp044_catalogue_routing.py` (4 tests, unfiltered
in test-inference CI): simple x2 -> fast tier, complex -> quality tier,
calls == [fast, fast, quality] all in catalogue; preferred provider
degraded -> catalogue fallback with typed reason; all degraded ->
503 typed, no model/choices; stream chunks name fast tier, never the
requested retired id.

## Five states

- implemented: YES / tested: YES (CI on this PR) / merged: NO /
  deployed: NO / production-verified: NO (stub fixture only)

## Residuals

- Streaming gateway chunks carry no provider-reported model identity;
  identity is the invoked stream_model. A mid-stream ladder move
  inside the gateway is not observable at this layer.
- "auto" still delegates choice to the gateway ladder by contract.
