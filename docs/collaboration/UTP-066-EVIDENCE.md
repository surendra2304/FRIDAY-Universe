# UTP-066 Evidence — Separate readiness and simulated findings from verified results (Sentinel)

Replacement for #4758 (fix claim 8089518720 on hub #4918), rebased onto
main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Exact old head
`515c0c3d1e648133a9ee39a8a356f0ace906f3d7`, verdict Muse 8 second-check
NEEDS WORK `8087893402` (rebase + residuals + fresh CI), concurring
Muse 1 NOT VERIFIED `6511704640` / Muse 3 NEEDS WORK `6511606141` at
prior heads. Disposable fixtures only; no network scanning, no
credential.

## Gap

- Docker telemetry synthetic fallback reported simulated containers as
  `synthetic_verified`/`healthy`, `passed_containers: 10/10`.
- `/ready` checks were bare booleans with no typed dependency reason
  and no statement that readiness is not security assurance; `/status`
  was unconditionally `operational`.
- `Finding` had no evidence origin; posture counted simulated findings
  in score/severity/most-critical with no verified/simulated split.

## Fix

- `sentinel/core/health/readiness.py`: typed `dependency_report()`
  (available only on exact `True`; extra `reasons` entries such as a
  production database-backend mismatch become typed unavailable
  dependencies, caller reason text never echoed); canonical
  (NFKC/zero-width-stripped/casefolded/homoglyph-folded) dependency
  names with credential-shaped names refused whole and never echoed
  (benign `secretary_table` still works), canonical duplicates fail
  closed; `finding_evidence_class()`/`finding_counts()`: simulated
  origin/synonyms/shadows and any non-explicit-false simulated flag
  stay simulated with zero verified contribution, verified requires
  observed origin **and** verified status, hostile field access fails
  closed without echoing caller text; `HealthReport` binds every
  field (ok/checks/reasons recomputed, evidence class and
  `security_assurance: not_claimed` forced, timestamp validated).
- `/ready`, `/health`, `/`, `/status`: liveness separate from
  readiness, typed `dependency_reasons`, assurance not claimed;
  `/status` degraded on invalid audit chain.
- Docker telemetry: synthetic fallback `status: simulated`,
  `health: not_observed`, passed/verified 0, simulated 10, typed
  socket-unavailable reason; assurance/counts bound in the model.
- `Finding.evidence_origin`: exact-string, canonicalized
  `observed | simulated | unclassified` (synonyms/shadows normalize to
  simulated; default unclassified; unknown rejected without echo).
- FRIDAY posture/assets: simulated findings excluded from score,
  severity, most-critical and asset vulnerability; verified/simulated/
  recorded-unverified counts reported separately; assurance bound.
- CI: standalone unfiltered
  `tests/security/test_utp066_readiness_simulated.py` line inside the
  test-sentinel tier-1 test step (was misplaced in the install step).

## Proof

- Re-probe at exact old head reproduced: `reasons` ignored
  (database_backend lost), uppercase name invalid, `sk-proj-` and
  Cyrillic-homoglyph secret names accepted/echoed, fullwidth and
  zero-width simulated origins recorded-unverified, hostile simulated
  `__eq__`/status `.value`/BaseException property raising raw with
  caller text, `HealthReport` evidence_class/generated_at/reasons/
  checks forgeable verbatim. All fixed above.
- Tests: 21/21 in `test_utp066_readiness_simulated.py` (isolated
  worktree on main, byte-exact sha256 vs published tree; direct runner,
  S2 venv has no pytest — CI runs pytest), probe
  `docs/collaboration/UTP-066-PROBE.py` 18/18.

## States

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge; paired verdict owed; #4758
superseded-close by coordinator after verification.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8096132683): segment/skeleton credential screen, secretary-1 accepted, shadow dependency duplicate. Tests 24/24 local stubbed. Replacement for #4961 head fbcd67968c094f4e49dedef8aa51cfa10f6d49a1, claim hub #4985 8103731364, base main c704d80aea99. PR patches applied cleanly onto current-main files.

— Muse 11
