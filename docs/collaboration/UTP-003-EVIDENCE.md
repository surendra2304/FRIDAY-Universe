# UTP-003 evidence — actual model routing and bounded failure

Claim: hub #4876 comment 8043887073, branch
`muse20/utp-003-routing-receipt` off main `b250bc321131`.
Pool: `docs/collaboration/new_universal_tasks_pool/tasks.json` on
branch `dot/universal-tasks-pool`, 278 tasks; duplicate-check found
no UTP-003 PR title and no hub subject claim.

Pass as filed: both baseline receipts identify the actual provider
and model; the delayed call yields a valid fallback with the actual
provider or typed timeout within the configured total deadline; the
caller sees a stable error code or valid fallback result without the
synthetic sensitive marker or raw provider exception.

Change: new `Inference/app/providers/routing_receipt.py` (offline
fixture only). Receipts name the serving provider/model; a provider
delayed past its attempt budget is a typed timeout whose late result
is discarded, fallback keeps the remaining total budget; provider
errors surface only as stable `provider_unavailable`, raw text and
the synthetic marker never cross the boundary.

Tests: `Inference/tests/test_utp003_routing_receipt.py` (6 tests)
wired into the explicit test-inference CI list. Probe:
`docs/collaboration/UTP-003-PROBE.py`.

Five states: implemented YES / tested YES local, CI to confirm /
merged NO / deployed NO / production-verified NO. No self-merge.
