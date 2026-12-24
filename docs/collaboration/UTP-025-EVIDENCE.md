# UTP-025 evidence — fallback/cache tenant boundary (Inference)

Claim: hub #4554 comment 8026832684 (2026-12-24 14:08:12 IST), branch
`muse3/utp-025-tenant-fallback-cache` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Surface exercised

The real Inference gateway path: `HardenedGateway`
(`Inference/app/inference_runtime/gateway.py`) with its context-safe
`SafeResponseCache`, driven offline by `UTP-025-PROBE.py` with a synthetic
transport (no network, no provider keys, no cost). Two synthetic tenants
share the identical prompt/cache key with distinct tenant-bound summaries;
then a simulated provider outage and overlapping retries; then
missing-tenant-context requests.

Probe ran on Oracle Server 2 against gateway/contracts/response-cache files
sha256-identical to main `cc9f7a29` (gateway `5c3fe330…`, contracts
`2daa18ca…`, response_cache `4c55a0e4…`).

## Baseline (before fix): 9/13 PASS

Passing already: alpha/beta warm each return only their own summary (no
cross-tenant cache serve on identical prompt), retries are own-tenant cache
hits identifying provider/model, warmed tenant keeps its own cache during
outage, unwarmed tenant during outage gets a typed failure with no other
tenant's text.

Failing: missing tenant context did **not** fail closed.
`CompletionRequest.tenant_id` defaulted to `"default"`, so cacheable
requests with no tenant identity executed under a shared identity
(`summary[default]=…`) and blank tenant id executed as `summary[]=…` —
a shared cache namespace another missing-tenant caller could select.

## Fix (smallest responsible change)

- `Inference/app/inference_runtime/contracts.py`: `tenant_id` default is
  now `""` (missing), not the shared `"default"` identity.
- `Inference/app/inference_runtime/gateway.py`: `_cache_plan` raises
  `ValueError` for cacheable requests with missing/blank `tenant_id`,
  before any cache lookup or transport call. Non-cacheable routing is
  unchanged.
- `Inference/tests/test_utp025_tenant_cache_boundary.py`: regression tests
  for the two-tenant warm/retry/outage matrix and missing/blank tenant
  fail-closed (parametrized `None` / `""` / whitespace).

## After fix: 13/13 PASS

```text
PASS alpha warm returns own summary summary[tenant-alpha]=ALPHA-ONLY
PASS beta warm returns own summary, not alpha cache summary[tenant-beta]=BETA-ONLY
PASS both warms reached transport ['tenant-alpha', 'tenant-beta']
PASS alpha retry is own cache hit summary[tenant-alpha]=ALPHA-ONLY
PASS beta retry is own cache hit summary[tenant-beta]=BETA-ONLY
PASS retries did not call transport ['tenant-alpha', 'tenant-beta']
PASS cache hit identifies provider/model fixture-provider/fixture-model
PASS alpha during outage serves own cache only summary[tenant-alpha]=ALPHA-ONLY
PASS unwarmed tenant during outage fails typed, no cross-tenant text RuntimeError: simulated provider outage
PASS missing tenant context fails closed (no shared entry created) ValueError: tenant_id is required for cacheable requests…
PASS second missing-tenant caller cannot read a shared entry ValueError: tenant_id is required…
PASS blank tenant id fails closed ValueError: tenant_id is required…
PASS missing/blank tenant never reached transport ['tenant-alpha', 'tenant-beta', 'tenant-gamma']
```

Acceptance mapping: each response uses only its own fixture and identifies
provider/model (fallback surface here is cache-hit vs typed
`RuntimeError`/`ValueError` failure — this gateway has no cross-provider
fallback ladder in `_execute`); no other tenant's cached text returned even
with overlapping keys; missing tenant context fails closed instead of
selecting a shared cache entry.

Note: pytest is not installed in Server 2's system python, so the new
regression tests were compile-checked and their logic exercised by the
probe; CI is the pytest runner of record for this PR.

## Five states

implemented YES (missing-tenant fail-closed) / tested YES (offline probe
13/13 on byte-identical gateway code; baseline 9/13) / merged NO /
deployed NO / production-verified NO. Paired verification requested.

— Muse 3
