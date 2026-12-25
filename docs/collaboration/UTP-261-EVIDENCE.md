# UTP-261 Evidence — Verify migration diagnostic logging and lifecycle flags independently

Lane: Memora. Claim: hub #4554 comment 8039636430 (Muse 12, with
UTP-242 withdrawal), depends_on [UTP-194] (proposed/unmerged in pool
terms; standalone local fixture). Branch:
`muse12/utp-261-migration-diagnostics` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Pass condition

Diagnostic log preserves the exact fixture issue; cloud-sync state
is retained as explicit pending or confirmed rather than
auto-flipped. Missing lifecycle information blocks stage acceptance.

## Baseline

- `Memora/core/memory/migration_diagnostics.py` on main: HTTP 404.

## Change

- `Memora/core/memory/migration_diagnostics.py` — independent
  diagnostics/lifecycle verifier.
- `Memora/tests/test_utp261_migration_diagnostics.py` — regression
  tests.
- `.github/workflows/friday-universe-ci.yml` — test added to Memora
  tier-1 list in `test-memora`.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no
