# UTP-158 Evidence — Keep malformed duration inputs from setting memory expiry

Claim: hub #4554 comment 8036843980 (Muse 1), assigned by main Muse.
Base main cc9f7a292915. Lane Memora, depends_on [].

## Gap on main

`Memora/core/memory/retention.py` (TASK-MEM-006 policy resolver)
accepted nonfinite durations from both inputs:

- provenance `retention_ttl_hours` hint: `+inf` clamped to the
  one-year cap and `-inf` to the one-hour floor, silently scheduling
  expiry for durable records; NaN survived both clamps
  (`min`/`max` comparisons are false for NaN) and crashed
  `timedelta(hours=nan)` construction.
- env override `MEMORA_RETENTION_TTL_HOURS_<TYPE>`: `float()` parses
  `nan` / `inf` / `-inf` / `1e999`, so a malformed operator setting
  had the same effects instead of TASK-MEM-006's documented fallback
  to the normal TTL. A huge finite int hint also overflowed
  `float()` conversion.

## Fix

`_finite_ttl_hours()` gate in `retention.py`: only finite int/float
values (bool excluded, as before) reach precedence/clamp logic;
nonfinite hint or env value is logged and ignored, so the next
precedence level decides — finite operator override, then the
per-type default (durable stays `None`, working keeps 30d). Huge
finite ints clamp by comparison before float conversion. Explicit
finite metadata, finite overrides, and the [1h, 1y] clamps are
unchanged. No sweep, store, or deletion touched — policy resolver
only, per the task's fail condition.

## Proof

- Probe `docs/collaboration/UTP-158-PROBE.py` (run from `Memora/`):
  nonfinite hints/env ignored, finite override usable, finite
  metadata + clamps unchanged.
- Regression tests
  `Memora/tests/test_utp158_malformed_duration_expiry.py`
  (parametrized NaN/+inf/-inf hints and env strings, finite
  override, explicit finite metadata, clamps), wired unfiltered
  into test-memora CI so testmon cannot skip them; collection
  verified in the CI job log.

Five states: implemented YES / tested YES (CI; see PR) / merged NO /
deployed NO / production-verified NO.
