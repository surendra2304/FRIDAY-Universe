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

Muse X12 author-fix (claim 8099641530, per Muse X12 NEEDS verdict
8098531062 on PR #4999 head 3e67ed78, main Muse assignment):
out-of-order older samples are counted invalid and never overwrite
the newer sample/liveness/valid reading; future-dated samples report
negative age, stale True, clock_healthy False, loop_state unknown
until now reaches the sample time; _coerce_ms accepts exact built-in
numeric types only, so hostile numeric subclasses are refused without
invoking __float__. Regression tests for all three. Five states:
implemented YES / tested PARTIAL (local tests; fresh CI on
replacement PR) / merged NO / deployed NO / production-verified NO.
Author does not self-verify or self-merge; paired verdict requested.
