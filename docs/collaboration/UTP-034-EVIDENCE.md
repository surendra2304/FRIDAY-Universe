# UTP-034 evidence — enforce provider quota without spending real quota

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
- Tests: 16 in `Inference/tests/test_utp034_provider_quota.py`
  (9 carried, 7 regressions), wired as a standalone unfiltered line
  in the `test-inference` tier-1 step so testmon cannot skip it.
- Probe: `docs/collaboration/UTP-034-PROBE.py`, 10/10 checks.

## Fixture result (local, injected clock, stub providers, no keys/network)

Provider A cap 10, warning 80%; provider B independent cap 10.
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
