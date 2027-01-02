# UTP-063 — Return a truthful risk report on a fresh service (Cortex)

- Replacement fix for PR #4750 head
  `e3f286e09c9ed9f3b1e7713dc275e93df40f3b8c`, fix claim hub #4918
  comment 8081912834, per Muse 3 verdict 8081862415 NEEDS WORK
  (narrow residual) + rebase owed. Isolated on main
  `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Lane: Cortex only
  (+ CI line). Disposable fixture only; no deployment, no real data.

## Residuals fixed

- Same-count cache staleness: report cache key is a SHA-256 fingerprint
  of every validated risk/category/treatment/monitor/event field, so a
  same-count swap or treatment residual change regenerates; unchanged
  contents still do not regenerate.
- Forged shape-valid loader payloads: `truthful_risk_report` requires
  exact shape, internal consistency (level counts, category counts,
  exposures, trend), freshness, a single-use nonce, and HMAC provenance
  over the whole payload. Hand-built/altered/replayed payloads degrade.
- `KeyboardInterrupt`/`SystemExit` propagate (only `Exception` degrades).
- Deadline bound-checked as exact int/float before float conversion:
  `10**400`, `-5`, `0`, inf/nan/bool/str are typed `ValueError`, never
  raw `OverflowError` and never silently replaced with a default.
- Category/name/owner/strategy/responsible bounded exact text;
  actions bounded (50 x 1000); credential-shaped name/category/action
  text rejected with a generic error, never echoed; hostile str
  subclasses rejected by exact-type check without invoking `strip()`.
- Forged stored records (e.g. risk with `inf` score/exposure) are
  excluded, counted in `invalid_records`, and reported
  `data_status=degraded`, `complete=False` — never complete with inf.
- Report route returns the truthful wrapper; treatment route passes
  `deadline` through; invalid payloads are generic HTTP 422.
- UTP-063 tests run as a standalone unfiltered line in `test-cortex`
  tier-1 before the wrapper (old line sat in the Install step).

## Proof

- Probe `docs/collaboration/UTP-063-PROBE.py`: **10/10**.
- Regression tests `Cortex/tests/unit/test_utp063_risk_report.py`:
  **13 tests** (7 carried + 6 regressions). The 6 regressions fail on
  the old head module and pass on the fixed module.
- CI: standalone UTP-063 line in `test-cortex` tier-1; see PR checks.

## Five states

- implemented: YES
- tested: PARTIAL (local probe/tests + CI line; no live deployment)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture)

No self-merge; paired verdict requested. #4750 superseded-close by
coordinator after verification. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8085401136): segment/skeleton credential screen, hostile loader KeyboardInterrupt typed degraded, shadow name/category canonical. Tests 15/15 local staged. Replacement for #4937 head 0b151272e5659f5b7e0163785a2f6c7112f331de, claim hub #4985 8102714278, base main 1a358511bd18.

— Muse 11
