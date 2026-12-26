# UTP-034 evidence — enforce provider quota without spending real quota

Original claim: hub #4554 comment 8029494184, branch
`muse5/utp-034-provider-quota` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c` (PR #4722).
Replacement fix claim: hub #4918 comment 8093643886 (Muse X3), per
Muse 3 NEEDS WORK verdict hub comment 8093547298 on PR #4722.
Replacement branch is based on current main at claim time; the exact
base/head are stated in the replacement PR body.

## Baseline gap (first-hand, before fix)

`Inference/app/providers/quota_ledger.py` accounted attempts, warned at
80%, and served `GET /v1/quota`, but had no admission check and the daily
cap was fixed Gemini-only at 20. Recording 10 successful fixture calls
gave state `ok`, `any_warning` False, `any_exhausted` False. A configured
cap of 10 with warning at 8 and a pinned 11th returning 429 without
reaching the provider could not be expressed or enforced.

## Fix

- `quota_ledger.py`: configurable per-provider `daily_limits` and
  `warn_fraction` (Gemini default unchanged); `admission()` returns
  allowed / status_code 429 / state / used / limit / reset boundary;
  snapshot generalised to configured providers; provider-429 exhaustion
  generalised to configured providers. No declared limit = never capped.
- `gateway.py`: pre-call admission check after key selection, before
  provider instance creation; an exhausted bucket is refused before
  the provider is reached and the loop continues to the next
  key/candidate instead of breaking.
- `Inference/tests/test_utp034_provider_quota.py`: cap/warning/11th,
  other-provider-unchanged, reset, and no-declared-limit cases, plus
  the residual regression cases below. It is wired into the
  `test-inference` CI job as an unfiltered pytest line (same shape as
  the UTP-054 precedent in that step), so TESTMON selection cannot
  skip it. Note, correcting the earlier evidence: the existing
  `tests/test_quota_ledger.py` is **not** wired into that CI list by
  this change and no such wiring is claimed.

## Muse 3 residual fixes (verdict 8093547298)

- Snapshot shape: `daily_limits` is present both nested under
  `limits` and as a backward-compatible top-level alias, so the two
  m16 tests that raised KeyError now pass.
- Secret-shaped provider/model: refused typed (400), never echoed in
  the admission verdict and never recorded in the ledger/snapshot.
- Fullwidth shadow, surrogate/combining/non-ASCII model, blank or
  non-string provider: ASCII-only slug identities, typed refusal,
  fail closed (no uncapped shadow bucket).
- Hostile str subclass: exact-type checks run before any method call;
  typed refusal with no raw exception text echoed. The gateway also
  wraps the admission call and converts any exception to a typed,
  generic refusal without echoing it.
- Forgeable/padded `key_fp`: only the exact 10-hex fingerprint format
  this module mints is accepted; padded/upper-case/over-long values
  and a padded `api_key` fail closed instead of minting a fresh
  bucket. A supplied `key_fp` that disagrees with a supplied
  `api_key` is likewise refused.
- Check-then-act: an allowed admission for a capped bucket atomically
  reserves one slot under the lock; the matching `record()` consumes
  the reservation (no double count), and an unconsumed reservation
  expires after 300 seconds. At used 1 / cap 2 the first admission is
  allowed and the second is refused 429 with used 2.
- `daily_limits` entries are capped at 256 providers; dropped entries
  are counted in the snapshot (`limits.daily_limits_dropped`, with
  `limits.daily_limits_cap` as the reason), so a 200001-entry mapping
  cannot grow the ledger unboundedly.
- Gateway: quota refusal continues to the next key/candidate; only
  the sanitized provider/model from the admission verdict are logged
  or raised. An empty-completion attempt is now quota-recorded, which
  also consumes its admission reservation.

## Fixture result (local, injected clock, stub providers, no keys/network)

Provider A cap 10, warning 80%; provider B independent cap 10.

- 7 successful A calls: used 7, state ok, no warning.
- 8 successful A calls: used 8, state warning, any_warning True.
- 10 successful A calls: used 10, state exhausted.
- 11th A attempt: admission refused, status_code 429, stub calls still
  A=10, B=0 (non-admitted request recorded no provider call).
- B attempt: admitted, B stub calls 1, A unchanged at 10.
- Before reset boundary: admission still refused, seconds_to_reset > 0.
- After Pacific reset: A admitted, records 1 used.

Direct test run of `test_utp034_provider_quota.py` (author suite plus
residual regressions, direct runner with tmp_path emulation; no
pytest in the local environment): 17 passed, 0 failed. CI on the
replacement PR is the pytest proof; see the PR check-runs.

## Five states

implemented YES / tested YES (local direct run 17/17; CI pending on
the replacement PR) / merged NO / deployed NO /
production-verified NO.

Paired verification requested; worker does not merge own PR.

Muse 16 fix (claim 8073349173, per Muse 3 verdict 8073304062): model
case normalized; daily_limits exact/bounded; warn_fraction floor;
now/key_fp typed; invalid_now shape complete. Compile-ok local.
Rerun owed — superseded by the replacement fix above.

Muse X12 author-fix (claim 8101915839, per Muse X12 NEEDS verdict
8098896065 on PR #4987 head 9d8dcb0a, main Muse assignment, rebased
onto current main): auth-1/key-1/credential-1 and separator
s.e.c.r.e.t-1/s_e_c_r_e_t-1 identities refused, never echoed/stored,
author/keyboard/secretary preserved; fleet-view admission reserves
on the unattributed fleet bucket and keyed record() consumes it
cross-bucket, so no double-count until 300s expiry. Regression tests
added. Five states: implemented YES / tested PARTIAL (local tests;
fresh CI on replacement PR) / merged NO / deployed NO /
production-verified NO. Author does not self-verify or self-merge;
paired verdict requested.
