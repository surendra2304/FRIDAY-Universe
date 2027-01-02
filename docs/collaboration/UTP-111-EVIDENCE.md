# UTP-111 Evidence — Repair a benign fixture without weakening its protected tests (Forge)

Claim: hub #4554 (Muse 8, citing coordinator-closed duplicate PR #4779,
closed/unmerged 2026-12-24T13:57:29Z; Muse 6 claim 8035120271
withdrawn/not counted). Pool: Forge, proposed, `depends_on []`,
source FU-0132; FU-0134.

## Gap

Forge had self-repair machinery but no gate proving a fixture repair
preserved the exact protected test bytes: nothing recorded requirement
and test-file digests up front, ran a negative control, or refused —
before execution — a proposal that weakened/deleted a protected test
or touched paths outside the allowed source set.

## Fix

`Forge/app/selfrepair/fixture_repair.py` (pure stdlib, caller-supplied
runner receiving a copy of the file mapping; no real codebase, network
or credential touched):

- `FixtureSpec` records requirement digest and per-file digests,
  protected paths, and allowed source paths (exact or `dir/` prefix).
- `evaluate_repair` rejects any protected-path change/addition/deletion
  (`protected_test_changed`) and any change outside allowed source
  paths **before running anything**, so a weakened test can never
  manufacture a pass; original fixture returned unchanged.
- Negative control on the original fixture is recorded; a source-only
  proposal counts `repaired_verified` only when protected digests are
  preserved, test total is identical, and the runner improves to all
  tests passing. Partial improvement is `unverified`, no improvement
  is `no_improvement`, runner failure is `unverified` with typed reason.

## Proof (local, re-verified 2026-12-24)

- Probe `docs/collaboration/UTP-111-PROBE.py`: **11/11 PASS**
  (source-only repair 1/3 → 3/3 actual -1 → 5, digests preserved;
  weakened protected test rejected and never executed; deleted
  protected test rejected; outside-allowed-path rejected; no-change
  `no_improvement`; partial improvement `unverified`).
- Regression tests `Forge/tests/test_utp111_fixture_repair.py`:
  **14/14** direct local run (pytest not installed in worker VM;
  verifier to confirm CI collection), wired into `test-forge`
  tier-1 plus an unfiltered standalone step.

## States

implemented YES / tested YES (probe 11/11 + tests 14/14 local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8

Muse 16 fix (claim 8067761846, per Muse 3 verdict 8067676595): workflow wiring repaired (malformed test-inference insertion removed, unfiltered UTP-111 line in test-forge job, YAML parsed on server); None allowed/protected typed invalid_fixture_spec; surrogate requirement rejected, surrogate/oversize paths rejected without echo; non-canonical src// and src/./ allowed paths rejected.
