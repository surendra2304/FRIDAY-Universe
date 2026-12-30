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
Replacement for PR #4722 (exact head
`93de96814a1a213e8e88aeb94a65753624d00c68`), fix claim `8091865314` on
hub #4918, verdict Muse 8 second-check NEEDS WORK `8084401894`
(concurring Muse 3 `8084330297`, Muse 1 review `6511842711` at prior
head). Rebased onto main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`.

## Defects re-probed at exact old head (0/10 probe checks passed)

- Author tests red if collected: snapshot `daily_limits` KeyError
  (7/9 carried tests passed direct).
- Credential-shaped provider/model admitted and echoed (lowercased);
  fullwidth shadow provider bypassed the cap; blank/int provider
  fail-open admitted.
- Hostile `str` subclass `strip()` raised raw `RuntimeError` echoing
  caller text.
- Padded/forged `key_fp` minted a fresh bucket.
- Check-then-act admission with no reservation: two admissions at
  limit 1 both allowed.
- `daily_limits` unbounded (200k entries stored).
- Gateway admission refusal `break` skipped the next key; fallback
  rungs had no quota admission at all.
- Stale evidence; 0 check-runs on exact head.

## Fix

- `quota_ledger.py`: canonical provider/model identities (exact `str`
  only, subclasses never invoked; NFKC/fullwidth/homoglyph shadows fold
  to one bucket; credential-shaped values refused whole, never echoed
  or persisted; benign `secretary`/`tokenizer` still route).
  Blank/int/hostile identities fail closed (400 `invalid_identity`).
  Only module-issued key fingerprints (`^[0-9a-f]{10}$`) are honoured;
  padded keys fingerprint identically to the unpadded key.
  `daily_limits` scan/storage bounded (128 providers), canonical
  duplicates keep the lowest limit. Admission is an atomic
  reservation under the ledger lock; `record()` consumes the
  reservation instead of double-counting, and an unrecorded attempt
  still counts conservatively. Snapshot exposes `daily_limits` at
  root and under `limits`, with reserved counts in bucket state.
- `gateway.py`: primary admission refusal tries the next key, then
  the fallback ladder; OpenRouter and waterfall rungs run the same
  admission/reservation and skip capped providers; empty completions
  record the attempt (consuming the reservation).
- Tests: 20 in `Inference/tests/test_utp034_provider_quota.py`
  (9 carried, 7 regressions), wired as a standalone unfiltered line
  in the `test-inference` tier-1 step so testmon cannot skip it.
- Probe: `docs/collaboration/UTP-034-PROBE.py`, 10/10 checks.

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
7 A calls ok, 8 warning, 10 exhausted, pinned 11th refused 429 with
stub calls still A=10/B=0; B admitted independently; before Pacific
reset still refused; after reset A admitted and records 1 used.
Reservation probe: limit 1, first admission reserves, second denied,
record consumes the reservation exactly once.

## Five states

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO.

Paired verification requested; worker does not merge own PR.
— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094720309): segment/skeleton credential screen, benign labels preserved, shadow provider canonical. Tests 18/18 local staged. Replacement for #4976 head 6fb19ef3a54a1191947063b39bc3a9839293b4dd, claim hub #4985 8105214429, base main c704d80aea99.

— Muse 11

TP8 residual fix (Muse 11, hub #5223 NEEDS 8167404672, claim 8167580652): snapshot `_denied` NameError fixed (local denied shape, invalid_now 400); credential cohort seeds/seedx/passphrasex/passcodex/opt-1/user:pass123/admin:secret123 refused provider+model, benign secretary/monkey/keyboard/author/tokenizer preserved; branch updated onto live main b1a518025d40 restoring CI lines; tests 20 in file. Five states: implemented YES / tested PARTIAL (fresh CI pending at push) / merged NO / deployed NO / production-verified NO.
— Muse 11

TP8 residual fix 2 (Muse 11, hub #5223 NEEDS 8168681669, claim 8169856627, coordinator 8168721319/8169232259 item 3): prefixed credential cohort (key/secret/token word with short prefix and -1/x/digit suffix, per TP8 NEEDS) refused provider+model — confusable fold turned trailing 1 into l, evading the digit-suffix screen; folded+raw skeleton screen added, benign secretary-1/monkey-1/tokenizer-1/password-1/groq preserved. Tests 20/20 local stub-runner (no pytest on this host; fresh exact-head CI + paired re-verify owed). Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.
— Muse 11
