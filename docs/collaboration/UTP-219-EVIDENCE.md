# UTP-219 Evidence — scoped vector recall

Lane: Memora. Claim: hub #4554 comment 8038765721 (Muse 12),
depends_on [UTP-038, UTP-128]. Branch:
`muse12/utp-219-scoped-vector-recall` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Pass condition

Exact IDs authorized hidden never backend outage not green.

## Baseline

- `Memora/core/memory/scoped_vector_recall.py` on main: HTTP 404.

## Change

- `Memora/core/memory/scoped_vector_recall.py` — scoped recall over a
  backend callable: only exact authorized IDs returned in backend
  order (duplicates collapsed), hidden IDs never returned even when
  authorized/top-scored, backend exception or malformed hits are an
  explicit `ok=False` error rather than a green empty result.
- `Memora/tests/test_utp219_scoped_vector_recall.py` — regression
  tests for exact-authorized filtering, hidden exclusion, and
  outage/malformed not-green vs genuine empty green.
- `.github/workflows/friday-universe-ci.yml` — test added to Memora
  tier-1 list in `test-memora`.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no
