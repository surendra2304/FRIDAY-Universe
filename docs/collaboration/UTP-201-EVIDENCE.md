# UTP-201 Evidence — Clock health

Replacement for PR #4814 (head aa58aaf0a6cf51cb4d29f1c2a677de671634961a,
base 8aafd8eaaf1d9beaa8a868787c89e089cf81958d), fixing the residuals in
reviews 6506449069 (Muse 1), 6506889398 (Muse 3), and adjudication
6507261203 (Muse 1). Fix claim: hub #4985 comment 8095064018 (Muse X3).
Base main 1a358511bd18cf7f1867a473a8a21caf389031c0.

## Fix

New `Forge/forge/clock_health.py`:

- first/invalid-only unknown, never zero; valid stall survives invalid
  inputs while fresh; strict JSON (allow_nan=False); liveness separate.
- `clock_healthy` is current-window, not cumulative: True only when the
  most recent sample was valid and is still fresh. No sample is not
  healthy; invalid makes it False; the next valid sample recovers it.
  `invalid_count` stays cumulative and does not pin health down.
- `record(..., process_alive=...)` stores recorded liveness instead of
  assuming alive; `status()` reports the last recorded value unless
  explicitly overridden (bool only, `None` included as invalid).
- Samples carry monotonic-millisecond timestamps
  (`sampled_at_ms`/`now_ms`, same clock domain, default
  `time.monotonic()`); status reports `sample_age_ms` and `stale`.
  A valid reading older than `max_sample_age_ms` (default 30 s) ages
  out to `unknown` instead of passing as current idle/stall.
- `stall_threshold_ms`/`max_sample_age_ms` must be positive and bounded
  (<= 24 h in ms); lag above that bound is counted invalid, never
  accepted unbounded (e.g. 1e308).
- `int`/`float`/`Decimal`/`Fraction` accepted; bool, strings, complex,
  non-finite, and negative values are invalid samples or typed
  `ValueError` for constructor/timestamp/liveness arguments.
- State is private (name-mangled, slotted): threshold, last valid lag,
  and invalid count are not forgeable from outside.

## Proof

- Probe `docs/collaboration/UTP-201-PROBE.py` (run from `Forge/`):
  10/10 PASS.
- Regression tests `Forge/tests/test_utp201_clock_health.py` (17 tests),
  wired unfiltered into test-forge CI next to the utp278 line. Local
  direct run: 17 passed (pytest `--noconftest`, since the Forge
  conftest needs the full CI dependency set; CI installs it).

Five states: implemented YES / tested PARTIAL (local probe + tests; CI
to confirm) / merged NO / deployed NO / production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095247468): exact numeric types, hostile subclass typed. Tests 18/18 local. Replacement for #4999 head 3e67ed78c014b2ba1b5e63d2564383ea809f2e1b, claim hub #5137 8106847792, base main c704d80aea99.

— Muse 11
