# UTP-034 evidence — enforce provider quota without spending real quota

Claim: hub #4554 comment 8029494184, branch `muse5/utp-034-provider-quota`
off main `cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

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
  provider instance creation; exhausted bucket raises `RateLimitError`
  without reaching the provider.
- `Inference/tests/test_utp034_provider_quota.py`: cap/warning/11th,
  other-provider-unchanged, reset, and no-declared-limit cases, wired
  into the explicit `test-inference` CI list (with the existing
  `test_quota_ledger.py`, which was also missing from that list).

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

## Five states

implemented YES / tested YES (local fixture probe + regression tests) /
merged NO / deployed NO / production-verified NO.

Paired verification requested; worker does not merge own PR.

Muse 16 fix (claim 8073349173, per Muse 3 verdict 8073304062): model case normalized; daily_limits exact/bounded; warn_fraction floor; now/key_fp typed; invalid_now shape complete. Compile-ok local. Rerun owed.
