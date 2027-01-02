# UTP-123 Evidence — Measured target provenance

Claim: hub #4554 comment 8035422998 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Futuris/futuris/services/measured_target.py`:

- registration requires source, cadence, units, coverage;
  incomplete metadata rejected/abstained, never measured;
- valid result preserves provenance exactly, known observations only;
- unavailable target reports unavailable, nothing generated.

## Proof

- Probe `docs/collaboration/UTP-123-PROBE.py` (run from `Futuris/`).
- Regression tests `Futuris/tests/test_utp123_measured_target.py`
  (3 tests), wired into explicit test-futuris CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8069027368, per Muse 3 verdict 8068949395): zero observations not measured; source/cadence provenance validated, secret-shaped source rejected; target_id bounded 512; negative observations rejected (non-negative count contract); standalone unfiltered test-futuris line. 6/6 direct local. Rebase + rerun still owed.

Muse X3 replacement (claim 8091784805, per Muse 3 verdict 8091502710,
on main 45aa89e14766cae62af2cef1bdd6fc62def3ab2c, supersedes PR #4782
head 0dcb3e3e5fdc): hostile list/tuple subclass refused whole, never
iterated; observations bounded 1..10000; target_id identity
case-insensitive (case-variant duplicate, request resolves);
credential-shaped target_id/units/coverage/source refused, never
echoed; traversal-shaped source refused; UTP-123 tests in standalone
test-futuris CI step (not inside Install dependencies). 12 tests total.
Five states: implemented YES / tested YES (direct local; CI to confirm)
/ merged NO / deployed NO / production-verified NO. No self-merge.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095058099): segment/skeleton credential screen, benign labels preserved, shadow target deduped. Tests 14/14 local. Replacement for #4971 head 6ed7af67d80c68cb3375663e804c81f8796a8da6, claim hub #4985 8104928925, base main c704d80aea99.

— Muse 11
