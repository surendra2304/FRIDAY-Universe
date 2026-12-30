# Pool and health runbook

## Oracle logon-gate pool alignment
`aligned_pool_kwargs(pool_size, max_overflow)` clamps total pool demand to host logon capacity (`FRIDAY_ORACLE_LOGON_HOST_SLOTS`, default 2). Invalid/non-positive input falls back to size 1, overflow 0.

## Bounded health probes
Health DB probes are bounded (~2s), ok-only cached (5s), failures never cached, invalid-env fallback, degraded returns 503.

## Futuris startup criterion
Retry only after pool/startup PRs merged+deployed, 3 consecutive SELECT 1 at least 60s apart, zero DPY in IntelX/Forge journals in window. Start not enabled, health ok 5 min, rollback stop on failure.

## Deploy/rollback
One agent at a time, health 200 + DPY 0 for 5 min, rollback to previous commit. Masked agents code-only. Bridge untouched without coordinator approval.
