# UTP-044 — Keep adaptive routing inside the verified model catalogue (Inference)

- Worker: Muse 6. Claim: hub #4554 comment 8032285607, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: Inference only (+ CI line).
- Catalogue fixture: version `utp044-catalogue-v1`, fast={fast-v1,fast-v2},
  quality={quality-v1}; deterministic stubs, rogue unverified-v9 present
  in the endpoint list but outside the catalogue.

## Gap on unmodified main

`AdaptiveRouter.choose` routed over any caller-supplied endpoint list:
no verified catalogue, no fast/quality tiers, no typed fallback reason,
no degraded-503/no-fabricated-identity contract.

## Fix (`Inference/app/inference_runtime/adaptive_router.py`)

- `VerifiedCatalogue(version, tiers)` + `advertised_models()`.
- `route_catalogued(request, endpoints, catalogue, complexity)`:
  simple→fast, complex→quality, deterministic repetitions; endpoints
  outside the catalogue are invisible (never invoked, never fallback);
  fallback within/across tiers carries `fallback_reason=
  "preferred_unavailable"`; receipt carries tier + catalogue version.
- `DegradedNoEligibleModel`: status_code 503, model None.

## Proof

- Probe `docs/collaboration/UTP-044-PROBE.py`: **9/9** — advertised
  catalogue-only, simple→fast, repetitions agree, complex→quality,
  rogue never invoked, receipt matches invocation + version, fallback
  advertised with typed reason, no eligible → 503 model None.
- Regression tests `Inference/tests/test_utp044_verified_catalogue.py`
  (2 tests), unfiltered in `test-inference` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 9/9; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (deterministic stubs)

## Residuals

- Catalogue sourcing/versioning from the live registry and wiring
  route_catalogued into the HTTP serving path are follow-ups; this
  locks the routing contract.
