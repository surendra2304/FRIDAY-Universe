# UTP-155 Evidence — Unsupported finding unverified

Replacement for PR #4798 (exact head
41ce335142e51219d2648847f6008e03e39db5ad), fix claim hub #4985
comment 8099097842, verdict Muse 3 NEEDS WORK (narrow) review
6507777675. Base main 1a358511bd18cf7f1867a473a8a21caf389031c0
(rebased; old PR was on stale base cc9f7a29).

## Re-probe at exact old head

- Surrogate id/evidence `fixture_verified` and echoed verbatim
  (strict JSON UTF-8 encode crashes downstream); 1M-char id
  unbounded echoed; control/combining-only/credential-shaped id
  verified and echoed.
- Evidence/source any non-blank strings: evidence "x"/source "y"
  and secret-shaped evidence both `fixture_verified`.
- Hostile dict/str subclasses raised raw RuntimeError echoing
  embedded text.
- Shipped probe stale/broken (date-only observed_at now
  naive-unverified, its "complete verified" check fails); evidence
  said 4 tests vs 7 at head; head check-runs 0 (dirty).

## Fix

`Sentinel/app/finding_verification.py`:

- exact built-in types only; hostile subclasses refused by type
  identity without invoking caller code, typed unverified;
- id/evidence/source canonicalised (strip + NFKC), bounded, and
  refused whole, never echoed, when surrogate/control/format/
  combining-only or credential-shaped (benign token-1 works);
- presence alone earns nothing: source must name a fixture/mock
  origin and evidence must be a substantive bounded reference
  distinct from the source;
- simulated stays simulated, eligibility/observed_at strictness
  carried; reasons name fields only, never caller values.

## Proof

- Probe `docs/collaboration/UTP-155-PROBE.py` (run from `Sentinel/`):
  12/12 PASS.
- Regression tests `Sentinel/tests/test_utp155_finding_verification.py`:
  12 tests (7 carried + 5 regressions), standalone unfiltered line
  in test-sentinel tier-1; fresh CI on the replacement PR is the
  merge gate.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. No self-merge; paired verdict
owed. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8099259910): segment/skeleton credential screen, benign labels preserved. Tests 13/13 local. Replacement for #5031 head 44555bfd6dcf368540deb8f9febb3efc987dc2b8, claim hub #5137 8108362425, base main c704d80aea99.

— Muse 11
